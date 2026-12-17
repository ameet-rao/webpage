"""Rebuild the Unlimited pool (data/bonus.json) through the full pipeline.

The original hand-authored lists stay in every bank (nothing that used to count stops counting), their
plankton picks and One-in-a-Billion quips are kept, and each prompt gets the encyclopedic long tail:
the matching season prompt's sources (SAME) or its own Wikidata / Wikipedia / fandom sources (NEW).
Familiarity and tiers then come from the same engine as the season dives.

    python bonus2.py            # writes ../data/bonus.json from ../data/bonus_authored.json
    python bonus2.py b-115-p3   # review one prompt
"""
import copy
import json
import os
import sys
import re
import traceback

import prompts as PR
from build import TCODE, candidates, review, simulate
from engine import build_prompt, normalize
from fandom import fandom
from more import cls, films_by, films_with, occ, qid_of, subclasses, wpcat
from sources import enrich
from sourcing import items, taxon

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
CODE_T = {v: k for k, v in TCODE.items()}

SAME = {
    "b-101-p1": "h-president", "b-101-p5": "g-africa", "b-101-p7": "g-parks", "b-102-p1": "s-moon", "b-102-p5": "h-roman", "b-102-p6": "n-cat",
    "b-103-p2": "h-norse", "b-103-p3": "s-element", "b-104-p2": "g-asia", "b-104-p3": "s-currency", "b-104-p4": "s-browser", "b-104-p5": "g-desert",
    "b-104-p6": "s-instrument", "b-104-p7": "p-disney", "b-105-p2": "s-constellation", "b-105-p6": "h-greek", "b-106-p3": "g-europe", "b-107-p5": "g-island",
    "b-107-p7": "p-board", "b-108-p1": "f-spice", "b-108-p7": "p-console", "b-109-p2": "g-lake", "b-109-p5": "g-usstate", "b-109-p6": "h-nba",
    "b-109-p7": "p-pixar", "b-110-p1": "g-uscity", "b-110-p3": "s-car", "b-110-p6": "s-social", "b-111-p1": "p-ghibli", "b-111-p4": "f-pasta",
    "b-111-p5": "p-shakespeare", "b-111-p6": "h-martial", "b-112-p1": "f-cheese", "b-112-p4": "n-dog", "b-112-p5": "g-landlocked", "b-112-p7": "p-mcu",
    "b-113-p2": "g-sea", "b-113-p6": "p-beatles", "b-113-p7": "f-fruit", "b-114-p1": "s-probe", "b-114-p2": "h-monarch", "b-114-p3": "s-proglang",
    "b-114-p4": "f-dessert", "b-114-p6": "h-nfl", "b-115-p3": "p-hp", "b-115-p6": "s-language", "b-115-p7": "f-veg", "b-116-p1": "f-sandwich",
    "b-116-p5": "n-snake", "b-116-p6": "p-simpsons", "b-117-p3": "n-primate", "b-117-p4": "s-mineral", "b-117-p5": "s-crypto", "b-117-p6": "h-pm",
    "b-117-p7": "n-horse", "b-119-p1": "g-olympics", "b-119-p3": "f-coffee", "b-120-p3": "n-shark", "b-120-p4": "p-sitcom", "b-121-p2": "p-starwars",
    "b-121-p7": "p-tswift", "b-122-p5": "n-whale", "b-123-p2": "n-dino", "b-123-p6": "f-sauce", "b-124-p4": "f-soup", "b-125-p1": "f-fastfood",
    "b-126-p3": "s-os", "b-126-p4": "n-bird", "b-128-p7": "f-choc", "b-129-p2": "p-anime", "b-129-p7": "p-musical", "b-105-p5": "n-whale",
    "b-115-p5": "n-marsupial", "b-115-p4": "g-volcano", "b-119-p5": "p-avengers",
}



def descs(qids):
    """English Wikidata descriptions ('German composer (1770-1827)'), batched and cached."""
    import hashlib
    from sources import _cached, sparql
    qids = sorted({q for q in qids if q})
    out = {}
    for i in range(0, len(qids), 400):
        chunk = qids[i:i + 400]
        q = "SELECT ?item ?d WHERE { VALUES ?item { %s } ?item schema:description ?d . FILTER(LANG(?d) = \"en\") }" % " ".join("wd:" + x for x in chunk)
        key = "ds-" + hashlib.sha1(q.encode()).hexdigest()[:12] + ".json"
        rows = _cached(key, lambda: [{"q": r["item"].rsplit("/", 1)[-1], "d": r["d"]} for r in sparql(q)])
        out.update({r["q"]: r["d"] for r in rows})
    return out


