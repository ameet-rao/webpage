# PRD: Omoggle — Code-Gated 1v1 Video Duels

| | |
|---|---|
| **Status** | v1.0, build-ready |
| **Platform** | Web (desktop + mobile browsers), hosted on Railway |
| **One-liner** | Two people, one code, a live face-to-face video duel. Each rates the other. Higher score mogs. |

---

## 1. Problem & Vision

Omegle-style random video chat is full of strangers, bots and abuse, and the "who looks better" format has no structure. Omoggle makes it **private, intentional and fast**: you can only duel someone you shared a code with, there are exactly two people per room, and the whole loop (join → duel → verdict → rematch) takes under a minute with **no perceptible lag**.

### Goals
1. **Code-gated access.** No code, no entry. No public lobby, no random matching.
2. **Strict 1v1.** A room holds exactly two players. A third join is rejected.
3. **Imperceptible latency.** Video is peer-to-peer (WebRTC); the server only handles tiny signaling/game messages. Target glass-to-glass video latency < 150 ms on typical broadband.
4. **Instant, fair verdict.** Blind simultaneous ratings, revealed together.
5. **Trivial to deploy.** One Node service on Railway, zero database.

### Non-Goals (v1)
- Accounts, profiles, leaderboards, persistence, payments.
- Random matchmaking / public rooms.
- Recording or storing video/audio (never; media is P2P and never touches the server).
- AI face scoring. Verdicts come from the two humans.

---

## 2. Users & Use Cases

| Persona | Need |
|---|---|
| **Host** | Create a duel, share a code with a friend, run it. |
| **Challenger** | Enter a code, get into the duel in seconds. |

Primary flow: Host opens site → (optionally enters host key) → clicks **Create Duel** → gets code like `K7QM2X` → sends it → Challenger enters code → both grant camera → both press **Ready** → duel.

---

## 3. Functional Requirements

### 3.1 Access & Codes
- **FR-1** Duel codes are 6 characters from an unambiguous alphabet (`ABCDEFGHJKLMNPQRSTUVWXYZ23456789`), generated with a CSPRNG (~887M combinations).
- **FR-2** Joining requires a valid, currently-open code. Invalid/expired/full → clear error, no information leakage about which.
- **FR-3** *(Optional gate)* If env var `HOST_KEYS` is set (comma-separated), creating a duel requires one of those keys. Joining only needs the duel code. If unset, anyone can create.
- **FR-4** Brute-force protection: max 8 failed join attempts per IP per minute, then a 60 s lockout.
- **FR-5** Codes die when the room is empty for 2 minutes, or 30 minutes after creation.

### 3.2 Room & Duel State Machine

```
LOBBY ──both ready──▶ COUNTDOWN(3s) ──▶ DUEL(30s) ──▶ RATING(15s) ──▶ RESULT ──rematch──▶ LOBBY
   ▲                                                                       │
   └────────────────────── peer leaves at any phase ◀───────────────────────┘
```

- **FR-6** Exactly 2 seats. Third connection to a full room is refused.
- **FR-7** LOBBY: both see each other's live video; each toggles **Ready**. Both ready → COUNTDOWN.
- **FR-8** DUEL: 30 s of live video with a visible timer. Either player may end early only by leaving.
- **FR-9** RATING: each player secretly rates the *opponent* 1–10. Ratings stay hidden until both submit or 15 s elapse (missing rating = 5).
- **FR-10** RESULT: both scores revealed simultaneously. Higher score on the *opponent's* rating of you wins ("mogs"). Equal = draw. Running W-L-D shown for the session.
- **FR-11** Rematch: either player presses **Rematch**; both return to LOBBY with Ready cleared.
- **FR-12** If the peer disconnects in any phase, the remaining player is told, the round is voided, and the room reopens for a new challenger for 2 minutes.
- **FR-13** Server is authoritative for phase and scoring. Clients cannot skip phases or alter scores.

### 3.3 Video / Audio
- **FR-14** Media is **WebRTC peer-to-peer**. Server never relays or sees media (unless TURN is configured, which relays encrypted packets only).
- **FR-15** Capture target 1280×720 @ 30 fps; encoder `maxBitrate` 2.5 Mbps; `degradationPreference = maintain-framerate` so quality drops before smoothness.
- **FR-16** Echo cancellation + noise suppression on. Local preview is muted and mirrored.
- **FR-17** Optional TURN: env `TURN_URLS`, `TURN_USERNAME`, `TURN_CREDENTIAL` are passed to clients so users behind strict NATs still connect.
- **FR-18** Mute mic / toggle camera buttons.

### 3.4 Signaling
- **FR-19** Single WebSocket per client. JSON messages, ≤ 16 KB. Server relays only `signal` payloads (SDP/ICE) to the other seat.
- **FR-20** "Perfect negotiation" is unnecessary: seat 1 (host) is always the offerer.
- **FR-21** ICE is trickled; no waiting for gathering to complete.

