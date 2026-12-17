"""Extra source helpers for the bigger banks: Wikipedia category pages, people by name, films by cast/director.

Wikipedia category pages are read as HTML (the API is rate-limited from shared hosts) and followed
through their "next page" links and, optionally, sub-categories. Titles are then enriched through
Wikidata (sitelinks for familiarity, English aliases for matching).
"""
import hashlib
import html as htmllib
import re
import sys
import time
from urllib.parse import quote, unquote

import requests

from sources import UA, _cached, enrich, sparql, strip_tags
from sourcing import items

LIST_TITLE = re.compile(r"^(List|Lists|Outline|Index|Glossary|Timeline|History|Category|Template|Portal|Wikipedia|Draft|File|Book)\b|\bdiscography\b|\bfilmography\b", re.I)


def _get(url):
    for i in range(5):
        try:
            r = requests.get(url, headers={"User-Agent": UA}, timeout=60)
            if r.status_code == 200:
                time.sleep(0.7)
                return r.text
            if r.status_code == 404:
                return ""
        except requests.RequestException:
            pass
        time.sleep(5 * (i + 1))
    raise RuntimeError(f"fetch failed: {url}")


def _cat_page(cat):
    """(member titles, sub-category names) of one category, all pages."""
    titles, subs = [], []
    url = "https://en.wikipedia.org/wiki/Category:" + quote(cat.replace(" ", "_"))
    for _ in range(40):
        h = _get(url)
        if not h:
            break
        m = re.search(r'<div id="mw-subcategories">(.*?)</div>\s*</div>\s*</div>', h, re.S)
        if m:
            subs += [unquote(x).replace("_", " ") for x in re.findall(r'href="/wiki/Category:([^"#?]+)"', m.group(1))]
        m = re.search(r'<div id="mw-pages">(.*?)(?:<div id="mw-category-media"|<div class="printfooter"|<div id="catlinks")', h, re.S)
        if not m:
            break
        sec = m.group(1)
        for href, text in re.findall(r'<li[^>]*><a href="/wiki/([^"#?]+)"[^>]*>(.*?)</a>', sec):
            titles.append(htmllib.unescape(strip_tags(text)))
        nxt = re.search(r'<a href="([^"]+pagefrom=[^"]+)"[^>]*>next page</a>', sec)
        if not nxt:
            break
        url = "https://en.wikipedia.org" + htmllib.unescape(nxt.group(1))
    return titles, sorted(set(subs))


def wpcat_titles(cats, depth=0, skip_sub=None):
    key = "wc-" + hashlib.sha1(("|".join(cats) + f"|{depth}|{skip_sub}").encode()).hexdigest()[:12] + ".json"

    def fetch():
        seen, out, todo = set(), [], [(c, 0) for c in cats]
        while todo:
            c, d = todo.pop(0)
            if c in seen:
                continue
            seen.add(c)
            t, subs = _cat_page(c)
            out += t
            if d < depth:
                todo += [(s, d + 1) for s in subs if not (skip_sub and re.search(skip_sub, s, re.I))]
            if len(seen) > 400:
                break
        print(f"    wpcat {cats[0]}…: {len(seen)} cats, {len(out)} pages", file=sys.stderr, flush=True)
        return sorted(set(out))

    return _cached(key, fetch)


def wpcat(cats, depth=0, skip_sub=None, drop=None, keep=None, strip_paren=True, min_sl=0):
    """Candidates from Wikipedia categories, enriched with sitelinks + aliases."""
    if isinstance(cats, str):
        cats = [cats]
    titles = [t for t in wpcat_titles(cats, depth, skip_sub) if not LIST_TITLE.search(t)]
    info = enrich(titles)
    out = []
    for t in titles:
        meta = info.get(t, {})
        lab = re.sub(r"\s*\([^)]*\)$", "", t).strip() if strip_paren else t
        if drop and re.search(drop, t, re.I):
            continue
        if keep and not re.search(keep, t, re.I):
            continue
        sl = meta.get("sitelinks")
        if sl is not None and sl < min_sl:
            continue
        al = list(meta.get("aliases", []))[:8] + ([t] if lab != t else [])
        out.append({"label": lab, "aliases": al, "sitelinks": sl})
    return out


def qid_of(name, cls="Q5"):
    """The best-known item found by Wikidata's search for this name (optionally of a class), by sitelinks."""
    def fetch():
        c = f"?i wdt:P31 wd:{cls} ." if cls else ""
        rows = sparql(f"""SELECT ?i ?sl WHERE {{
  SERVICE wikibase:mwapi {{ bd:serviceParam wikibase:api "EntitySearch" ; wikibase:endpoint "www.wikidata.org" ;
    mwapi:search "{name}" ; mwapi:language "en" . ?i wikibase:apiOutputItem mwapi:item . }}
  {c} ?i wikibase:sitelinks ?sl .
}} ORDER BY DESC(?sl) LIMIT 1""")
        return rows[0]["i"].rsplit("/", 1)[-1] if rows else None

    q = _cached("q2-" + re.sub(r"\W+", "_", name) + "-" + str(cls) + ".json", fetch)
    if not q:
        raise KeyError(name)
    return q


FILM = "?item wdt:P31/wdt:P279* wd:Q11424 . FILTER NOT EXISTS { ?item wdt:P31/wdt:P279* wd:Q24862 }"


def films_with(name, min_sl=3):
    q = qid_of(name)
    return items(f"?item wdt:P161 wd:{q} . {FILM}", min_sl=min_sl, tag="cast-" + q)


def films_by(*names, min_sl=2):
    ids = [qid_of(n, None if n.endswith("brothers") else "Q5") for n in names]
    qs = " ".join("wd:" + q for q in ids)
    return items(f"VALUES ?d {{ {qs} }} ?item wdt:P57 ?d . {FILM}", min_sl=min_sl, tag="dir-" + "-".join(ids))


def cls(qid, min_sl=3, sub=True, tag=""):
    """Instances of a class (and its subclasses)."""
    path = "wdt:P31/wdt:P279*" if sub else "wdt:P31"
    return items(f"?item {path} wd:{qid} .", min_sl=min_sl, tag=tag or "cls-" + qid)


def subclasses(qid, min_sl=3, tag=""):
    """Kinds of a thing: subclasses of a class ('types of cheese' are subclasses as often as instances)."""
    return items(f"?item wdt:P279+ wd:{qid} .", min_sl=min_sl, tag=tag or "sub-" + qid)


def occ(qid, min_sl=20, tag="", extra=""):
    """People with an occupation, the better-known ones (sitelinks)."""
    return items(f"?item wdt:P106 wd:{qid} ; wdt:P31 wd:Q5 . ?item wikibase:sitelinks ?s0 . FILTER(?s0 >= {min_sl}) {extra}", min_sl=min_sl, tag=tag or f"occ-{qid}-{min_sl}")
