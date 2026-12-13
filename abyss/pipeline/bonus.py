"""Convert the original Abyss dives (dive #92 + the 15 Unlimited sets) into the bonus pool.

    python bonus.py path/to/original/Abyss.html   # writes ../data/bonus.json

Their answer lists and tiers are kept as authored; only the format changes: tiers become codes,
aliases point at answer indexes, and each answer gets the same "1 in N" share estimate as the
season dives (Zipf-like weights over the authored order, most common first).
"""
import json
import os
import re
import sys

from build import POINTS, simulate
from engine import normalize

HERE = os.path.dirname(os.path.abspath(__file__))
OLD = {"plankton": "p", "schooler": "s", "rare": "r", "deepcut": "d", "krillion": "g"}
RANK = {"p": 0, "c": 1, "s": 2, "r": 3, "g": 3.5, "d": 4}


def grab(html, name):
    m = re.search(r"window\." + name + r" = (\{.*?\});\s*(?:</script>|\n)", html, re.S)
    return json.loads(m.group(1))


def convert(p, aliases):
    rows = sorted(enumerate(p["answers"]), key=lambda x: (RANK[OLD[x[1][1]]], x[0]))
    w = [1 / (i + 1.6) ** 1.25 for i in range(len(rows))]
    tot = sum(w)
    a, idx = [], {}
    for k, (_, ans) in enumerate(rows):
        row = [ans[0], OLD[ans[1]], max(2, round(tot / w[k]))]
        if len(ans) > 2 and ans[2]:
            row.append(ans[2])
        idx[ans[0]] = k
        a.append(row)
    al = {}
    for typed, target in (aliases or {}).items():
        n = normalize(typed)
        if target in idx and n and n not in al and all(normalize(r[0]) != n for r in a):
            al[n] = idx[target]
    return {"id": "b-" + p["id"], "text": p["text"], "words": False, "a": a, "al": dict(sorted(al.items()))}


def main(path):
    html = open(path, encoding="utf-8").read()
    daily, unl = grab(html, "__ABYSS_DATA__"), grab(html, "__ABYSS_UNL__")
    sets = [[convert(p, daily.get("aliases", {}).get(p["id"])) for p in daily["prompts"]]]
    for d in unl["dives"]:
        sets.append([convert(p, p.get("aliases")) for p in d["prompts"]])
    out = [{"prompts": ps, "hist": simulate(ps, seed=500 + i)} for i, ps in enumerate(sets)]
    with open(os.path.join(HERE, "..", "data", "bonus.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    print(f"{len(out)} bonus dives, {sum(len(p['a']) for d in out for p in d['prompts'])} answers")


if __name__ == "__main__":
    main(sys.argv[1])
