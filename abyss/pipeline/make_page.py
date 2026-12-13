"""Assemble the playable page: abyss/index.html = src/game.html + data/dives.json + data/bonus.json + font.

    python make_page.py
"""
import base64
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
LATIN = "U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD"
LATIN_EXT = "U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C0, U+2113, U+2C60-2C7F, U+A720-A7FF"


def font_css():
    out = ["/* VT323 by Peter Hull, SIL Open Font License 1.1 */"]
    for name, rng in (("vt323-latinext.woff2", LATIN_EXT), ("vt323-latin.woff2", LATIN)):
        with open(os.path.join(ROOT, "assets", name), "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
        out.append(f'@font-face{{font-family:"VT323";font-style:normal;font-weight:400;font-display:block;src:url(data:font/woff2;base64,{b64}) format("woff2");unicode-range:{rng}}}')
    return "\n".join(out)


def main():
    with open(os.path.join(ROOT, "src", "game.html"), encoding="utf-8") as f:
        page = f.read()
    with open(os.path.join(ROOT, "data", "dives.json"), encoding="utf-8") as f:
        data = json.load(f)
    with open(os.path.join(ROOT, "data", "bonus.json"), encoding="utf-8") as f:
        data["bonus"] = json.load(f)
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    assert page.count("/*__DATA__*/null") == 1 and page.count("/*__FONT__*/") == 1
    page = page.replace("/*__FONT__*/", font_css()).replace("/*__DATA__*/null", blob)
    out = os.path.join(ROOT, "index.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(page)
    print(f"wrote {out} ({os.path.getsize(out) / 1024:.0f} KB): {len(data['dives'])} season dives, {len(data['bonus'])} bonus dives")


if __name__ == "__main__":
    main()
