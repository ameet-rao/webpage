"""Answer-bank engine: merge -> clean -> alias -> familiarity -> tiers.

A prompt's raw candidates come from one or more sources (Wikidata, Wikipedia
lists, dictionaries, a hand list). This module turns them into a scored bank:

1. Merge + dedupe on a normalised key, keeping the best-known record and the
   union of everyone's aliases.
2. Clean aliases: drop ones that are too short, non-Latin, or that collide
   between two different answers (ambiguous ones are worse than none).
3. Familiarity: how often the name turns up in written text (wordfreq's Zipf
   scale, built from Wikipedia, subtitles, news, books, web text) blended with
   how many Wikipedia language editions cover it (sitelinks). Words shared by
   most answers ("shark", "cheese") are ignored when measuring text frequency.
4. Tiers by familiarity rank, then the manual pass: forced tiers, the "Too
   Clever" picks and the hand-picked gem.
"""
import math
import re
import unicodedata

from wordfreq import zipf_frequency

TIERS = ["plankton", "schooler", "rare", "deepcut"]


def normalize(s):
    """Must match normalize() in the game's JavaScript."""
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c)).lower().replace("&", " and ")
    s = re.sub(r"[^a-z0-9 ]+", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return re.sub(r"^(the|a|an) ", "", s)


def nice(label):
    """Display form: capitalise all-lowercase Wikidata labels ('beagle' -> 'Beagle')."""
    label = re.sub(r"\s+", " ", label).strip()
    if label and label[0].islower() and not re.match(r"^[a-z]+[A-Z]", label):
        label = label[0].upper() + label[1:]
    return label


ALIAS_OK = re.compile(r"^[A-Za-z0-9À-ɏ'’.\-&,!?: ]{2,48}$")


def zipf(s):
    try:
        return zipf_frequency(s, "en")
    except Exception:
        return 0.0


def pct_ranks(vals):
    """Percentile rank in [0,1] for each value (ties share the average rank)."""
    n = len(vals)
    if n <= 1:
        return [0.5] * n
    order = sorted(range(n), key=lambda i: vals[i])
    out = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        r = (i + j) / 2 / (n - 1)
        for k in range(i, j + 1):
            out[order[k]] = r
        i = j + 1
    return out


def tier_counts(n):
    p = max(2, min(8, round(n * 0.07)))
    s = max(3, min(36, round(n * 0.24)))
    r = max(3, min(160, round(n * 0.34)))
    if n <= 12:
        p, s, r = 2, max(2, round(n * 0.3)), max(2, round(n * 0.3))
    return p, s, r


def build_prompt(spec, cands):
    """cands: [{label, aliases, sitelinks|None, fam?}] -> scored bank dict."""
    kind = spec.get("kind", "items")
    # ---- 1. merge / dedupe
    relabel = {normalize(k): v for k, v in spec.get("rel", {}).items()}
    drop = {normalize(x) for x in spec.get("drop", [])}
    merged, order = {}, []
    for c in cands:
        lab = c["label"]
        if normalize(lab) in relabel:
            lab = relabel[normalize(lab)]
            if lab is None:
                continue
        lab = nice(lab) if kind != "words" else lab.lower()
        key = normalize(lab)
        if not key or key in drop:
            continue
        rec = merged.get(key)
        sl = c.get("sitelinks")
        if rec is None:
            rec = merged[key] = {"label": lab, "aliases": set(), "sitelinks": sl, "fam": c.get("fam"), "tail": bool(c.get("tail"))}
            order.append(key)
        else:
            if sl is not None and (rec["sitelinks"] is None or sl > rec["sitelinks"]):
                rec["sitelinks"] = sl
        for a in c.get("aliases", []):
            rec["aliases"].add(a)
        if c["label"] != lab:
            rec["aliases"].add(c["label"])
    for a in spec.get("add", []):
        lab, al = (a, []) if isinstance(a, str) else (a[0], list(a[1]))
        key = normalize(lab)
        if key in merged:
            merged[key]["aliases"].update(al)
            continue
        merged[key] = {"label": lab, "aliases": set(al), "sitelinks": None, "fam": None, "added": True}
        order.append(key)
    # "core": the hand-written list of well-known answers, most familiar first (the manual pass).
    core = spec.get("core", [])
    for pos, a in enumerate(core):
        lab, al = (a, []) if isinstance(a, str) else (a[0], list(a[1]))
        key = normalize(lab)
        if key not in merged:
            merged[key] = {"label": lab, "aliases": set(), "sitelinks": None, "fam": None}
            order.append(key)
        merged[key]["aliases"].update(al)
        merged[key].setdefault("core_pos", pos)
    # character banks: a bare common word or first name that isn't in the core list ("Tom", "Customer",
    # "Database") is an unnamed extra, not a character anyone would name
    if spec.get("chars"):
        core_keys = {normalize(a if isinstance(a, str) else a[0]) for a in spec.get("core", [])}
        for k in list(order):
            if " " not in k and k not in core_keys and not merged[k].get("added") and zipf(merged[k]["label"]) >= 3.3:
                order.remove(k)
    # a long-tail source (fandom wiki) often titles a page by another name of an answer we already have
    # ("Rubeus Hagrid" for "Hagrid", "Tom Riddle" for "Lord Voldemort"): fold those into the existing answer
    known = {}
    for k in order:
        r = merged[k]
        if not r.get("tail"):
            for a in r["aliases"]:
                known.setdefault(normalize(a), k)
    for k in list(order):
        r = merged[k]
        if r.get("tail") and k in known and known[k] != k:
            merged[known[k]]["aliases"].add(r["label"])
            order.remove(k)
    recs = [merged[k] for k in order]

    # ---- 2. aliases
    heads = head_words(recs) if kind != "words" else set()
    for r in recs:
        al = set()
        for a in r["aliases"]:
            a = a.strip()
            if ALIAS_OK.match(a) and not re.fullmatch(r"[0-9 .\-]+", a):
                al.add(a)
        lab = r["label"]
        if "(" in lab:
            al.add(lab.split("(")[0])
        if kind != "words":
            toks = normalize(lab).split()
            if len(toks) > 1 and toks[-1] in heads:
                rest = " ".join(toks[:-1])
                if len(rest) >= 4:
                    al.add(rest)
            if len(toks) > 1 and toks[0] in heads:
                rest = " ".join(toks[1:])
                if len(rest) >= 4:
                    al.add(rest)
            if spec.get("people") and len(toks) >= 2 and len(toks[-1]) >= 4:
                al.add(toks[-1])
        if len(al) > 12:  # some people carry 150+ archival name variants: keep the 12 shortest
            al = set(sorted(al, key=lambda a: (len(a), a))[:12])
        r["al"] = al
    for typed, target in spec.get("alias", {}).items():
        for r in recs:
            if normalize(r["label"]) == normalize(target):
                r["al"].add(typed)
                r.setdefault("forced_alias", set()).add(normalize(typed))
    owner = {}
    canon = {normalize(r["label"]) for r in recs}
    for i, r in enumerate(recs):
        for a in r["al"]:
            n = normalize(a)
            if not n or n in canon or len(n) < 2:
                continue
            owner.setdefault(n, set()).add(i)
    alias_map = {}
    for n, idx in owner.items():
        if len(idx) == 1:
            alias_map[n] = next(iter(idx))
        else:  # ambiguous: keep only if one owner forced it by hand
            forced = [i for i in idx if n in recs[i].get("forced_alias", set())]
            if len(forced) == 1:
                alias_map[n] = forced[0]
    for n in spec.get("no_alias", []):
        alias_map.pop(normalize(n), None)

    # ---- 3. familiarity
    zs = []
    for r in recs:
        toks = [t for t in normalize(r["label"]).split() if t not in heads] or normalize(r["label"]).split()
        zs.append(zipf(" ".join(toks)) if toks else 0.0)
    if kind == "words":
        fam = [z - len(r["label"]) * 0.004 for z, r in zip(zs, recs)]
    else:
        zr = pct_ranks(zs)
        sls = [r["sitelinks"] for r in recs]
        have = [s for s in sls if s is not None]
        mode = spec.get("fam", "mix")
        if have and mode != "zipf":
            sr = pct_ranks([math.log1p(s) if s is not None else -1 for s in sls])
            w = 0.75 if mode == "sl" else 0.5
            fam = []
            for i, r in enumerate(recs):
                if sls[i] is None:  # no encyclopedia entry: text frequency, or a tail source's own signal (wiki page size)
                    fam.append(r["fam"] if r.get("tail") and r.get("fam") is not None else zr[i] * 0.9)
                else:
                    fam.append(w * sr[i] + (1 - w) * zr[i])
        else:
            fam = zr
    for r, f, z in zip(recs, fam, zs):
        r["f"] = f
        r["z"] = z
        if r.get("added") and spec.get("added_rank") is not None:
            r["f"] = spec["added_rank"]
    if core:  # core answers outrank the long tail, in the order written
        for r in recs:
            r["f"] = 1.0 - 0.45 * r["core_pos"] / max(1, len(core) - 1) if "core_pos" in r else r["f"] * 0.55

    # ---- 4. tiers
    ranked = sorted(range(len(recs)), key=lambda i: -recs[i]["f"])
    p, s, rr = spec.get("counts") or tier_counts(len(recs))
    for pos, i in enumerate(ranked):
        recs[i]["tier"] = "plankton" if pos < p else "schooler" if pos < p + s else "rare" if pos < p + s + rr else "deepcut"

    def find(name):
        n = normalize(name)
        for i, r in enumerate(recs):
            if normalize(r["label"]) == n:
                return i
        if n in alias_map:
            return alias_map[n]
        raise KeyError(f"{spec['id']}: override '{name}' matches no answer")

    for t in TIERS:
        for name in spec.get(t, []):
            recs[find(name)]["tier"] = t
    for name in spec.get("clever", []):  # the old "Too Clever" traps: everyone has them, so they score as Schooler
        recs[find(name)]["tier"] = "schooler"
    gems = spec.get("gem", {})
    for name, quip in gems.items():
        i = find(name)
        recs[i]["tier"] = "gem"
        recs[i]["quip"] = quip
    for name, quip in spec.get("quips", {}).items():
        recs[find(name)]["quip"] = quip

    # ---- 5. estimated share of players: Zipf-like over the final ordering
    rank_key = {"plankton": 0, "tooclever": 1, "schooler": 2, "rare": 3, "deepcut": 4, "gem": 3.5}
    final = sorted(range(len(recs)), key=lambda i: (rank_key[recs[i]["tier"]], -recs[i]["f"]))
    weights = {}
    for pos, i in enumerate(final):
        weights[i] = 1 / (pos + 1.6) ** 1.25
    tot = sum(weights.values())
    for i, w in weights.items():
        recs[i]["share"] = w / tot
    return recs, alias_map, final


def head_words(recs):
    """Tokens that appear in a large share of labels: the category noun ('shark', 'cheese')."""
    from collections import Counter

    c = Counter()
    for r in recs:
        for t in set(normalize(r["label"]).split()):
            c[t] += 1
    n = max(1, len(recs))
    return {t for t, k in c.items() if k >= max(3, 0.12 * n) and len(t) >= 3 and t not in {"the", "and", "of", "de", "la", "le"}}