def D(src, pat):
    """Keep only rows whose Wikidata description matches pat: famous for *this* (a 'composer', not any singer)."""
    def run():
        rows = src() if callable(src) else src
        ds = descs([r.get("qid") for r in rows])
        return [r for r in rows if re.search(pat, ds.get(r.get("qid"), ""), re.I)]
    return run


def Dnot(src, pat):
    """Drop rows whose Wikidata description matches pat ('species of bird')."""
    def run():
        rows = src() if callable(src) else src
        ds = descs([r.get("qid") for r in rows])
        return [r for r in rows if not re.search(pat, ds.get(r.get("qid"), ""), re.I)]
    return run


def minus(src, other):
    """src without anything that is also in other (birds are reptiles to a taxonomist, not to a player)."""
    def run():
        bad = {normalize(r["label"]) for r in other()}
        return [r for r in src() if normalize(r["label"]) not in bad]
    return run


def W(where, min_sl=3, tag=""):
    # the sitelinks filter sits inside the query, so big classes (islands, battles) don't time out
    return lambda: items(f"?item wikibase:sitelinks ?s0 . FILTER(?s0 >= {min_sl}) {where}", min_sl=min_sl, tag=tag)


def city_in(country, types, min_sl):
    t = " ".join("wd:" + x for x in types)
    return W(f"?item wdt:P17 wd:{country} ; wdt:P31 ?t . VALUES ?t {{ {t} }}", min_sl, tag=f"city-{country}-{min_sl}")


def dish_of(country, min_sl=3):
    return W(f"?item wdt:P495 wd:{country} ; wdt:P31/wdt:P279* wd:Q746549 .", min_sl, tag=f"dish-{country}")


def cat(*cats, depth=0, **kw):
    return lambda: wpcat(list(cats), depth=depth, **kw)


