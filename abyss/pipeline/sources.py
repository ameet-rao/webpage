"""Raw data sources for the Abyss answer banks.

Every fetch is cached under cache/ so the pipeline can be re-run offline.

* Encyclopedia: Wikidata (SPARQL) gives each item's English label, its English
  aliases ("also known as") and its sitelink count, i.e. how many language
  editions of Wikipedia have an article on it.
* Wiki pages: Wikipedia list articles, parsed for names Wikidata misses.
* Dictionaries: the ENABLE word list (public domain), CMUdict for
  pronunciations (rhymes, silent letters).
"""
import hashlib
import html as htmllib
import json
import sys
import os
import re
import time

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "cache")
UA = "AbyssAnswerBank/1.0 (offline word-game data build; one query at a time)"
os.makedirs(CACHE, exist_ok=True)


def _cached(name, fetch):
    path = os.path.join(CACHE, name)
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    t0 = time.time()
    print(f"  fetch {name} ...", file=sys.stderr, flush=True)
    data = fetch()
    print(f"  fetch {name} done {time.time() - t0:.1f}s", file=sys.stderr, flush=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
    return data


def sparql(query, tries=3):
    for i in range(tries):
        try:
            r = requests.post(  # POST: long VALUES lists overflow a GET URL (414/431)
                "https://query.wikidata.org/sparql",
                data={"query": query, "format": "json"},
                headers={"User-Agent": UA, "Accept": "application/sparql-results+json"},
                timeout=(15, 75),
            )
        except requests.RequestException as e:
            print(f"    sparql error {type(e).__name__}, retry {i + 1}", file=sys.stderr, flush=True)
            time.sleep(5 * (i + 1))
            continue
        if r.status_code == 200:
            time.sleep(0.6)
            try:
                return [{k: v["value"] for k, v in row.items()} for row in r.json()["results"]["bindings"]]
            except ValueError:  # truncated body: retry
                print(f"    sparql bad JSON, retry {i + 1}", file=sys.stderr, flush=True)
                time.sleep(5 * (i + 1))
                continue
        if r.status_code in (429, 500, 502, 503, 504):
            print(f"    sparql {r.status_code}, retry {i + 1}", file=sys.stderr, flush=True)
            time.sleep(5 * (i + 1))
            continue
        raise RuntimeError(f"SPARQL {r.status_code}: {r.text[:300]}")
    raise RuntimeError("SPARQL failed after retries")


def wd(where, extra_vars="", extra_where="", tag=""):
    """Items matching a SPARQL WHERE body that binds ?item.

    Returns [{qid, label, aliases[], sitelinks, extra...}] with English labels only.
    """
    extra_sel = " ".join(f"(SAMPLE(?{v}) AS ?{v})" for v in extra_vars.split()) if extra_vars else ""
    # Flat pattern + GROUP BY: the query service plans this far faster than a sub-select.
    q = f"""
SELECT ?item ?label ?sl (GROUP_CONCAT(DISTINCT ?alt; separator="|") AS ?alts) {extra_sel} WHERE {{
  {where}
  ?item rdfs:label ?label . FILTER(LANG(?label) = "en")
  ?item wikibase:sitelinks ?sl .
  OPTIONAL {{ ?item skos:altLabel ?alt . FILTER(LANG(?alt) = "en") }}
  {extra_where}
}} GROUP BY ?item ?label ?sl"""
    key = "wd-" + (tag + "-" if tag else "") + hashlib.sha1(q.encode()).hexdigest()[:12] + ".json"

    def fetch():
        rows = sparql(q)
        out = []
        for r in rows:
            d = {
                "qid": r["item"].rsplit("/", 1)[-1],
                "label": r["label"],
                "aliases": [a for a in r.get("alts", "").split("|") if a],
                "sitelinks": int(r.get("sl") or 0),
            }
            for v in extra_vars.split():
                if v in r:
                    d[v] = r[v]
            out.append(d)
        return out

    return _cached(key, fetch)


def wiki_html(title):
    """Raw HTML of an English Wikipedia article (cached)."""
    key = "wp-" + re.sub(r"[^A-Za-z0-9]+", "_", title)[:80] + ".json"

    def fetch():
        for i in range(4):
            r = requests.get("https://en.wikipedia.org/wiki/" + title.replace(" ", "_"), headers={"User-Agent": UA}, timeout=60)
            if r.status_code == 200:
                time.sleep(1.0)
                return {"html": r.text}
            time.sleep(6 * (i + 1))
        raise RuntimeError(f"wiki {title}: {r.status_code}")

    return _cached(key, fetch)["html"]


def strip_tags(s):
    s = re.sub(r"<sup.*?</sup>", "", s, flags=re.S)
    s = re.sub(r"<[^>]+>", "", s)
    return htmllib.unescape(s).replace("\xa0", " ").strip()


def body(h):
    """Article content only: drop the skin's menus, language links and the table of contents."""
    if 'id="mw-content-text"' in h:
        h = h.split('id="mw-content-text"', 1)[1]
    h = re.sub(r'<div[^>]+(?:id="toc"|class="[^"]*(?:toc|hatnote|infobox|sidebar|navbox|shortdescription)[^"]*")[^>]*>.*?</div>', "", h, flags=re.S)
    h = re.sub(r'<table[^>]+class="[^"]*(?:infobox|sidebar|navbox|vertical-navbox)[^"]*"[^>]*>.*?</table>', "", h, flags=re.S)
    return h


def wiki_links(title, section_re=None, within="li"):
    return [t for t, _ in wiki_entries(title, within)]


def wiki_entries(title, within="li"):
    """Link texts of list items (or table cells) in a Wikipedia article: a cheap list parser."""
    h = wiki_html(title)
    h = body(h)
    h = re.split(r'<div[^>]+class="[^"]*(?:navbox|reflist)', h)[0]
    h = re.split(r'<h2[^>]*id="(?:See_also|References|Notes|External_links|Further_reading|Sources|Bibliography)"', h)[0]
    out = []
    if within == "li":
        for li in re.findall(r"<li(?:\s[^>]*)?>(.*?)</li>", h, flags=re.S):
            m = re.search(r'<a [^>]*href="[^"]*/wiki/([^"#:]+)"[^>]*>(.*?)</a>', li, flags=re.S)
            if m:
                out.append((strip_tags(m.group(2)), m.group(1)))
    else:
        col = within[2:] if within.startswith("td") and len(within) > 2 else "0"
        for row in re.findall(r"<tr(?:\s[^>]*)?>(.*?)</tr>", h, flags=re.S):
            cells = re.findall(r"<t([dh])(?:\s[^>]*)?>(.*?)</t[dh]>", row, flags=re.S)
            cells = [c for c in cells]
            if not cells or len(cells) <= int(col):
                continue
            kind, cell = cells[int(col)]
            m = re.search(r'<a [^>]*href="[^"]*/wiki/([^"#:]+)"[^>]*>(.*?)</a>', cell, flags=re.S)
            if m:
                out.append((strip_tags(m.group(2)), m.group(1)))
    return out


def enrich(titles):
    """Map English Wikipedia article titles to Wikidata sitelinks + English aliases."""
    from urllib.parse import unquote

    titles = sorted({unquote(t).replace("_", " ") for t in titles})
    key = "en-" + hashlib.sha1("|".join(titles).encode()).hexdigest()[:12] + ".json"

    def fetch():
        out = {}
        for i in range(0, len(titles), 250):
            chunk = titles[i:i + 250]
            vals = " ".join('"' + t.replace("\\", "").replace('"', '\\"') + '"@en' for t in chunk)
            rows = sparql(f"""SELECT ?t ?sl (GROUP_CONCAT(DISTINCT ?alt; separator="|") AS ?alts) WHERE {{
  VALUES ?t {{ {vals} }}
  ?a schema:about ?item ; schema:isPartOf <https://en.wikipedia.org/> ; schema:name ?t .
  ?item wikibase:sitelinks ?sl .
  OPTIONAL {{ ?item skos:altLabel ?alt . FILTER(LANG(?alt) = "en") }}
}} GROUP BY ?t ?sl""")
            for r in rows:
                out[r["t"]] = {"sitelinks": int(r["sl"]), "aliases": [a for a in r.get("alts", "").split("|") if a]}
        return out

    return _cached(key, fetch)


def enwiki_titles(qids):
    """Map Wikidata QIDs to their English Wikipedia article titles (usually the common name)."""
    qids = sorted(set(qids))
    key = "ew-" + hashlib.sha1("|".join(qids).encode()).hexdigest()[:12] + ".json"

    def fetch():
        out = {}
        for i in range(0, len(qids), 300):
            vals = " ".join("wd:" + q for q in qids[i:i + 300])
            for r in sparql(f"""SELECT ?item ?t WHERE {{
  VALUES ?item {{ {vals} }}
  ?a schema:about ?item ; schema:isPartOf <https://en.wikipedia.org/> ; schema:name ?t .
}}"""):
                out[r["item"].rsplit("/", 1)[-1]] = r["t"]
        return out

    return _cached(key, fetch)


_words = None


def enable_words():
    global _words
    if _words is None:
        with open(os.path.join(CACHE, "enable1.txt")) as f:
            _words = [w.strip() for w in f if w.strip()]
    return _words


_cmu = None


def cmudict():
    """word -> list of pronunciations (list of ARPAbet phones)."""
    global _cmu
    if _cmu is None:
        _cmu = {}
        with open(os.path.join(CACHE, "cmudict.dict"), encoding="utf-8") as f:
            for line in f:
                line = line.split("#")[0].strip()
                if not line:
                    continue
                w, *ph = line.split()
                w = re.sub(r"\(\d+\)$", "", w)
                _cmu.setdefault(w, []).append(ph)
    return _cmu


_bad = None


def badwords():
    global _bad
    if _bad is None:
        with open(os.path.join(CACHE, "badwords.txt"), encoding="utf-8") as f:
            _bad = {w.strip().lower() for w in f if w.strip()}
        _bad |= {"sexy", "sexily", "sexier", "sexiest", "boozy", "nazi", "nazis", "jizz", "jism", "jizzes"}
    return _bad
