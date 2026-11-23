# Omoggle

Code-gated 1v1 video duels. See [PRD.md](PRD.md) for the full spec.

```bash
npm install && npm start   # http://localhost:3000
npm test                   # end-to-end protocol test
```

## Deploy to Railway
1. Push this repo to GitHub → Railway → New Project → Deploy from repo (Nixpacks auto-detects Node; `railway.json` sets the health check).
2. Pick the region closest to your players (lowest signaling RTT).
3. Optional env vars:
   - `HOST_KEYS` – comma-separated keys required to **create** duels (joining only needs the duel code)
   - `TURN_URLS`, `TURN_USERNAME`, `TURN_CREDENTIAL` – TURN relay for users behind strict NATs
   - `COUNTDOWN_MS`, `DUEL_MS`, `RATING_MS` – phase durations (defaults 3000 / 30000 / 15000)

Rooms live in memory, so run a single instance.