FEMALE = "?item wdt:P21 wd:Q6581072 ."
NEW = {
    "b-92-p4": dict(src=lambda: films_with("Natalie Portman"), fam="sl"),
    "b-101-p2": dict(src=cat("Grand Slam (tennis) champions in men's singles"), fam="sl", people=True),
    "b-101-p3": dict(src=cat("English rock music groups", "Scottish rock music groups", "Welsh rock music groups", "English pop music groups", min_sl=12), fam="sl"),
    "b-101-p4": dict(src=cat("Ridesharing companies", "Vehicle for hire companies", min_sl=2), fam="sl"),
    "b-101-p6": dict(src=lambda: subclasses("Q173453", min_sl=4), fam="mix"),
    "b-102-p2": dict(src=lambda: subclasses("Q1798603", min_sl=4), fam="mix"),
    "b-102-p3": dict(src=lambda: wpcat(["Insect common names"]) + PR.P["n-butterfly"]["src"](), fam="mix"),
    "b-102-p7": dict(src=W("?item wdt:P31 wd:Q7058673 .", 10, "vgseries"), fam="sl"),
    "b-103-p1": dict(src=cat("Instant messaging clients", "VoIP software", "Videotelephony", min_sl=6), fam="sl"),
    "b-103-p4": dict(src=W("?item wdt:P31/wdt:P279* wd:Q134768 .", 2, "cocktails"), fam="mix"),
    "b-103-p5": dict(src=lambda: occ("Q205375", 30), fam="sl", people=True, drop=["Christopher Columbus", "Thomas Jefferson", "Bill Gates", "Albert Einstein"]),
    "b-103-p7": dict(src=cat("Trees of North America", "Trees of Europe", "Garden plants", min_sl=15), fam="mix"),
    "b-105-p1": dict(src=lambda: films_with("Tom Hanks"), fam="sl"),
    "b-105-p4": dict(src=lambda: films_with("Keanu Reeves"), fam="sl"),
    "b-106-p4": dict(src=W("?item wdt:P31 wd:Q1549591 ; wdt:P17 ?c . ?c wdt:P30 wd:Q46 . FILTER NOT EXISTS { ?item wdt:P1376 ?x . ?x wdt:P31 wd:Q3624078 }", 25, "eucity"), fam="mix"),
    "b-106-p5": dict(src=cat("Films directed by Steven Spielberg"), fam="sl"),
    "b-106-p6": dict(src=lambda: occ("Q901", 70), fam="sl", people=True),
    "b-107-p1": dict(src=W("?item wdt:P136 wd:Q8341 ; wdt:P31 wd:Q5 .", 25, "jazzmen"), fam="sl", people=True),
    "b-107-p2": dict(src=cat("Cities in Canada", depth=1, min_sl=5), fam="mix"),
    "b-107-p3": dict(src=lambda: taxon("Q10811", min_sl=15), fam="mix"),
    "b-107-p4": dict(src=cat("Integrated development environments", "Text editors", min_sl=6), fam="sl"),
    "b-108-p2": dict(src=lambda: occ("Q11900058", 30), fam="sl", people=True),
    "b-108-p4": dict(src=cat("Rivers of Europe", depth=2, min_sl=15, skip_sub=r"tributar|^List|canal|estuar|delta"), fam="mix", drop_re=r"\bbasin\b|\bvalley\b"),
    "b-108-p5": dict(src=lambda: occ("Q11631", 12), fam="sl", people=True),
    "b-109-p1": dict(src=lambda: films_with("Leonardo DiCaprio"), fam="sl"),
    "b-109-p3": dict(src=lambda: occ("Q170790", 45), fam="sl", people=True),
    "b-110-p5": dict(src=cat("Formula One drivers", "Formula One drivers by nationality", depth=2, skip_sub=r"team|season|race|championship|world champions", min_sl=5), fam="sl", people=True),
    "b-110-p7": dict(src=W("?item wdt:P31 wd:Q23442 .", 40, "islands40"), fam="mix"),
    "b-111-p2": dict(src=lambda: films_with("Meryl Streep"), fam="sl"),
    "b-112-p2": dict(src=lambda: occ("Q1028181", 60), fam="sl", people=True),
    "b-112-p6": dict(src=cat("Films directed by Tim Burton"), fam="sl"),
    "b-113-p3": dict(src=cat("Films directed by Alfred Hitchcock"), fam="sl"),
    "b-113-p5": dict(src=lambda: occ("Q36834", 60), fam="sl", people=True),
    "b-115-p2": dict(src=cat("Films directed by Martin Scorsese"), fam="sl"),
    "b-116-p2": dict(src=lambda: occ("Q855091", 40), fam="sl", people=True),
    "b-116-p3": dict(src=W("?item wdt:P31/wdt:P279* wd:Q1569167 .", 10, "vgchars"), fam="sl", people=True),
    "b-116-p4": dict(src=lambda: subclasses("Q22676", min_sl=4), fam="mix"),
    "b-116-p7": dict(src=W("?item wdt:P31 wd:Q1344 .", 10, "operas"), fam="sl"),
    "b-117-p1": dict(src=W("?item wdt:P31 wd:Q10978 .", 3, "grapes"), fam="mix"),
    "b-117-p2": dict(src=lambda: taxon("Q7377", min_sl=30), fam="mix"),
    "b-118-p2": dict(src=W("?item wdt:P31 wd:Q178561 .", 30, "battles"), fam="sl"),
    "b-118-p3": dict(src=W("?item wdt:P31 ?t . VALUES ?t { wd:Q28640 wd:Q12737077 }", 30, "jobs"), fam="mix"),
    "b-118-p4": dict(src=W("?item wdt:P31 ?t . VALUES ?t { wd:Q12280 wd:Q158218 wd:Q537127 wd:Q1825472 wd:Q158555 }", 20, "bridges"), fam="sl"),
    "b-118-p5": dict(src=W("{ ?item wdt:P176 wd:Q312 } UNION { ?item wdt:P178 wd:Q312 }", 8, "apple"), fam="sl"),
    "b-118-p6": dict(src=lambda: occ("Q49757", 60), fam="sl", people=True),
    "b-118-p7": dict(src=lambda: occ("Q13156709", 15), fam="sl", people=True),
    "b-119-p2": dict(src=cat("Films directed by Ron Howard"), fam="sl"),
    "b-119-p4": dict(src=W("?item wdt:P31 wd:Q581714 .", 20, "animseries"), fam="sl"),
    "b-119-p6": dict(src=lambda: films_with("Nicolas Cage"), fam="sl"),
    "b-120-p1": dict(src=dish_of("Q96"), fam="mix"),
    "b-120-p2": dict(src=W("?item wdt:P31 wd:Q12136 .", 45, "disease"), fam="mix"),
    "b-120-p5": dict(src=W("?item wdt:P50 wd:Q35064 .", 3, "christie"), fam="sl"),
    "b-120-p6": dict(src=dish_of("Q17"), fam="mix"),
    "b-120-p7": dict(src=W("?item wdt:P31 ?t ; wdt:P495 wd:Q30 . VALUES ?t { wd:Q215380 wd:Q5741069 }", 30, "usbands"), fam="sl"),
    "b-121-p1": dict(src=lambda: films_with("Robert De Niro"), fam="sl"),
    "b-121-p3": dict(src=W("?item wdt:P31 wd:Q930752 .", 10, "medspec"), fam="mix"),
    "b-121-p5": dict(src=W("?item wdt:P39 wd:Q37110 .", 10, "pharaohs"), fam="sl", people=True),
    "b-121-p6": dict(src=W("?item wdt:P31 wd:Q235557 .", 15, "fileformats"), fam="sl"),
    "b-122-p2": dict(src=W("?item wdt:P31 ?t . VALUES ?t { wd:Q33506 wd:Q207694 }", 45, "museums"), fam="sl"),
    "b-122-p3": dict(src=lambda: films_with("Brad Pitt"), fam="sl"),
    "b-122-p6": dict(src=lambda: subclasses("Q28823", min_sl=6), fam="mix"),
    "b-122-p7": dict(src=lambda: occ("Q937857", 70), fam="sl", people=True),
    "b-123-p1": dict(src=cat("Films directed by the Coen brothers"), fam="sl"),
    "b-123-p3": dict(src=W("?item wdt:P31/wdt:P279* wd:Q47574 .", 20, "units"), fam="mix"),
    "b-123-p4": dict(src=W("?item wdt:P31 wd:Q476028 .", 40, "clubs"), fam="sl"),
    "b-123-p5": dict(src=city_in("Q183", ["Q1549591", "Q42744322", "Q253030"], 25), fam="mix"),
    "b-124-p1": dict(src=lambda: subclasses("Q3773693", min_sl=4) + wpcat(["Kitchenware", "Cooking appliances", "Food preparation utensils", "Kitchen knives", "Home appliances"], min_sl=3), fam="mix"),
    "b-124-p2": dict(src=lambda: occ("Q42973", 35), fam="sl", people=True),
    "b-124-p3": dict(src=city_in("Q38", ["Q747074", "Q1549591"], 45), fam="mix"),
    "b-124-p5": dict(src=lambda: occ("Q3665646", 45), fam="sl", people=True),
    "b-124-p6": dict(src=W("?item wdt:P279+ wd:Q42889 .", 25, "vehicles25"), fam="mix"),
    "b-124-p7": dict(src=W("?item wdt:P413 wd:Q622747 .", 10, "qbs"), fam="sl", people=True),
    "b-125-p2": dict(src=lambda: subclasses("Q11422", min_sl=8), fam="mix"),
    "b-125-p3": dict(src=W("?item wdt:P31 wd:Q11173 .", 60, "compounds"), fam="mix"),
    "b-125-p4": dict(src=W("?item wdt:P452 ?ind . VALUES ?ind { wd:Q11661 wd:Q880371 wd:Q2142888 wd:Q1144072 wd:Q581105 wd:Q11016 }", 30, "techco"), fam="sl"),
    "b-125-p6": dict(src=cat("Liqueurs", "Distilled drinks", depth=1, min_sl=4), fam="mix"),
    "b-125-p7": dict(src=W("?item wdt:P31 wd:Q5398426 ; wdt:P136 wd:Q1366112 .", 25, "tvdrama"), fam="sl"),
    "b-126-p1": dict(src=lambda: wpcat(["Middle-earth characters"], depth=1, min_sl=2) + fandom("lotr", ["Hobbits", "Elves", "Dwarves", "Wizards", "Ainur", "Men", "Orcs"], min_len=2500),
                     fam="mix", people=True, chars=True, drop_re=r"Middle-earth|Tolkien|^Company of|peoples|^List"),
    "b-126-p2": dict(src=lambda: occ("Q177220", 70, tag="fsinger", extra=FEMALE), fam="sl", people=True),
    "b-126-p5": dict(src=lambda: occ("Q17125263", 12), fam="sl", people=True),
    "b-126-p6": dict(src=city_in("Q29", ["Q2074737", "Q1549591"], 40), fam="mix"),
    "b-126-p7": dict(src=W("?item wdt:P31 wd:Q188451 .", 25, "genres"), fam="mix"),
    "b-127-p2": dict(src=city_in("Q17", ["Q494721", "Q1549591", "Q1059478"], 15), fam="mix", rel_re=r"-shi$"),
    "b-127-p3": dict(src=W("?item wdt:P31 wd:Q968159 .", 15, "artmov"), fam="mix"),
    "b-127-p4": dict(src=lambda: films_with("Jim Carrey"), fam="sl"),
    "b-127-p6": dict(src=lambda: subclasses("Q11460", min_sl=15), fam="mix"),
    "b-127-p7": dict(src=dish_of("Q668"), fam="mix"),
    "b-128-p1": dict(src=city_in("Q668", ["Q515", "Q1549591", "Q200250"], 20), fam="mix"),
    "b-128-p2": dict(src=W("?item wdt:P31 wd:Q198 .", 35, "wars"), fam="sl"),
    "b-128-p3": dict(src=lambda: films_with("Samuel L. Jackson"), fam="sl"),
    "b-128-p5": dict(src=W("{ ?item wdt:P176 wd:Q95 } UNION { ?item wdt:P178 wd:Q95 }", 8, "google"), fam="sl"),
    "b-128-p6": dict(src=lambda: occ("Q2252262", 30), fam="sl", people=True),
    "b-129-p1": dict(src=lambda: occ("Q6625963", 70), fam="sl", people=True),
    "b-129-p3": dict(src=W("?item wdt:P50 wd:Q39829 .", 3, "sking"), fam="sl"),
    "b-129-p4": dict(src=cat("Edible fungi", "Poisonous fungi", "Psychoactive fungi", min_sl=3), fam="mix"),
    "b-129-p6": dict(src=lambda: occ("Q12299841", 25), fam="sl", people=True),
    "b-130-p2": dict(src=lambda: subclasses("Q14745", min_sl=10), fam="mix"),
    "b-130-p3": dict(src=city_in("Q145", ["Q515", "Q1549591", "Q3957"], 30), fam="mix"),
    "b-130-p4": dict(src=lambda: films_with("Harrison Ford"), fam="sl"),
    "b-130-p5": dict(src=dish_of("Q38"), fam="mix"),
    "b-130-p6": dict(src=lambda: occ("Q11338576", 30), fam="sl", people=True),
    "b-130-p7": dict(src=cat("Films directed by Woody Allen"), fam="sl"),
}


