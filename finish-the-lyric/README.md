# Finish the Lyric (MVP)

A song plays, the music cuts after "…I just can't deny", and you sing the next lines. You're scored on lyrics, pitch and timing. See [PRD.md](PRD.md).

## Run it locally (the mic needs localhost or HTTPS)

```bash
cd finish-the-lyric && python3 -m http.server 8000
```

Open http://localhost:8000 in Chrome and put on headphones.

## Audio

The MP3s are **git-ignored on purpose**, because this repo is public. Put them here:

```
audio/we-found-love.mp3       ← your 20–45 s clip (required)
audio/we-found-love.bed.mp3   ← instrumental from Demucs (optional)
```

If they're missing (for example on GitHub Pages), the page asks you to pick the file. It stays in that browser and is never uploaded.
