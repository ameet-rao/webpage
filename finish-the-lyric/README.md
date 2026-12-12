# Finish the Lyric (MVP)

A song plays, the music cuts after "…I just can't deny", and you sing the next lines. You're scored on lyrics, pitch (only the ups and downs) and timing. See [PRD.md](PRD.md).

**Play:** https://ameet-rao.github.io/webpage/finish-the-lyric/ in Chrome, with headphones.

The page loads `audio/we-found-love.mp3` (and the optional `we-found-love.bed.mp3` instrumental) automatically when they're there. They aren't committed yet, because the repo is public. Until they are, the page asks for the MP3 once and remembers it in the browser.

## Run it locally (the mic needs localhost or HTTPS)

```bash
cd finish-the-lyric && python3 -m http.server 8000
```
