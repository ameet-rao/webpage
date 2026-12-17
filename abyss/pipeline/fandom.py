"""Fandom (MediaWiki) category crawler: the long tail of fictional characters.

Encyclopedias only cover the main cast; each franchise's own wiki names every character. Pages are
taken from the given categories (article namespace only), with the page length as a familiarity
signal: a long article is a character people know, a stub is a deep cut.
"""
import hashlib
import re
import sys
import time

import requests

from engine import zipf
from sources import UA, _cached

SKIP = re.compile(r"\(|^(Unidentified|Unknown|Unnamed|List of|Template|User|File)\b|\b(family|'s (father|mother|son|daughter|wife|husband))\b|^\d", re.I)


def _members(wiki, cat):
    out, cont = [], {}
    for _ in range(60):
        params = {"action": "query", "generator": "categorymembers", "gcmtitle": "Category:" + cat, "gcmnamespace": 0,
                  "gcmlimit": 500, "prop": "info", "format": "json", **cont}
        for i in range(4):
            try:
                r = requests.get(f"https://{wiki}.fandom.com/api.php", params=params, headers={"User-Agent": UA}, timeout=60)
                if r.status_code == 200:
                    break
            except requests.RequestException:
                pass
            time.sleep(4 * (i + 1))
        else:
            raise RuntimeError(f"fandom {wiki} {cat}: failed")
        j = r.json()
        for p in j.get("query", {}).get("pages", {}).values():
            out.append((p["title"], p.get("length", 0)))
        time.sleep(0.4)
        if "continue" not in j:
            break
        cont = {k: v for k, v in j["continue"].items()}
    return out


NAMEWORD = re.compile(r"^(?:[A-Z0-9\u00C0-\u024F'\"-]|(?:the|of|de|la|le|el|von|van|der|da|di|du|and|y|al|bin|ibn|in|on|du)$)")


def is_name(t):
    """'Cedric Diggory' or 'Lord of the Rings' is a name; 'Girl whose quill was taken by Cedric' is a description."""
    words = t.split()
    return len(words) <= 6 and all(NAMEWORD.match(w) for w in words)


def fandom(wiki, cats, min_len=1500, drop=None, weight=0.4):
    """Candidates from fandom categories: [{label, aliases, sitelinks: None, fam}] (fam in 0..weight)."""
    key = f"fd-{wiki}-" + hashlib.sha1("|".join(cats).encode()).hexdigest()[:10] + ".json"

    def fetch():
        seen = {}
        for c in cats:
            for t, n in _members(wiki, c):
                seen[t] = max(n, seen.get(t, 0))
            print(f"    {wiki}:{c} -> {len(seen)}", file=sys.stderr, flush=True)
        return sorted(seen.items())

    rows = [(t, n) for t, n in _cached(key, fetch) if n >= min_len and not SKIP.search(t) and is_name(t) and not re.search(r"\d|incidental", t, re.I)
            and not (drop and re.search(drop, t)) and not (" " not in t and zipf(t) >= 3.3)]  # a bare common word or first name ("Tom")
    lens = sorted(n for _, n in rows)
    pos = {}
    for i, n in enumerate(lens):
        pos.setdefault(n, i)
    m = max(1, len(lens) - 1)
    return [{"label": t, "aliases": [], "sitelinks": None, "fam": weight * pos[n] / m, "tail": True} for t, n in rows]