# Wikidata lists a famous person's every side job: Michael Jackson is a 'composer', George W. Bush a
# 'painter'. Keep only people whose one-line description says they're known for the prompt's thing.
DESC = {
    "b-103-p5": r"invent|engineer", "b-106-p6": r"scien|physic|chemi|biolog|astronom|naturalist|mathemat|geolog|psycholog|botan|zoolog|geneti",
    "b-107-p1": r"jazz", "b-108-p2": r"explor|navigat|mountaineer|adventur|polar|conquistador|travel",
    "b-109-p3": r"mathemat|logician|statistic", "b-112-p2": r"paint|artist|printmaker", "b-113-p5": r"compos",
    "b-116-p2": r"guitar", "b-118-p6": r"poet", "b-118-p7": r"golf", "b-122-p7": r"football|soccer",
    "b-124-p2": r"architect", "b-124-p5": r"basketball", "b-124-p7": r"football|quarterback",
    "b-126-p2": r"singer|vocal|musician|rapper|song", "b-126-p5": r"youtub|internet|vlog|stream|influencer|content creator|gamer|web",
    "b-128-p6": r"rapper|hip.?hop|MC\b", "b-129-p1": r"novel|writer|author", "b-129-p6": r"cricket", "b-130-p6": r"box",
    "b-116-p3": r"video game|Nintendo|Sega|Capcom|Konami|Pok[eé]mon|Mario|Zelda|Sonic|Mortal Kombat|Street Fighter|Tomb Raider|Halo|Final Fantasy|Metal Gear|Resident Evil|Kingdom Hearts|Overwatch|Fortnite|Minecraft|Bandai|Square Enix|Atari|Pac-Man|Donkey Kong|Kirby|Metroid|Crash Bandicoot|Spyro|Grand Theft Auto",
}
for _k, _pat in DESC.items():
    NEW[_k]["src"] = D(NEW[_k]["src"], _pat)
