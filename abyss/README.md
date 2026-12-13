# Abyss: The Daily Dive

A daily naming game. Each dive has seven prompts ("Name a dog breed"), and you get 25 seconds per
prompt to type one valid answer. Rarer answers score more and sink you deeper; a perfect dive is
700 points (7,000 m).

Play it by opening `index.html`. It is one self-contained file that makes no network requests,
and progress is stored in the browser's localStorage.

## Rules

| Tier | Points | Meaning |
| --- | --- | --- |
| Plankton | 10 | the answer everyone blurts out |
| Too Clever | 15 | the "obscure" pick that lots of people reach for |
| Schooler | 30 | well known |
| Rare | 60 | genuinely uncommon |
| Deep Cut | 85 | real, but few people would name it |
| One in a Billion | 100 | hand-picked gems: rare and fun |

- The season is 25 dives. Dive #1 is 13 Dec 2026, and a new dive opens at midnight US Eastern.
  After dive #25 the schedule wraps around (reruns), so there is always a daily dive.
- You get one scored attempt per dive. Past dives can be played from the archive. Only same-day
  dives count toward your streak. Finished dives can be replayed as practice.
- Settings → **Play ahead** unlocks the whole season immediately.
- **Unlimited** draws from 31 bonus dives (the original Abyss sets), which never affect stats.
- Wrong guesses are free. Alternate names, plurals, spacing and word order are accepted
  automatically. Typos are suggested and need a second Enter to confirm.

## How the answer banks are built (`pipeline/`)

1. **Aggregate.** Each prompt in `prompts.py` declares its sources: Wikidata SPARQL queries
   (English labels, English alternate names, and sitelink counts), Wikipedia list articles,
   the ENABLE word list, the CMU Pronouncing Dictionary (for rhymes and silent letters), or a
   hand-written list.
2. **Merge and clean.** Candidates are deduplicated by normalized name. Relabels, drops and
   additions are applied, and an offensive-word list filters word prompts.
3. **Aliases.** Wikidata alternate names, names with the parenthetical removed, people's
   surnames and hand-written aliases are added. Any alias that points at two answers is dropped.
4. **Familiarity.** Each answer gets a blend of:
   - how often its name appears in written text (the `wordfreq` Zipf frequency, with the
     category's head word stripped, e.g. "terrier");
   - how many Wikipedia language editions cover it (Wikidata sitelinks).
5. **Tiers.** Answers are ranked by familiarity and cut into Plankton, Schooler, Rare and Deep
   Cut by list size. A manual pass then pins the obvious answers to Plankton, flags the
   Too Clever traps, picks the gems (with a one-line note) and fixes misranked answers.
6. **Estimates.** Each answer's "about 1 in N divers" comes from Zipf-like weights over the final
   order. Every dive's score curve and percentile come from a simulated crowd of 20,000 divers.

```bash
cd abyss/pipeline
python -m venv .venv && .venv/bin/pip install requests wordfreq
.venv/bin/python build.py              # fetch + build data/dives.json and data/review.txt
.venv/bin/python build.py n-dog        # rebuild and print one prompt's tiers
.venv/bin/python make_page.py          # assemble ../index.html
```

`bonus.py` converts the original Abyss page's dives into `data/bonus.json`, the Unlimited pool.
Fetched sources are cached in `pipeline/cache/`, which is git-ignored.

## Sources and licenses

- [Wikidata](https://www.wikidata.org/) (CC0) and [Wikipedia](https://en.wikipedia.org/) list
  articles (CC BY-SA 4.0). Only names and coverage counts are used.
- [ENABLE word list](https://github.com/dolph/dictionary) (public domain).
- [CMU Pronouncing Dictionary](https://github.com/cmusphinx/cmudict) (BSD-style license).
- [wordfreq](https://github.com/rspeer/wordfreq) frequency data (CC BY-SA 4.0).
- [VT323](https://fonts.google.com/specimen/VT323) font by Peter Hull (SIL Open Font License 1.1),
  embedded in the page.