### 3.5 UI
- **FR-22** Landing: code input (auto-uppercase, paste friendly), **Join**, **Create Duel**.
- **FR-23** Duel screen: remote video large, local picture-in-picture, status bar (phase, timer, score), connection badge (**P2P**/**Relay**, RTT ms).
- **FR-24** Mobile-first responsive, dark theme, large tap targets.
- **FR-25** Deep link: `/?code=K7QM2X` pre-fills the code.

---

## 4. Non-Functional Requirements

### 4.1 Performance — "No Visible Lag" (the headline requirement)

| Budget | Target | How |
|---|---|---|
| Video glass-to-glass | **< 150 ms** typical | P2P WebRTC, no server hop, UDP/SRTP |
| Signaling round-trip | < 100 ms (same region) | Raw WebSocket (`ws`), `TCP_NODELAY`, no per-message deflate, no framework middleware |
| Phase sync skew | < 50 ms between players | Server broadcasts phase + remaining ms; clients count down locally from receipt |
| Connect time | < 2 s from both-in to first frame | Trickle ICE, offerer starts negotiation the moment the 2nd player seats |
| Frame rate stability | 30 fps held | `maintain-framerate`, bitrate cap, no client-side canvas processing |
| Page weight | < 40 KB total | Vanilla JS/CSS, no framework, no build step |

- Deploy the Railway service in the region closest to the majority of users.
- Live RTT and connection type are displayed so lag is observable, not guessed.

### 4.2 Security & Abuse
- All traffic over HTTPS/WSS (Railway terminates TLS). WebRTC media is DTLS-SRTP encrypted.
- Input validation on every WS message; unknown types dropped; per-connection rate limit (60 msgs/s burst).
- Strict headers: CSP, `X-Content-Type-Options`, `Referrer-Policy`, and `Permissions-Policy: camera=(self), microphone=(self)`.
- No logging of codes, IPs beyond rate limiting in memory, or any media.
- Rooms are in-memory only; restart clears everything (acceptable for v1).
- 18+ notice on landing; no media is recorded; users can leave instantly.

### 4.3 Reliability
- `GET /health` for Railway health checks.
- WS heartbeat every 20 s; dead sockets reaped in ≤ 45 s.
- Graceful `SIGTERM` handling for Railway deploys.
- Single instance in v1 (rooms are in memory). Horizontal scaling (Redis pub/sub) is a v2 item.

### 4.4 Compatibility
Latest Chrome, Safari 16+, Firefox, Edge; iOS Safari and Android Chrome. Requires camera permission and a secure context (HTTPS or localhost).

---

## 5. Technical Design

```
Browser A ◀──── WebRTC (SRTP/UDP, P2P) ────▶ Browser B
    │ WSS (signaling + game events, tiny)        │ WSS
    └──────────────▶ Node server (Railway) ◀─────┘
                     • static files  • rooms Map  • state machine
```

- **Runtime:** Node 20+; single dependency `ws`.
- **Server:** `http` for static files + `/health` + `/config` (ICE servers); `ws` WebSocketServer on same port.
- **Client:** vanilla ES modules-free JS; one HTML, one CSS, one JS file.
- **State:** `Map<code, Room>`; Room = `{ seats:[ws|null, ws|null], phase, ready[2], ratings[2], score[2], timers }`.
- **ICE:** public STUN (`stun:stun.l.google.com:19302`, `stun:stun.cloudflare.com:3478`) plus optional TURN from env.

### WebSocket protocol

Client → Server

| type | fields | notes |
|---|---|---|
| `create` | `hostKey?` | returns `created` |
| `join` | `code` | returns `joined` or `error` |
| `signal` | `data` | SDP/ICE, relayed to peer |
| `ready` | `value: bool` | LOBBY only |
| `rate` | `score: 1..10` | RATING only |
| `rematch` | — | RESULT only |
| `ping` | `t` | RTT measurement |

Server → Client

| type | fields |
|---|---|
| `created` / `joined` | `code`, `seat` (0 or 1), `peerPresent` |
| `peer` | `present: bool` (join/leave) |
| `phase` | `name`, `ms` (duration), `ready:[b,b]` |
| `result` | `you`, `them` (scores received), `outcome` (`win`/`lose`/`draw`), `record` |
| `signal` | `data` |
| `pong` | `t` |
| `error` | `code`, `message` |

### Railway deployment
- `package.json` `start` script → Nixpacks auto-detects Node. Server binds `process.env.PORT` on `0.0.0.0`.
- `railway.json` sets health check path `/health` and restart policy.
- Env vars: `HOST_KEYS` (optional), `TURN_URLS`, `TURN_USERNAME`, `TURN_CREDENTIAL` (optional).

---

## 6. Success Metrics
- Median time from code entry to first remote frame < 2 s.
- ≥ 90% of sessions reach P2P (not relayed).
- ≥ 70% of completed duels trigger a rematch.
- Reported RTT p95 < 120 ms.

## 7. Risks & Mitigations
| Risk | Mitigation |
|---|---|
| Symmetric NAT blocks P2P | Optional TURN; badge shows Relay |
| Inappropriate content | Code-gated private rooms, instant leave, 18+ notice, no recording; report/block is a v2 item |
| Rating bias (everyone scores self-friendly) | Players rate the *opponent* only, blind and simultaneous |
| Single-instance memory state | Acceptable v1; Redis in v2 |
| Code guessing | CSPRNG codes, 887M space, IP lockout |

## 8. Roadmap
- **v1 (this PRD):** everything above.
- **v2:** TURN bundled, report/block, best-of-3, spectators with code, Redis for multi-instance.
- **v3:** accounts, Elo ladder, tournaments.

## 9. Acceptance Criteria
1. Without a valid code, a user cannot enter a duel.
2. A third client joining a full room is rejected.
3. Two browsers complete: create → join → ready → countdown → duel → rate → result → rematch.
4. Closing one tab notifies the other and frees the seat.
5. `GET /health` returns 200; app boots with only `PORT` set.
6. Ratings are never visible to the opponent before both are locked in.