NEW["b-107-p3"]["src"] = Dnot(minus(NEW["b-107-p3"]["src"], PR.P["n-bird"]["src"]), r"bird|\\bowl|passer|swift|swallow|martin|duck|goose|swan|falcon|eagle|hawk|gull|parrot|pigeon|dove")

EXTRA_DROP = {
    "b-103-p1": ["Cisco", "EDGE", "Gateway"],
    "b-113-p5": ["Jean-Jacques Rousseau", "William Herschel"],
    "b-103-p5": ["Margaret Atwood"],
    "b-112-p2": ["Johann Wolfgang von Goethe", "Sarah Bernhardt", "Hermann Hesse", "Günter Grass"],
    "b-126-p5": ["Gordon Ramsay"],
    "b-125-p2": ["Sex doll", "Virtual Boy", "Golf ball", "Tennis ball"],
    "b-124-p1": ["Mac Pro", "Microsoft Surface", "Virtual Boy", "Mac mini", "iPad", "iPad 2", "Heating equipment", "Central heating", "E-book reader", "Clothes iron", "Mechanical fan"],
    "b-108-p4": ["Euphrates", "Tigris", "The Blue Danube", "Ili River", "Ili", "Ob", "Ob River"],
    "b-129-p4": ["Mushroom poisoning", "Edible mushroom"],
    "b-127-p6": ["Medal", "Shield", "Iron Cross", "Tattoo", "Crown", "Button", "Pipe"],
    "b-122-p6": ["Blanket", "Bed sheet", "Pillow", "Towel", "Curtain", "Sleeping bag", "Mattress", "Stole", "Cope", "Thread", "Yarn", "Paper towel", "Mosquito net", "Cotton wool", "Sheet", "Ribbon"],
    "b-130-p2": ["Post box", "Electric chair", "Child safety seat", "Stations of the Cross", "Cash register", "Post office box", "Swing", "Coffin", "Wheelchair", "Altar"],
    "b-118-p3": ["King", "Hero", "Translation", "Student", "Governor"],
    "b-118-p5": ["USB"], "b-127-p3": ["Humor", "Epic poem", "Satire", "Hip hop culture", "Zero", "Rapping"], "b-126-p7": ["Musical play"],
    "b-117-p2": ["Pan"], "b-102-p3": ["Map", "Idea"], "b-126-p1": ["Orc"],
}
for _k, _v in EXTRA_DROP.items():
    NEW[_k]["drop"] = NEW[_k].get("drop", []) + _v
