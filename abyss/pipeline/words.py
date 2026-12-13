"""Dictionary-sourced answer sets (ENABLE word list + CMUdict pronunciations).

Each function returns a list of plain words. Familiarity for these comes
purely from the written-text frequency database (wordfreq), so they are
"scored entirely mechanically".
"""
import re

from sources import badwords, body, cmudict, enable_words, wiki_html, strip_tags

VOW = set("aeiou")


def _clean(ws):
    bad = badwords()
    return sorted({w for w in ws if w not in bad and len(w) >= 2})


def ending(suffix, min_len=None):
    n = min_len or len(suffix) + 2
    return _clean(w for w in enable_words() if w.endswith(suffix) and len(w) >= n and not w.endswith(suffix + "s"))


def containing(sub, min_len=None):
    n = min_len or len(sub) + 1
    return _clean(w for w in enable_words() if sub in w and len(w) >= n)


def starting(pre, min_len=3):
    return _clean(w for w in enable_words() if w.startswith(pre) and len(w) >= min_len)


def palindromes():
    return _clean(w for w in enable_words() if len(w) >= 3 and w == w[::-1])


def all_vowels():
    return _clean(w for w in enable_words() if VOW <= set(w))


def q_no_u():
    return _clean(w for w in enable_words() if re.search(r"q(?!u)", w))


def two_doubles():
    return _clean(w for w in enable_words() if len(set(m.group(0) for m in re.finditer(r"(.)\1", w))) >= 2 or len(re.findall(r"(.)\1", w)) >= 2)


def no_vowels(min_len=3):
    return _clean(w for w in enable_words() if len(w) >= min_len and not (VOW & set(w)) and "y" in w)


def reversals():
    s = set(enable_words())
    return _clean(w for w in s if len(w) >= 3 and w[::-1] in s and w != w[::-1])


def abc_run():
    """Contains three consecutive alphabet letters in order (like 'DEF' in 'defend')."""
    runs = ["abc", "bcd", "cde", "def", "efg", "fgh", "ghi", "hij", "ijk", "jkl", "klm", "lmn", "mno", "nop", "opq", "pqr", "qrs", "rst", "stu", "tuv", "uvw", "vwx", "wxy", "xyz"]
    return _clean(w for w in enable_words() if any(r in w for r in runs))


def alphabetical(min_len=5):
    return _clean(w for w in enable_words() if len(w) >= min_len and list(w) == sorted(w))


def _rhyme_part(ph):
    # from the last stressed vowel to the end
    idx = [i for i, p in enumerate(ph) if p[-1] in "12"]
    if not idx:
        idx = [i for i, p in enumerate(ph) if p[-1].isdigit()]
    if not idx:
        return None
    return tuple(p.rstrip("012") for p in ph[idx[-1]:])


def rhymes(word):
    cmu = cmudict()
    targets = {_rhyme_part(p) for p in cmu[word]}
    words = set(enable_words())
    out = []
    for w, prons in cmu.items():
        if w == word or w not in words:
            continue
        if any(_rhyme_part(p) in targets for p in prons):
            out.append(w)
    return _clean(out)


def gh_as_f():
    cmu, words = cmudict(), set(enable_words())
    out = []
    for w, prons in cmu.items():
        if w in words and "gh" in w and "f" not in w.replace("gh", "") and "ph" not in w:
            if any("F" in p for p in prons):
                out.append(w)
    return _clean(out)


def silent_k():
    cmu, words = cmudict(), set(enable_words())
    return _clean(w for w, prons in cmu.items() if w in words and w.startswith("kn") and any(p[0] == "N" for p in prons))


def loanwords(title):
    """Words from a Wikipedia 'List of English words of X origin' article: the bold/linked head of each list item."""
    h = wiki_html(title)
    h = body(h)
    h = re.split(r'<h2[^>]*id="(?:See_also|References|Notes|External_links|Further_reading|Sources)"', h)[0]
    words = set(enable_words())
    out = set()
    for li in re.findall(r"<li(?:\s[^>]*)?>(.*?)</li>", h, flags=re.S):
        first = re.split(r"[:–—(,]|\s-\s", strip_tags(li))[0].strip().lower()
        if re.fullmatch(r"[a-z][a-z \-']{1,24}", first) and (first in words or " " in first or "-" in first):
            out.add(first)
    for dt in re.findall(r"<dt(?:\s[^>]*)?>(.*?)</dt>", h, flags=re.S):
        first = strip_tags(dt).strip().lower()
        if re.fullmatch(r"[a-z][a-z \-']{1,24}", first):
            out.add(first)
    return _clean(out)


def reversals_known():
    """Words whose reversal is a different, reasonably common word (STRESSED -> DESSERTS)."""
    from wordfreq import zipf_frequency as z

    s = set(enable_words())
    out = []
    for w in s:
        r = w[::-1]
        if len(w) >= 3 and r in s and r != w:
            a, b = z(w, "en"), z(r, "en")
            if max(a, b) >= 2.5 and min(a, b) >= 1.0:
                out.append(w)
    return _clean(out)


def ough():
    return containing("ough", 5)
