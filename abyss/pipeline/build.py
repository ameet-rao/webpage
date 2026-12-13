"""Build abyss/data/dives.json from prompts.py.

    python build.py            # build everything (fetches anything not cached)
    python build.py g-africa   # rebuild + print one prompt's review
"""
import json
import os
import random
import re
import sys
import traceback

import prompts as PR
from engine import build_prompt, normalize
from sources import enrich

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "data")
TCODE = {"plankton": "p", "tooclever": "c", "schooler": "s", "rare": "r", "deepcut": "d", "gem": "g"}
POINTS = {"p": 10, "c": 15, "s": 30, "r": 60, "d": 85, "g": 100}
START = "2026-12-13"


def candidates(spec):
    cands = spec["src"]()
    out = []
    for c in cands:  # "Zucchini / Courgette": one answer, the rest become aliases
        if " / " in c["label"]:
            first, *rest = [p.strip() for p in c["label"].split(" / ")]
            c = {**c, "label": first, "aliases": list(c.get("aliases", [])) + rest}
        out.append(c)
    cands = out
    if spec.get("keep_re"):
        cands = [c for c in cands if re.search(spec["keep_re"], c["label"], re.I)]
    if spec.get("drop_re"):
        cands = [c for c in cands if not re.search(spec["drop_re"], c["label"], re.I)]
    if spec.get("rel_re"):
        out = []
        for c in cands:
            lab = re.sub(spec["rel_re"], "", c["label"], flags=re.I).strip()
            out.append({**c, "label": lab, "aliases": c["aliases"] + ([c["label"]] if lab != c["label"] else [])})
        cands = out
    if spec.get("split"):
        out = []
        for c in cands:
            parts = [p.strip() for p in c["label"].split(spec["split"])]
            if len(parts) > 1:
                out.extend({"label": p, "aliases": [], "sitelinks": None} for p in parts if p)
            else:
                out.append(c)
        cands = out
    if spec.get("enrich_titles"):
        info = enrich([c["label"] for c in cands])
        cands = [{**c, "sitelinks": info.get(c["label"], {}).get("sitelinks"), "aliases": c["aliases"] + info.get(c["label"], {}).get("aliases", [])[:6]} for c in cands]
    return cands


def compile_prompt(pid):
    spec = PR.P[pid]
    recs, alias_map, final = build_prompt(spec, candidates(spec))
    pos = {i: k for k, i in enumerate(final)}
    answers = []
    for i in final:
        r = recs[i]
        row = [r["label"], TCODE[r["tier"]], max(2, round(1 / max(r["share"], 1e-9)))]
        if r.get("quip"):
            row.append(r["quip"])
        answers.append(row)
    al = {n: pos[i] for n, i in sorted(alias_map.items())}
    return {"id": pid, "text": spec["text"], "words": spec.get("kind") == "words", "a": answers, "al": al}


def simulate(prompts, n=20000, seed=7):
    """Score distribution of a simulated crowd: each diver leans away from the obvious
    (picks proportional to share^0.45) and sometimes blanks."""
    rnd = random.Random(seed)
    tables = []
    for p in prompts:
        w = [row[2] ** -0.45 for row in p["a"]]
        tot = sum(w)
        cum, acc = [], 0.0
        for x in w:
            acc += x / tot
            cum.append(acc)
        pts = [POINTS[row[1]] for row in p["a"]]
        tables.append((cum, pts))
    hist = [0] * 71
    for _ in range(n):
        s = 0
        for cum, pts in tables:
            if rnd.random() < 0.09:
                continue
            u = rnd.random()
            lo, hi = 0, len(cum) - 1
            while lo < hi:
                mid = (lo + hi) // 2
                if cum[mid] < u:
                    lo = mid + 1
                else:
                    hi = mid
            s += pts[lo]
        hist[min(70, s // 10)] += 1
    return hist


def review(p):
    from collections import Counter

    c = Counter(r[1] for r in p["a"])
    lines = [f"[{p['id']}] {p['text']}  n={len(p['a'])} aliases={len(p['al'])}  " + " ".join(f"{k}:{c.get(k, 0)}" for k in "pcsrdg")]
    for t in "pcsg":
        lines.append(f"  {t}: " + ", ".join(r[0] for r in p["a"] if r[1] == t)[:400])
    lines.append("  r: " + ", ".join(r[0] for r in p["a"] if r[1] == "r")[:300])
    lines.append("  d(last): " + ", ".join(r[0] for r in p["a"] if r[1] == "d")[-200:])
    return "\n".join(lines)


def main():
    only = sys.argv[1:]
    if only:
        for pid in only:
            print(review(compile_prompt(pid)))
        return
    os.makedirs(OUT, exist_ok=True)
    built, errors, rev = {}, [], []
    for pid in PR.P:
        print(f"[{pid}]", file=sys.stderr, flush=True)
        try:
            built[pid] = compile_prompt(pid)
            rev.append(review(built[pid]))
        except Exception as e:
            errors.append(f"{pid}: {type(e).__name__}: {e}")
            traceback.print_exc(limit=1)
    with open(os.path.join(OUT, "review.txt"), "w", encoding="utf-8") as f:
        f.write("\n\n".join(rev))
    if errors:
        print("\n".join(errors))
        sys.exit(1)
    dives = []
    for n, ids in enumerate(PR.days(), start=1):
        ps = [built[i] for i in ids]
        dives.append({"n": n, "prompts": ps, "hist": simulate(ps, seed=n)})
    data = {"start": START, "points": POINTS, "dives": dives}
    with open(os.path.join(OUT, "dives.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    size = os.path.getsize(os.path.join(OUT, "dives.json"))
    print(f"wrote {len(dives)} dives, {sum(len(p['a']) for d in dives for p in d['prompts'])} answers, {size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