DROP_RE = {
    "b-124-p6": r"\d|Air Force One|Ford Model|Space station|Launch vehicle",
    "b-124-p1": r"iPad|Pocket PC|\bMac\b|heating|\bfan$|Vacuum|phone|Galaxy|Game|\bTV\b|television|digital assistant|PlayStation|Xbox|Nintendo|Watch|computer|laptop|tablet|camera|radio",
    "b-125-p2": r"phone|Galaxy|Game|\bTV\b|PlayStation|Xbox|Nintendo|console|Sex toy|computer",
    "b-123-p3": r"^\d+$|dollar|^Euro$|Bitcoin|\bAge$|currency",
    "b-121-p6": r"Disc\b|DVD",
    "b-103-p1": r"iPhone|Samsung|Lenovo|Philips|^\dG$|compression|Mobile phone|Voice over IP|^Instant messaging|Webcam|Videotelephony|Telephone",
    "b-121-p5": r"Darius|Xerxes|Cambyses|Artaxerxes",
}
for _k, _v in DROP_RE.items():
    NEW[_k]["drop_re"] = _v
for _k in ("b-102-p3", "b-108-p4", "b-126-p1"):
    NEW[_k]["fam"] = "sl"


def authored():
    path = os.path.join(DATA, "bonus_authored.json")
    if not os.path.exists(path):  # first run: keep the hand-made pool as the authored base
        import shutil

        shutil.copy(os.path.join(DATA, "bonus.json"), path)
    return json.load(open(path, encoding="utf-8"))


