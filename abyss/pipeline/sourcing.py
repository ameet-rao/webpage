"""Source helpers used by prompts.py. Each returns raw candidates:
[{label, aliases, sitelinks (None if unknown)}]."""
import re
from urllib.parse import unquote

from engine import normalize, zipf
from sources import enwiki_titles, _cached, enrich, sparql, wd, wiki_entries
import words as W


def items(where, min_sl=0, tag="", keep=None):
    rows = wd(where, tag=tag)
    out = []
    for r in rows:
        if r["sitelinks"] < min_sl:
            continue
        if re.match(r"^Q\d+$", r["label"]):
            continue
        if keep and not keep(r):
            continue
        out.append({"label": r["label"], "aliases": r["aliases"], "sitelinks": r["sitelinks"], "qid": r["qid"]})
    return out


def taxon(qid, min_sl=1, genus_z=2.7, species=True, genus=True, tag=""):
    ranks = (["wd:Q7432"] if species else []) + (["wd:Q34740"] if genus else [])
    rows = wd(
        f"?item wdt:P171+ wd:{qid} ; wdt:P105 ?rank ; wdt:P225 ?tn . VALUES ?rank {{ {' '.join(ranks)} }} "
        f"?item wikibase:sitelinks ?s0 . FILTER(?s0 >= {min_sl})",
        extra_vars="tn rank",
        tag=tag or "tx" + qid,
    )
    # Wikidata's English label is often the scientific name ("Balaenoptera musculus") with the
    # common name only in the aliases; the English Wikipedia title is usually the common name.
    titles = enwiki_titles([r["qid"] for r in rows if r["label"].lower() == r.get("tn", "").lower()])
    out = []
    for r in rows:
        lab, tn = r["label"], r.get("tn", "")
        is_genus = r.get("rank", "").endswith("Q34740")
        aliases = [a for a in r["aliases"] if a.lower() != tn.lower()]
        if lab.lower() == tn.lower():
            t = re.sub(r"\s*\(.*?\)$", "", titles.get(r["qid"], ""))
            if t and t.lower() != tn.lower():
                lab, aliases = t, aliases + [tn]
            elif not is_genus or zipf(lab) < genus_z:
                continue  # a bare scientific name: not something people call it
        if re.search(r"\b(subsp|var|sp)\.", lab) or re.search(r"\d", lab):
            continue
        out.append({"label": lab, "aliases": aliases, "sitelinks": r["sitelinks"], "qid": r["qid"]})
    return out


def wlist(title, within="li", drop=None, keep=None):
    ents = wiki_entries(title, within)
    info = enrich([t for _, t in ents])
    out, seen = [], set()
    for text, t in ents:
        text = re.sub(r"\s*\[.*?\]", "", text).strip()
        if not text or len(text) > 48:
            continue
        if drop and re.search(drop, text):
            continue
        if keep and not keep(text):
            continue
        k = normalize(text)
        if k in seen:
            continue
        seen.add(k)
        meta = info.get(unquote(t).replace("_", " "), {})
        out.append({"label": text, "aliases": meta.get("aliases", []), "sitelinks": meta.get("sitelinks")})
    return out


def words(ws):
    return [{"label": w, "aliases": [], "sitelinks": None} for w in ws]


def hand(lst):
    """A hand-checked list: 'Name' or ('Name', ['alias', ...])."""
    out = []
    for x in lst:
        lab, al = (x, []) if isinstance(x, str) else (x[0], list(x[1]))
        out.append({"label": lab, "aliases": al, "sitelinks": None})
    return out


def merged(*sources):
    out = []
    for s in sources:
        out.extend(s)
    return out


# ---------------- countries (one dataset, many prompts) ----------------
_C = None
COUNTRY_BASE = "?item wdt:P31 wd:Q3624078 . FILTER NOT EXISTS { ?item wdt:P576 ?e }"
COUNTRY_REL = {
    "People's Republic of China": "China", "Kingdom of the Netherlands": None, "Kingdom of Denmark": None,
    "Federated States of Micronesia": "Micronesia", "State of Palestine": "Palestine", "Republic of the Congo": "Republic of the Congo",
    "The Gambia": "Gambia", "The Bahamas": "Bahamas", "Republic of Ireland": "Ireland", "Kingdom of Ireland": None,
    "Czech Republic": "Czech Republic", "Georgia": "Georgia", "Taiwan": "Taiwan",
}


def _pairs(prop, tag):
    rows = _cached(f"pairs-{tag}.json", lambda: sparql(f"SELECT ?item ?v WHERE {{ {COUNTRY_BASE} ?item wdt:{prop} ?v . }}"))
    d = {}
    for r in rows:
        d.setdefault(r["item"].rsplit("/", 1)[-1], set()).add(r["v"].rsplit("/", 1)[-1])
    return d


def countries():
    global _C
    if _C is None:
        base = wd(COUNTRY_BASE, tag="countries")
        cont, lang, cur, bord, typ, cap = (_pairs(p, t) for p, t in [("P30", "cont"), ("P37", "lang"), ("P38", "cur"), ("P47", "bord"), ("P31", "type"), ("P36", "cap")])
        _C = []
        for r in base:
            if r["label"] in COUNTRY_REL and COUNTRY_REL[r["label"]] is None:
                continue
            q = r["qid"]
            _C.append({**r, "label": COUNTRY_REL.get(r["label"], r["label"]), "aliases": r["aliases"] + ([r["label"]] if r["label"] in COUNTRY_REL else []),
                       "cont": cont.get(q, set()), "lang": lang.get(q, set()), "cur": cur.get(q, set()), "bord": bord.get(q, set()), "type": typ.get(q, set()), "cap": cap.get(q, set())})
    return _C


def country_where(pred):
    return [{"label": c["label"], "aliases": c["aliases"], "sitelinks": c["sitelinks"]} for c in countries() if pred(c)]


def capitals():
    qids = sorted({q for c in countries() for q in c["cap"]})
    vals = " ".join("wd:" + q for q in qids)
    return items(f"VALUES ?item {{ {vals} }}", tag="capitals")


def us_states():
    return items("?item wdt:P31 wd:Q35657 .", tag="usstates")


def us_capitals():
    return items("?st wdt:P31 wd:Q35657 ; wdt:P36 ?item .", tag="uscaps")