def spec_for(p):
    pid = p["id"]
    al = {}
    for k, i in p.get("al", {}).items():
        al.setdefault(i, []).append(k)
    old = [(r[0], al.get(i, [])) for i, r in enumerate(p["a"])]
    plank = [r[0] for r in p["a"] if r[1] == "p"]
    gem = {r[0]: (r[3] if len(r) > 3 else "") for r in p["a"] if r[1] == "g"}
    if pid in SAME:
        s = copy.deepcopy({k: v for k, v in PR.P[SAME[pid]].items() if k != "src"})
        s["src"] = PR.P[SAME[pid]]["src"]
    elif pid in NEW:
        s = dict(NEW[pid])
    else:
        return None
    s.update(id=pid, text=p["text"])
    norms = {normalize(lab) for lab, _ in old}  # an authored answer is never dropped by the season prompt's wording
    s["drop"] = [d for d in s.get("drop", []) if normalize(d) not in norms]
    base_src = s["src"]
    rx = s.pop("drop_re", None)
    if rx:  # the encyclopedic sources get the junk filter; the authored answers never do
        _b = base_src
        base_src = lambda: [c for c in _b() if not re.search(rx, c["label"], re.I)]
    info = enrich([lab for lab, _ in old])
    # the authored answers ride along as candidates, with Wikipedia sitelinks where their name is a title
    s["src"] = lambda: base_src() + [{"label": lab, "aliases": a + info.get(lab, {}).get("aliases", [])[:4], "sitelinks": info.get(lab, {}).get("sitelinks")} for lab, a in old]
    s["plankton"] = sorted(set(s.get("plankton", [])) | set(plank))
    if gem:
        s["gem"] = gem
    for k in ("schooler", "rare", "deepcut", "clever"):  # season overrides that may not apply to the bonus wording
        s.pop(k, None) if pid not in SAME else None
    return s


def compile_spec(spec):
    recs, alias_map, final = build_prompt(spec, candidates(spec))
    pos = {i: k for k, i in enumerate(final)}
    answers = []
    for i in final:
        r = recs[i]
        row = [r["label"], TCODE[r["tier"]], max(2, round(1 / max(r["share"], 1e-9)))]
        if r.get("quip"):
            row.append(r["quip"])
        answers.append(row)
    return {"id": spec["id"], "text": spec["text"], "words": False, "a": answers, "al": {n: pos[i] for n, i in sorted(alias_map.items())}}


def main(only):
    base = authored()
    cur_path = os.path.join(DATA, "bonus.json")
    current = {p["id"]: p for d in json.load(open(cur_path, encoding="utf-8")) for p in d["prompts"]} if only else {}
    out, errors, rev = [], [], []
    for d, dv in enumerate(base):
        ps = []
        for p in dv["prompts"]:
            if only and p["id"] not in only:
                ps.append(current.get(p["id"], p))
                continue
            spec = spec_for(p)
            if spec is None:
                ps.append(p)
                continue
            print(f"[{p['id']}]", file=sys.stderr, flush=True)
            try:
                q = compile_spec(spec)
                if len(q["a"]) < len(p["a"]):
                    raise ValueError(f"shrank {len(p['a'])} -> {len(q['a'])}")
                ps.append(q)
                rev.append(review(q))
            except Exception as e:
                errors.append(f"{p['id']}: {type(e).__name__}: {e}")
                traceback.print_exc(limit=2)
                ps.append(p)
        out.append({"prompts": ps, "hist": simulate(ps, seed=500 + d)})
    if only:
        print("\n\n".join(rev))
    else:
        with open(os.path.join(DATA, "bonus_review.txt"), "w", encoding="utf-8") as f:
            f.write("\n\n".join(rev))
    with open(os.path.join(DATA, "bonus.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    n0 = sum(len(p["a"]) for d in base for p in d["prompts"])
    n1 = sum(len(p["a"]) for d in out for p in d["prompts"])
    print(f"bonus: {n0} -> {n1} answers; errors: {len(errors)}")
    print("\n".join(errors))


if __name__ == "__main__":
    main(sys.argv[1:])
