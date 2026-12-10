# MiniMLB PRD (baseball)

Dec 10, 2026 · @AR

Working title: **MiniMLB**. The baseball sibling of Mini2K, MiniSoccer and the other Mini games.

---

## 1. Overview

MiniMLB is a browser baseball game built on Major League Baseball: all 30 clubs, real 2027 rosters (26-man active roster plus the injured list), and player ratings calculated from real 2026 stats (Baseball-Reference, FanGraphs and Baseball Savant / Statcast). It copies everything that makes Mini2K work: one HTML file you double-click to play, a pure seeded engine that makes every game reproducible, a pixel-art broadcast view, timed meters that reward skill, difficulty levels, game-length options, vs-CPU play, CPU vs CPU, a coach/pause menu with subs, and online play through the same Mini2K relay server.

The controls follow the layout that console baseball games made standard: pick a pitch, aim it, time a meter; on offense, aim a contact cursor and time the swing (contact, normal or power); in the field, the game moves the fielder and you pick the base to throw to and time the throw meter. Anyone who has played a modern baseball game should be able to pick it up in one inning, on keyboard, gamepad or a phone.

### Product pillars

1. **Feels like real baseball.** Every pitch matters: counts, pitch mix, sequencing, location, the pitch clock, platoon splits, fatigue, defensive positioning, stolen bases, double plays, the bullpen. Results come from ratings, the physics of the batted ball and your timing, not dice alone.
2. **Skill on the keys.** Pitch meter with a green window (like Mini2K's shot meter), a hitting cursor plus timing window, a throw meter, manual or assisted baserunning.
3. **Real MLB data.** 30 clubs, about 900 players, ratings built from public stats through the same pipeline as Mini2K (`raw_data.py` → `build_ratings.py` → `data/*.json`, overrides labeled).
4. **Quick.** A full 9 inning game in about 30 to 40 minutes with "Quick Pitch" on, and 3 inning (default) or 1 inning games for a fast session.
5. **Broadcast feel.** Center-field camera, score bug with count and bases, strike-zone box, pitch speed readout, replays of home runs and big plays, text commentary, crowd that reacts.
6. **Play with friends.** Online 1v1 and co-op on the Mini2K relay server (later milestone), and a phone build with touch controls like Mini2K Mobile.

### What carries over from Mini2K

| Mini2K element | MiniMLB equivalent |
| --- | --- |
| Vanilla JS modules, Canvas 2D, no build step, no new dependencies | Same |
| `src/engine/` pure and headless; `MODEL`, `TUNE`, `DIFFICULTY`; real-time `live.js` calls engine primitives | Same split: engine resolves pitches, contact and plays; live layer animates and handles timing |
| Seeded RNG (`mulberry32`), fixed 60 Hz steps, box score derived from the event log | Same, plus pitch log, spray chart, line score |
| Quarter length options (2/5/6/8/12 min) | Innings options (1/2/3/5/7/9) |
| Difficulty: Super Easy, Rookie, Pro, All-Star | Super Easy, Rookie, Pro, All-Star, Hall of Fame |
| Shot meter with location-based green window, contest tiers | Pitch meter with green window; hitting timing window; throw meter |
| Pump fake, dribble moves, pick and roll | Pitch sequencing, pickoffs, step-off, steals, hit and run, bunts |
| 30 NBA teams from basketball-reference | 30 MLB clubs from Baseball-Reference / FanGraphs / Savant |
| Data pipeline (`raw_data.py`, `data/sources`, `overrides.json`, `build_ratings.py`) | Same pipeline, baseball attributes |
| Procedural pixel rig, per-player animation packages, heights to scale, skin tones in `appearance.json` | Same rig, baseball animation set (about 210 animations), batting stance and windup packages |
| Coach menu (P), controls panel (H), fullscreen (M), timeouts | Same keys; mound visits and pitching changes instead of timeouts |
| Late-game fouling | Late-game strategy: intentional walk, pinch hitter/runner, closer, infield in, no-doubles defense |
| StreetBall 3on3 (its own mode, other modes untouched) | Home Run Derby (its own mode, other modes untouched) |
| Online: host authority, input frames, snapshots, fingerprints, relay `HubLink` rooms | Same netcode and server |
| Mini2K Mobile touch pad (`src/ui/touch.js`) | Same pattern, baseball buttons |
| `golden.mjs`, `sim_check.mjs`, `test_rules.mjs`, `live_check.mjs`, `net_check.mjs` | Same checks, baseball targets |
| Pixel menus and fonts (`pixelfont.js`) | Reused |

---

## 2. Scope, non-goals and originality rules

### In scope (v1)

- **Quick Game:** user vs CPU, any two of the 30 clubs, all settings (innings, difficulty, ballpark, time of day, weather, DH, rules toggles).
- **Watch CPU vs CPU:** spectate any game, speed control (1x, 2x, 4x, instant result).
- **Local two-player:** two humans on one computer (keyboard + gamepad, or two gamepads), head to head.
- **Home Run Derby:** its own mode. 1 to 8 hitters, bracket, timed rounds, bonus time for 440+ ft. Its own look (night, fireworks), its own rules; every other mode is bit-for-bit unchanged.
- **Practice:** batting practice (pick a pitcher and pitch types), pitching practice (bullpen with catcher target), fielding drills (grounders, fly balls, double plays), baserunning drill.
- **Full MLB 2026 rules:** pitch clock, pickoff/disengagement limit, universal DH, three-batter minimum, extra-inning runner on second, shift limits, larger bases, ABS challenge system (setting, on by default), infield fly, balks, interference/obstruction basics, ground-rule doubles, fan-free walk-off rules.
- **Coach menu:** lineup card, batting order, defensive alignment, pitching changes with bullpen warm-up, pinch hitters and runners, defensive subs, double switch (no-DH games), mound visits, intentional walk.
- **Fatigue and pitch counts, bullpen usage, platoon splits, hot/cold zones.**
- **Broadcast presentation, replays, text commentary, crowd audio (WebAudio synth).**
- **Full stats:** box score, line score, pitch log, spray chart, pitcher pitch mix, win probability graph, player of the game, all derived from the event log.
- **Single-file build** (`dist/minimlb.html`) and a phone build (touch controls).

### Later (separate PRDs or later milestones)

- Online 1v1 and co-op (M9, needs AR's OK to push to the relay).
- Franchise / season mode (can reuse much of `src/franchise/` from Mini2K; own PRD).
- Road to the Show-style single-player career, create-a-player.
- Postseason bracket mode.

### Out of scope (v1)

- 3D rendering. MiniMLB is 2D pixel art from broadcast cameras, like Mini2K.
- Voice commentary audio.
- Minor leagues, college, international teams, women's leagues.
- Card collecting, microtransactions, anything paid.

### Originality rules

- Real club cities/names and real player names and numbers are used (as in Mini2K). **No MLB, club or stadium logos, wordmarks or trademarked fonts.** Clubs are shown with a three-letter code and our own pixel badge built from the club colors.
- Uniforms are our own pixel kits in club colors (home whites, road greys, colored alternates), not copies of official jerseys.
- Ballparks are original pixel parks. Each club's park has the real **outfield dimensions** (public facts: distances and wall heights at the foul poles, alleys and center) so a home run in a small park plays small, but the look is our own.
- Controls, meters, menus and presentation are our own designs that follow general genre conventions; nothing copies another game's screens, art, audio or names.

---

## 3. Technical approach and architecture

Same stack and rules as Mini2K (see its `CLAUDE.md`).

- Browser, **vanilla JS ES modules + Canvas 2D**, no build step. Serve with `python3 -m http.server 8000`, open `http://localhost:8000/src/index.html`.
- Engine is **pure and headless**: no DOM or canvas inside `src/engine/`, so it can be simulated 1,000 times from Node.
- Fixed timestep (60 Hz update), render decoupled. Seeded RNG (`mulberry32`): same seed + same inputs = same game.
- Never hard-code ratings. Everything reads `data/players.json`, `data/teams.json`, `data/parks.json`.
- Do not edit `data/*.json` by hand: edit `tools/raw_data.py` / `data/overrides.json` and run `python3 tools/build_ratings.py`.
- Every event goes to the play-by-play log; the box score, line score and every stat are derived from that log, never tracked separately.

### Layers

| Layer | Folder | Job |
| --- | --- | --- |
| Data | `data/` | players, teams, parks, appearance, sources |
| Engine (pure) | `src/engine/` | `rules.js` (count, outs, bases, innings, pitch clock, rule toggles), `game.js` (state machine, event log), `model.js` (`MODEL`: pitch, swing, contact, batted-ball distributions), `physics.js` (ball flight, bounce, wall, drag, wind), `fielding.js` (reach time, catch probability, throw time/error), `running.js` (runner speed, advance decisions), `ai.js` (`TUNE`, `DIFFICULTY`, CPU pitching, hitting, fielding, managing), `subs.js` (bullpen, fatigue, pinch moves), `boxscore.js`, `pbp.js` |
| Live layer | `src/engine/live.js` | real-time positions and timing at 60 Hz, user input, meters; calls engine primitives for outcomes and logs events |
| Render | `src/render/` | broadcast cameras, ballpark art, rig + animations (`actors.js`, `anims.js`), HUD, score bug, replays, audio |
| UI | `src/ui/` | menus, pause/coach menu, lineup card, box score, keyboard (`input.js`), gamepad, touch (`touch.js`), pixel fonts |
| Tools | `tools/` | data build, sim/golden/rules/live checks, standalone build, sprite viewer |

### Core rules of the codebase

- The live layer decides **where and when** (pitch location the user aimed, swing timing, fielder route, which base a throw goes to). The engine decides **what happens** (make/miss of contact, exit velocity, launch angle, catch or drop, safe or out on a close play via timing math) and logs it. This is the Mini2K split that keeps golden tests stable.
- Outcomes that depend on the user's timing take the timing as a number (e.g. `resolveSwing({timingErr, cursorErr, swingType})`), so headless tests can pass the same numbers.
- Render-only changes must keep `node tools/golden.mjs` PASS.

### Game state machine

`pregame → lineups → (top/bottom half-inning: pitch loop) → between innings → ... → final`

Inside a half-inning the pitch loop is:

`pitch_setup (pitch clock running) → pitch_select → windup → release → flight → (take | swing) → (ball in play → play_live → play_dead) | (count update) → next pitch`

Dead-ball states: `timeout`, `mound_visit`, `pitching_change` (bullpen walk-in), `review` (ABS challenge), `injury` (setting).

### Units

Feet, seconds, mph for display, ft/s internally. The field origin is home plate; +y toward center field; +x toward first base side (right field). Heights in inches from `height_in` as in Mini2K.

---

## 4. Game modes and menus

### Main menu

- **Quick Game** (vs CPU)
- **Watch CPU vs CPU**
- **Two Players (this computer)**
- **Home Run Derby**
- **Practice**
- **Rosters** (view all 30 clubs, ratings, injured list)
- **Settings** (controls, camera, audio, gameplay sliders, accessibility)
- Later: **Online**, **Franchise**

Pixel menus with "Mini2K Pixel" / "Mini2K Tiny" fonts, stepped borders, font sizes in multiples of 10 px.

### Quick Game flow

1. **Pick clubs:** home and away, side by side, club OVR, hitting / pitching / defense bars, today's starting pitcher (rotation slot rolls forward each game; user can change it).
2. **Settings card:**
   - Innings: 1, 2, 3 (default), 5, 7, 9.
   - Difficulty: Super Easy, Rookie, Pro (default), All-Star, Hall of Fame. Separate hitting and pitching difficulty (advanced).
   - Hitting style: Zone (cursor, default) / Directional (no cursor, stick picks pull/oppo/up/down) / Timing only.
   - Pitching style: Meter (3 click, default) / Classic (aim and release, no meter) / Pinpoint-lite (gesture, later).
   - Fielding: Auto fielding + manual throws (default) / Manual everything / Full auto.
   - Baserunning: Auto (default) / Manual.
   - Ballpark: home club's park (default) or any park.
   - Time: day / night / twilight. Weather: clear, overcast, wind out/in/cross (affects carry), light rain (cosmetic).
   - Rules: DH on (default), pitch clock on, ABS challenges on, extra-inning runner on, mercy rule (10 runs after 5, setting, off), three-batter minimum on, shift limits on.
   - Quick Pitch: on (skip walk-up, short between-pitch beats) / off (full presentation).
   - Camera: Broadcast (default) / Catcher / Pitcher-cam for batting (setting).
3. **Lineup card:** auto lineup (vs RHP / vs LHP versions), drag to reorder, swap position players, view bench and bullpen; "Use CPU lineup" button.
4. **Pregame:** park fly-over (one pixel pan), lineups card, first pitch.

### Other screens

- **Pause / coach menu (P):** resume, lineup card, pitching change, pinch hit/run, defensive sub, double switch, mound visit, intentional walk, defensive alignment (normal, infield in, corners in, no doubles, shift-lite within the rules), box score, play-by-play, settings, quit.
- **Between innings:** short line score card; on Quick Pitch it lasts 2 s.
- **Final:** line score, box score, player of the game, pitch log, spray chart, win probability graph, "Play again / Swap sides / Menu".

---

## 5. Rules and game structure (MLB 2026)

All rule numbers below are the real MLB rules as of the 2026 season; toggles are noted.

### Innings and winning

- 9 innings (menu: 1/2/3/5/7/9). Home team doesn't bat in the bottom of the last inning if ahead. Walk-off ends the game at once (on a walk-off home run all runners score; otherwise the winning run scoring ends it).
- Tied after regulation: extra innings, each half-inning starts with the last out of the previous inning (the player in the batting order before the leadoff hitter) placed on **second base**. That runner's run is unearned for the pitcher. Toggle: off = classic extras.
- No ties. Mercy rule (setting): 10+ run lead after 5 innings (or after half the chosen innings) ends it.

### Count and outs

- Balls and strikes, 4 balls = walk, 3 strikes = strikeout, foul = strike unless 2 strikes (foul bunt with 2 strikes = strikeout), foul tip caught = strike (strikeout on 2 strikes).
- Uncaught third strike: batter may run to first if first is open or there are 2 outs.
- Hit by pitch = first base. Catcher interference = first base (rare, AI only).
- Infield fly rule: fewer than 2 outs, runners on 1st and 2nd (or loaded), fair fly catchable by an infielder with ordinary effort → batter out, runners may advance at risk. Called by the umpire graphic "INFIELD FLY".
- Tag-ups on caught flies, force plays, appeal on leaving early (auto-appeal by CPU fielders; user presses the base button to appeal).

### Pitch clock (2024+ rules, kept in 2026)

- 30 s between batters. **15 s** with bases empty, **18 s** with a runner on, from the moment the pitcher has the ball back.
- Batter must be in the box and alert by 8 s left, else automatic strike. Pitcher must start the delivery before 0, else automatic ball.
- Batter gets **one timeout per plate appearance**.
- Pitcher gets **2 disengagements** (pickoff attempt or step-off) per plate appearance; a third unsuccessful pickoff is a balk (runners advance). Resets if a runner advances.
- Clock shown on the HUD as a small digital readout next to the count. On Super Easy and Rookie the user never gets a clock violation (setting "Pitch clock: CPU only").

### Designated hitter, substitutions and pitchers

- Universal DH on by default. Off = pitcher bats, double switches available.
- Two-way player rule: a starting pitcher who is also listed as DH may stay as DH after leaving the mound (only applies to players with the `two_way` trait).
- A replaced player cannot re-enter. 26-man active roster per club, max 13 pitchers.
- **Three-batter minimum:** a reliever must face 3 batters or finish the half-inning (injury exception).
- Mound visits: 5 per 9 innings (one more per extra inning); the 2nd visit to the same pitcher in an inning forces a pitching change.
- Bullpen warm-up: a reliever must be warming to come in "hot". Cold entry gives a fatigue/control penalty for the first batter (see 15).

### Defensive positioning

- Shift limits: at least 2 infielders on each side of second base and all 4 infielders with both feet on the infield dirt when the pitch is thrown. Outfielders can be placed anywhere. The positioning menu only offers legal alignments; CPU uses spray tendencies within those limits.

### Bases and running

- Larger bases (18 in square), so steals are a bit easier, as in MLB since 2023 (in the model).
- Runner out if hit by a batted ball before it passes an infielder, out of the baseline to avoid a tag (> 3 ft), passing a preceding runner, or (2026 rule) initiating contact to draw obstruction (CPU never does; user can't).
- Obstruction and interference: basic versions, mostly on rundowns.
- Ground-rule double: fair ball bounces over the wall. Fan interference: not modeled.
- Balk (setting "Balks: on", CPU pitchers only balk when the 3rd disengagement fails): all runners advance one base.

### ABS challenge system (2026, setting on by default)

- Umpire calls every pitch (the umpire has a small, rating-free random error band around the true zone, about 6% of borderline calls missed, like real umpires).
- Each team starts with **2 challenges**; a successful challenge is kept, a failed one is lost. A team out of challenges gets one for each extra inning.
- Only the **batter, pitcher or catcher** can challenge, **immediately** after the call (user has 2 s; press the challenge key). CPU challenges by a rule: confidence the call is wrong > a threshold that rises as challenges run out and depends on leverage.
- The review shows a pixel zone graphic with the ball dot and the batter-specific zone (zone top/bottom from the batter's height, as ABS uses). Takes about 3 s, then the call stands or is overturned.
- No challenges when a position player is pitching.

### Scoring rules

- Official scoring rules for hits vs errors (simplified rule set: a ball an average fielder catches with ordinary effort and misplays = error; a throw that pulls a fielder off the bag or skips past = throwing error), earned vs unearned runs (reconstruct the inning without errors, as the real rule does, done in `boxscore.js` from the log), RBIs (none on a GIDP or on errors with < 2 outs that should have ended the inning), saves, holds, blown saves, wins/losses (starter needs 5 IP in a 9-inning game; scaled to `ceil(5/9 × innings)` for short games), quality starts, LOB, sac flies, sac bunts.

---

## 6. Field, camera and rendering

### The view

- Internal scene 640×360 like Mini2K, drawn zoomed (`settings.gameZoom`) with the HUD unzoomed (`Broadcast.present()` reused).
- Two main cameras:
  1. **Pitch cam (center field, default):** high, slightly offset over the pitcher's shoulder looking at home, the classic baseball broadcast angle. Batter, catcher and umpire big in the frame; pitcher's back in the foreground; strike zone box optional overlay.
  2. **Field cam:** on contact, cut (or quick 0.25 s swoop on Quick Pitch off) to a high 3/4 view from behind home plate that frames the ball and the fielders. Follows the ball with a lead, zooms out for deep flies, zooms in for infield plays. Throws are followed, then it settles on the base where the play is.
- Optional cameras: **Catcher cam** (behind the plate, for pitching), **Batter cam** (low, behind the batter, for hitting), **Classic top-down** (whole field, like the original Mini2K M3 view, good for learning baserunning).
- Pick-off and steal cams: a side view of first or second base when the pitcher throws over or the runner goes.

### Ballparks

- 30 original pixel parks built from `data/parks.json`: wall distances (LF line, LF alley, CF, RF alley, RF line), wall heights per segment (e.g. a tall LF wall in Boston's park, a short porch in right in New York (AL)), foul territory size (small/medium/large), roof (open/closed/retractable, closed = no wind), altitude (Denver: +~5% carry), typical wind.
- Art pieces per park: grass stripe pattern, dirt color, wall color, a skyline or hills backdrop, bleacher and seat colors in club colors, a scoreboard with our own pixel numbers, foul poles, bullpens (visible relievers warming), dugouts with players on the rail.
- Night games: light towers, light glow, darker sky; day games: shadows that move from the grandstand.

### Overlays during play

- Strike zone box (setting: off / on for pitching / on always). Batter's zone scales with height.
- Pitch speed and type after each pitch ("97 FF", "86 SL").
- After a ball in play: exit velocity, launch angle, distance for fly balls (setting).
- Pitch trail for the last pitch (setting), pitch location dots for the at-bat (small panel, setting).
- Base runner arrows when a runner is going (manual running only).

---

## 7. Controls

Design rules: every action a genre player expects is on a key; hold = power/charge; one meter style used everywhere (Mini2K green window idea); the keys do the same thing on offense and defense where possible.

### 7.1 Keyboard (default)

**Batting**

| Key | Action |
| --- | --- |
| Arrows / WASD | Move the contact cursor (Zone style) or pick direction (Directional) |
| Space | Normal swing (press at the right time) |
| J | Contact swing (bigger cursor, bigger timing window, less power) |
| K | Power swing (smaller cursor, smaller window, more exit velocity) |
| Hold Space/J/K and release early | Check swing (release before the swing commit point, about 0.12 s into the swing) |
| B | Bunt stance (press again = square early; then Space to bunt, cursor up/down = height, left/right = direction) |
| B + hold Shift | Drag bunt / push bunt |
| G | Guess pitch: pick a pitch type and a zone half before the pitch (both right = bigger PCI and timing window; wrong = smaller) |
| C | ABS challenge (batter, right after the call) |
| T | Batter timeout (one per plate appearance) |

**Baserunning (offense)**

| Key | Action |
| --- | --- |
| 1 / 2 / 3 / 4 (or I J K L as diamond: I = 2nd, J = 3rd, L = 1st, K = home) | Select a runner by base (the runner who is ON that base) |
| E (+ base key, or alone = all) | Advance: runner(s) go to the next base |
| Q (+ base key, or alone = all) | Retreat: runner(s) go back |
| Shift + base key before the pitch | Steal with that runner (or all with Shift + E). Tap again for a delayed steal |
| Hold E before the pitch | Bigger lead (risk of pickoff) |
| R | Call a hit and run (runner on 1st goes, batter must swing, cursor auto-centers a bit) |
| F | Tag-up: hold runners on a fly; they leave on the catch automatically |

**Pitching**

| Key | Action |
| --- | --- |
| 1-5 (or face buttons) | Pick a pitch from the pitcher's arsenal (up to 5 shown on the HUD with type, velo, grade) |
| Arrows / WASD | Aim the target in and around the zone |
| Space (1st press) | Start the meter |
| Space (2nd press) | Set power/effort (higher = more velo, more break, smaller green window) |
| Space (3rd press) | Release: accuracy, the green window near the release line |
| Shift (hold while pitching with runners on) | Slide step (quicker to the plate, a bit less velo and control) |
| E then base key | Pickoff throw to that base (counts as a disengagement) |
| Q | Step off (counts as a disengagement) |
| X | Pitchout (with runners on) |
| V | Intentional walk (automatic, no pitches, as in MLB) |
| C | ABS challenge (pitcher/catcher) |
| P | Coach menu (pitching change, mound visit, positioning) |

**Fielding**

| Key | Action |
| --- | --- |
| Arrows / WASD | Move the fielder (manual fielding) or nudge the auto route |
| Base keys 1/2/3/4 (or I J K L diamond) | Throw to that base; hold = harder throw, the throw meter appears |
| Shift + base key | Fake throw / bounce throw (keeps a runner honest; bounce = safer, slower) |
| Space | Dive (infielders) / jump at the wall (outfielders); on a throw, cut-off man |
| E | Throw to the cut-off man |
| Q | Switch to the fielder nearest the ball |
| F | Tag the runner (when holding the ball near a runner) or step on the base |
| A | Appeal play (runner left early on a tag-up) |

**Always**

| Key | Action |
| --- | --- |
| P / Esc | Pause and coach menu |
| H | Controls panel |
| M | Fullscreen |
| Z | Replay the last play (at a dead ball) |
| N | Toggle strike zone overlay |

### 7.2 Mini2K-style preset

For Mini2K muscle memory: WASD aim, **Space = swing / pitch meter / throw to the base the stick points at**, E = pass → "throw to the cut-off", Q = switch fielder, Shift = sprint (runners and fielders), R = hit and run / pitchout, F = steal (on offense) / pickoff (on defense) toward the base the stick points at.

### 7.3 Gamepad (standard mapping)

- Batting: left stick cursor, A normal, X contact, Y power, B bunt, LB guess pitch, RB challenge.
- Pitching: face buttons + bumpers pick pitches, left stick aim, A meter, LT + face button = pickoff, RT slide step.
- Fielding: face buttons are the bases in the shape of the diamond on the pad: **B = 1st, Y = 2nd, X = 3rd, A = home**; hold for a harder throw; RB = cut-off man, LT = dive/jump, RT = switch fielder.
- Running: LB + base button = advance that runner, RB + base button = retreat, LT + base button before the pitch = steal.

### 7.4 Touch (phone build, like Mini2K Mobile)

- Batting: drag anywhere on the left half to move the cursor (or it stays centered on "Timing only"); three buttons on the right: CONTACT, SWING, POWER; BUNT small button; GUESS on the top bar.
- Pitching: pitch buttons along the bottom (1 to 5), drag on the zone to aim, one big PITCH button for the 3-press meter.
- Fielding: a diamond of four base buttons on the right (1B, 2B, 3B, HOME) plus CUT; hold = harder throw; DIVE/JUMP button; auto fielder movement.
- Running: tap a runner's base marker on the mini-diamond (top right) then ADVANCE / BACK; STEAL button before the pitch.
- Top: II pause, coach.

### 7.5 How inputs are read

- Inputs sampled each 60 Hz step and stored as input frames (same bit layout idea as Mini2K: `bits`, `hold`, cursor x/y as 8-bit numbers) so online and replays can replay them exactly.
- Swing timing is measured in steps from the ball's arrival at the front of the plate ("contact point") with a sub-step correction from the release time, so timing doesn't depend on frame rate.
- `lag` compensation for online like Mini2K (`perceived()`), kept within 0.12 s.

### 7.6 Assist settings (per human)

- Hitting: cursor size bonus, timing window bonus, "show pitch location before release" (Super Easy only), auto-take on obvious balls.
- Pitching: meter speed, green window size, target ring shows the pitcher's real control spread.
- Fielding: auto fielding on/off, throw meter on/off (off = every throw is rating-based), "auto best base" assist (game suggests the base with an arrow).
- Running: auto advance on/off, auto tag-up on/off.

---

## 8. Pitching

### 8.1 Pitch types

The pitcher's arsenal comes from Statcast pitch-mix data (Savant): up to 5 pitches per pitcher (the 5 most used; the 6th+ dropped). Types:

| Code | Pitch | Notes |
| --- | --- | --- |
| FF | Four-seam fastball | ride/"rise" from spin; velo matters most |
| SI | Sinker | arm-side run and sink, ground balls |
| FC | Cutter | small glove-side break, late |
| SL | Slider | glove-side sweep and drop |
| ST | Sweeper | big horizontal break, little drop |
| CU / KC | Curveball / knuckle curve | big 12-6 drop, slow |
| SV | Slurve | between SL and CU |
| CH | Changeup | arm-side fade, 8-10 mph slower than FF |
| FS | Splitter | sharp drop late |
| KN | Knuckleball | random flutter, rare |
| EP | Eephus | position-player pitching only (blowouts) |

Per pitch in `players.json`: `type, velo (mph avg), max_velo, h_break (in), v_break (in, induced vertical), spin, usage (%), whiff (0-1), stuff (25-99), control (25-99)`. `stuff` is built from the pitch's run value / whiff rate / velo & movement percentiles; `control` from zone% and walk rate.

### 8.2 The pitch meter (default "Meter" style)

A vertical bar next to the pitcher (pixel, same look as the Mini2K shot meter):

1. **Start:** press Space; a marker rises.
2. **Effort:** press again; height = effort 0-100%. Above 85% is the red "max effort" zone: +1 to +2 mph and more break, but a smaller green window and more fatigue.
3. **Release:** the marker falls back toward the release line; press when it is in the **green window**. Grades: **Perfect** (green center), **Good** (green), **Okay** (yellow), **Poor** (orange), **Miss** (red: hanging pitch or wild pitch risk).

Green window size (in seconds of marker travel), Mini2K-like:

- Base from the pitch's `control` (and the pitcher's overall control) and difficulty `greenScale`.
- Shrinks with: fatigue, high effort, pitching from the stretch, high leverage (small, setting "pressure" on), pitch thrown just after a pitchout, cold reliever.
- Grows with: Super Easy/Rookie assists, an ahead count (0-2) not at all (we keep it neutral).

Result → location error: the aimed target plus a 2-D gaussian miss whose spread (in inches) comes from the grade: Perfect 1.0, Good 2.5, Okay 4.5, Poor 7.5, Miss 12 (and break may "hang": half the break, middle-up). Multiplied by `(1.3 - control/100)`.

### 8.3 Classic style

No meter: aim and press. The game uses the pitcher's ratings and fatigue for the miss (as if every pitch were graded by a CPU roll of his `control`). For players who want strategy, not timing.

### 8.4 Pitch flight model

- Release point from the pitcher's arm slot (`arm_slot` overhand/3-4/sidearm/submarine, from Savant release data) and extension.
- Flight time from velo (≈ 0.40 s for 97 mph, 0.47 s for 80 mph to the plate).
- Path: a curve from the release to the final location with the pitch's movement applied mostly in the last 40% ("late break", what makes good pitches hard). Fastballs drawn with a tiny ride; changeups/splitters with a late drop.
- The ball sprite is drawn bigger as it nears the batter (pitch cam).

### 8.5 Fatigue and pitch count

- `stamina` (25-99) sets how many pitches before decline: starters about 85-105 pitches at full rating; relievers 15-35.
- Energy bar (HUD): drops per pitch (more for high effort, more with runners on, more after long innings, more on max effort), recovers a little between innings.
- Effects below 60% energy: -velo (up to -3 mph), -break, smaller green window, more misses up and over the plate. Below 25%: "gassed" (HUD warning, catcher gestures).
- Reliever availability: pitches in the last 3 days reduce energy at the start (used in Quick Game only as "fresh" for v1; franchise later).

### 8.6 Pickoffs, holding runners, steals

- Pickoff throw: pitcher's `pickoff` rating and move (left-handers better to 1st), runner's lead size and reaction → safe/out from timing (throw arrival vs runner's dive back). A bad pickoff throw (rating + pressure) can get past the first baseman: runners advance.
- Slide step: delivery time to the plate ~1.25 s vs ~1.50 s from a full stretch; catcher pop time (Savant) ~1.85-2.05 s; runner time from his lead to 2nd from sprint speed. Steal result = race (all in seconds, so it's honest), plus the tag (catcher throw accuracy, infielder tag skill, slide).
- Disengagement limit (2 per PA) shown on the HUD as two small dots.

### 8.7 CPU pitching AI

- Picks pitch + location from: count, batter's hot/cold zones (from his splits), the pitcher's arsenal & usage, what he threw already this at-bat (sequencing: avoid the same pitch/location 3 times in a row, change eye level and speed), game state (no walks with bases loaded, pitch around a hot hitter with first open), difficulty (higher = better sequencing).
- Misses come from the pitcher's ratings (no meter for CPU, a CPU "grade" rolled from control, fatigue and pressure).
- Holds runners: pickoff attempts vs fast runners with big leads, pitchouts on likely steal counts, slide step.

---

## 9. Hitting

### 9.1 Zone hitting (default)

- The **contact cursor** (PCI-style oval, our own look: a pixel ring with a dot) moves around the zone. Its size: base from the batter's `contact` vs this pitcher's hand (L/R split), × swing type (Contact 1.25, Normal 1.0, Power 0.75), × difficulty, × guess-pitch bonus/penalty, × "hot zone" when the cursor sits in a hot zone (small).
- **Timing:** the ideal contact moment is when the ball reaches the contact point (in front of the plate for pull, deeper for opposite field). Timing error in ms: early → pulled foul / rollover; late → oppo / weak foul / swing through.
- Timing window (ms) for a "Perfect" grade: ~±12 ms Pro, Normal swing (Contact ±18, Power ±8), scaled by difficulty, by velo (faster pitch = window scaled down a bit in time but same in "feel"), and by the batter's `vision` and `contact`.
- Grades shown after the swing like the Mini2K shot feedback: **Perfect / Good / Early / Late / Very early / Very late** plus a cursor grade **Square / Under / Over / Off**.

### 9.2 Contact model

Inputs: cursor offset from the ball (vertical and horizontal, in cursor radii), timing error, swing type, batter's ratings (contact, power vs this hand), pitch quality (stuff, location: edges are harder), count (two-strike approach = contact bonus, power penalty).

Steps (`resolveSwing` in model.js):

1. **Miss or contact:** if the ball is outside the cursor → whiff, except a small foul-tip chance at the edge. Else contact probability from `stuff`, timing error and cursor offset.
2. **Foul or fair:** large timing errors spray foul (early = pull side foul, late = opposite side foul); top/bottom offset → foul back.
3. **Exit velocity (EV):** base from `power` (vs hand) and swing type, × square-up quality (cursor offset small, timing small), × pitch velo a little (faster in = faster out), minus a penalty for jammed (inside, late) or off the end (outside, early). Max EV ~ the batter's Statcast max EV.
4. **Launch angle (LA):** vertical cursor offset: ball above center of cursor → hit under it → high LA (fly/pop); below → ground ball. Plus the batter's `launch` tendency (his average LA from Savant) as a bias. Spread ~ ±8°.
5. **Spray angle:** timing (early = pull, late = oppo) + the user's left/right input at contact (Directional mode) + batter's pull tendency.
6. The engine returns `{ev, la, spray, spin}` and the physics module flies the ball.

Calibration target (CPU vs CPU, Pro, from 2025/2026 league averages; tune at M5 after reading the latest numbers): avg EV ~89 mph, barrel rate ~8%, hard-hit (95+) ~39%, GB 43% / LD 21% / FB 36%, whiff/swing ~25%.

### 9.3 Directional and timing-only styles

- **Directional:** no cursor; the stick at contact chooses pull/center/oppo and up (fly)/down (ground) intent; the game uses a hidden cursor centered on the pitch with error from ratings. Like a simpler arcade style.
- **Timing only:** press at the right time; the game picks everything else from ratings and the batter's tendencies. Best for Super Easy and phones.

### 9.4 Plate discipline (take or swing)

- The user decides. Ball/strike calls come from the umpire's zone (with ABS). Check swings: if the bat passed the commit point the umpire may call a swing (appeal to the base umpire on the CPU's side, automatic).
- CPU batters decide from `eye` (chase rate), `contact`, count, pitch location and type recognition (a hidden "read" roll that improves late in the flight; better `eye` reads earlier). Two-strike approach: protect, widen the swing zone, contact swings.

### 9.5 Guess pitch

- Before the pitch (G): choose a pitch type (from this pitcher's arsenal) and optionally a location half (in/out or up/down).
- Right type: cursor +20%, timing window +25%, and the HUD flashes the pitch type at release. Right location too: +10% more. Wrong: cursor -15%, window -15%.

### 9.6 Bunting

- Square early (B twice) or late (B once just before release, better for surprise, harder).
- Bunt result: cursor height decides pop-up vs good bunt vs foul; direction decides 1B/3B line. Bunt rating `bunt` sets the size of the good window. Drag bunts use speed.
- Sacrifice bunts, squeeze plays (runner on 3rd goes on the pitch with R + bunt), bunt for hits.

### 9.7 Hitting feel features

- Hot/cold zones: 9 cells in the zone + 4 outside from the batter's split data (hot = red, cold = blue, on the batter card at the plate; setting).
- Walk-up: name, number, today's line, season AVG/HR/OPS, hot/cold arrow.
- Batting stance packages (open, closed, crouch, high hands, leg kick, toe tap, no-stride) and swing packages (level, uppercut, slap) chosen per player from his data (height, power/contact split, LA tendency) and editable in `appearance.json`.

---

## 10. Ball physics (`src/engine/physics.js`)

- 3-D ball flight with gravity, drag (simple quadratic drag coefficient fit so a 105 mph, 28° fly carries ~400 ft at sea level, no wind), Magnus lift from backspin (more carry for fly balls, sink for topspin grounders), wind vector (park + weather), air density from altitude and temperature (Denver ~+5%, cold April night ~-3%).
- Ground balls: bounce with restitution by surface (grass slower, dirt faster, turf fastest), roll friction, odd hops (small random on dirt, seeded).
- Walls: height per segment; ball hitting the wall bounces back with damping; ball above the wall = home run; on the top of the wall = ground-rule rules per park (simplified: above the yellow line = HR).
- Foul poles: fair if it hits the pole.
- Catchability: the ball's landing spot and hang time feed the fielding model.
- Everything is computed in the engine at fixed steps, so the same seed gives the same flight.

---

## 11. Fielding

### 11.1 Positioning

- Normal positions from the alignment menu, adjusted for batter handedness and spray tendency (within the shift limits), park, situation (infield in with a runner on 3rd and < 2 outs late; no-doubles in the 9th with a lead; DP depth with a runner on 1st and < 2 outs; guard the lines late).

### 11.2 Reaching the ball (`fielding.js`)

- On contact, each fielder gets a **reaction delay** (from `reaction`, 0.10-0.35 s, longer if the ball is hit at him hard or he's shading the wrong way), then runs a route at `speed` (sprint speed from Savant) with a first-step burst from `range` (Outs Above Average based).
- Reach time vs ball arrival decides: easy catch, running catch, diving/jumping catch (probability from range, `glove`, distance short), or can't reach.
- Catch/drop: `glove` (fielding % and OAA) + difficulty of the play (speed of the ball, how far he had to go, wall, sun in day games (tiny), collision avoidance).
- Outfielders: wall jumps (home run robbery when the ball is within 1 ft above the wall at the wall and the fielder times the jump: user presses Space; CPU rolls from `range`, `jump` hidden).
- Infielders: forehand/backhand/charge/slow roller barehand/dive; the ball can be knocked down (no catch but kept in front: no error, runners advance on time).

### 11.3 Throwing

- Throw speed from `arm_str` (Savant arm strength, mph), accuracy from `arm_acc` (fielding errors and throwing value), plus the user's throw meter.
- **Throw meter** (manual throws): hold the base key; a meter fills; release in the green zone (size from `arm_acc`, shrinks when off-balance, on a dive, on a long throw, or rushing). Grades: Perfect (on the bag, chest high), Good, Off-line (fielder must leave the bag: safe chance), Bad (in the dirt / wide / over the head: throwing error chance). Overcharge → wild throw. Undercharge → slow/bounce throw.
- Release time ("transfer"): from `glove` and position (2B/SS quick, OF longer), plus a faster "quick throw" if the user presses the base key before the catch is done (with an accuracy penalty).
- Relay throws via the cut-off man (E); the cut-off can cut and throw to another base.

### 11.4 Double plays, tags and rundowns

- Double play turns by the 2B/SS (pivot animation), throws timed against runner speed.
- Tags: arm reach and timing vs the runner's slide (the slide picks feet-first or head-first, pop-up, hook slide away from the tag on close plays).
- Rundowns: fielders chase and throw; the user can throw back and forth (base keys); CPU closes the gap and tags; runners can dart back.

### 11.5 Catcher

- Framing (Savant framing runs → `framing`): borderline pitches get a better call (umpire mode).
- Blocking: pitches in the dirt with runners on; `block` rating decides if it's a passed ball/wild pitch.
- Pop time and arm for steals; throws behind runners (pickoff from the catcher, rare).

### 11.6 User fielding modes

- **Auto fielding + manual throws (default):** CPU runs the route; user chooses the base and times the throw meter; user can still press dive/jump.
- **Manual:** user moves the fielder (with a landing-spot marker, setting) and does everything.
- **Full auto:** CPU fields and throws (ratings only).

### 11.7 Errors

Errors are not dice: they come from the catch probability on routine plays and from throw grades, so sloppy users make more errors than CPU teams on Pro. Calibration: ~0.55 errors per team per 9 innings CPU vs CPU.

---

## 12. Baserunning

- Runner speed from Savant sprint speed (ft/s), acceleration from `speed` and `baserun` (baserunning value), turns at bases cost time (a wide turn ~0.15 s; good runners lose less).
- **Auto running (default):** CPU decides advances with a risk model: time to the next base vs the time the throw needs (estimated, with the fielder's arm and position), adjusted by score, outs and inning (aggressive with 2 outs, careful with the tying run on 3rd late and < 2 outs).
- **Manual running:** the user sends/holds runners (E/Q + base keys). The 3rd-base coach animation waves or holds to suggest (setting).
- Lead offs: normal lead; hold E before the pitch for a big lead (pickoff risk); secondary lead on the pitch.
- Steals of 2nd, 3rd and home (home only on the double-steal or vs slow pitchers), delayed steals, double steals.
- Tag-ups: left early → appealable out.
- Sliding: auto-chooses feet-first/head-first/pop-up/hook from the play; ratings decide how good the slide is vs the tag.
- Running into an out on purpose isn't possible; runners can't pass each other (engine forbids it).

---

## 13. Umpires, rules logic and reviews

- Home plate umpire: called zone with a small seeded error (worse at the zone corners), framing effect, ABS challenge (section 5).
- Base umpires: safe/out calls on close plays are exact (by the timing math), but the animation always shows a clear call. Replay review (manager challenge) is skipped in v1 (all calls are correct except balls/strikes).
- Infield fly, balk, obstruction/interference calls show a pixel umpire signal and a short text banner.

---

## 14. Players and ratings

### 14.1 Attributes (25-99, same range as Mini2K)

**Hitting:** `contact_l`, `contact_r` (vs LHP / RHP), `power_l`, `power_r`, `eye` (plate discipline), `vision` (pitch recognition / timing), `gap` (doubles power), `launch` (tendency, degrees), `pull` (tendency 0-1), `bunt`, `clutch` (tiny, optional, off by default).

**Running:** `speed`, `steal` (jump + success), `baserun` (instincts, turns).

**Fielding:** `glove` (hands), `range`, `reaction`, `arm_str`, `arm_acc`, `dp` (double-play turn, IF), `framing`, `block`, `pop` (catcher pop time).

**Pitching:** `stamina`, `velo` (FF velo mapped to 25-99), `control`, `stuff` (overall), `hold` (holding runners), `pickoff`, `composure` (pressure), `gb_rate` (tendency), per-pitch list (section 8.1).

**General:** `durability` (later, franchise), `pos` (primary), `positions` (all with a per-position defensive rating), `bats` (L/R/S), `throws` (L/R), `height_in`, `weight`, `age`, `number`, `two_way`.

### 14.2 Traits (our own set, up to 4 per player)

Examples: *Bad-ball hitter* (bigger cursor outside the zone), *Two-strike grinder*, *Dead-pull*, *Spray hitter*, *Fastball hunter*, *Breaking-ball killer*, *Base stealer*, *Wall climber*, *Cannon arm*, *Vacuum glove*, *Framer*, *Workhorse* (stamina), *Closer mentality* (composure in the 9th), *Groundball machine*, *Strikeout artist*, *Pinpoint*, *Effectively wild*. Traits are earned from the stats (rules in `build_ratings.py`), never hand-given except the labeled overrides.

### 14.3 Overall (OVR)

- Position players: weighted by position (C and SS weight defense more, 1B/DH weight hitting almost all). Roughly the player's WAR rate per 600 PA mapped to 45-99.
- Pitchers: from FIP/xFIP-based run prevention per inning, stamina weighted for starters.

### 14.4 Ratings from real stats (the Mini2K approach)

Sources (read with dates in `data/sources/`, as in Mini2K): Baseball-Reference (standard batting/pitching, splits, fielding), FanGraphs (plate discipline, batted ball, platoon splits, WAR), Baseball Savant / Statcast (sprint speed, arm strength, OAA, framing, pop time, EV/LA/barrel, pitch arsenal: velo, movement, spin, usage, whiff, run value).

Mapping (each is a percentile among qualified players, then mapped to 25-99 with regression to the mean for small samples; 2026 full season with 2025 blended at 0.35):

| Attribute | From |
| --- | --- |
| contact_l / contact_r | K% and AVG/BABIP vs that hand, zone contact % |
| power_l / power_r | ISO, HR/FB, barrel %, max EV vs that hand |
| eye | BB%, chase % (O-Swing) |
| vision | zone contact %, whiff % vs velo |
| gap | 2B+3B per BIP, line-drive % |
| launch, pull | average launch angle, pull % |
| speed | sprint speed |
| steal | SB, SB% per opportunity, + speed |
| baserun | baserunning runs (BsR) |
| glove, range, reaction | fielding runs / OAA by position, fielding % |
| arm_str, arm_acc | Savant arm strength; throwing errors, outfield assists |
| framing, block, pop | framing runs, blocking runs, pop time |
| velo, stuff, control | FF velo; K%, whiff %, pitch run value; BB%, zone % |
| stamina | pitches per start, IP per appearance |
| hold, pickoff | SB allowed per opportunity, pickoffs |
| composure | high-leverage splits (small weight, heavily regressed) |

Small samples (rookies, late call-ups): regress harder; `sample.confidence` like Mini2K (`high`, `medium`, `low`, `none`). Reserve / IL players with no 2026 games get replacement-level priors (as in Mini2K).

Labeled judgment overrides only in `data/overrides.json`, each with a reason.

### 14.5 Appearance

- Heights and weights from the real listings; sprites scale with `height_in` and get a build (slim/average/thick) from weight.
- Skin tones per player in `data/appearance.json` `tones` (estimates, editable there, as Mini2K).
- Batting stance, windup and arm slot packages (from Savant release data), glove hand from `throws`, hair/beard/eye-black looks (estimates, editable), uniform number on the back.

---

## 15. Clubs and rosters

- All 30 MLB clubs: ARI, ATH, ATL, BAL, BOS, CHC, CWS, CIN, CLE, COL, DET, HOU, KC, LAA, LAD, MIA, MIL, MIN, NYM, NYY, PHI, PIT, SD, SF, SEA, STL, TB, TEX, TOR, WSH.
- Each club in `teams.json`: `code, city, name, league (AL/NL), division, colors (primary, secondary, accent), park_id, default_lineup_vs_r, default_lineup_vs_l (9 ids + positions), rotation (5 SP ids), bullpen roles (closer, setup, middle, long, opener), bench, team_overall, hit/pitch/def sub-ratings`.
- Rosters: 26-man active as of the build date (offseason: projected 26 from the 40-man by playing time, labeled "projected"); IL players shown, not selectable (`available:false`), as in Mini2K.
- Rebuild rosters any time with `python3 tools/build_ratings.py` after updating `raw_data.py`; the date is printed on the Rosters screen.

---

## 16. Team AI and managing (`ai.js`, `subs.js`)

- **Lineup:** best 9 vs the starter's hand (platoon), OBP at the top, power 2-4, speed considerations, defense at C/SS/CF.
- **Pitching changes:** pull the starter on pitch count, energy, times through the order (3rd time penalty, modeled in the contact model as +familiarity for the batter), runs allowed, leverage; bring in the reliever whose matchup is best (handedness, stuff), respect the three-batter minimum; closer for save situations in the 9th (scaled to the last inning in short games), setup in the 8th.
- **Warm-up:** the CPU gets a reliever up an inning or a few batters ahead.
- **Pinch hitting / running / defensive subs:** late, close games: pinch hit for weak bats vs the reliever's hand, pinch run for slow runners representing the tying/winning run, defensive replacement with a lead.
- **Strategy calls:** steals (runner `steal` vs pitcher hold + catcher pop + count), hit and run, sac bunt (low in modern baseball; only with weak hitters, late, close), squeeze (rare), intentional walk (first base open, dangerous hitter, next hitter weaker), infield in, no-doubles defense.
- **Difficulty** changes the CPU's batting eye and contact, its pitch sequencing and command, its fielding reaction, its managing quality (Rookie makes "okay" choices, Hall of Fame makes near-best ones).

---

## 17. Difficulty

| Level | User hitting | User pitching | CPU hitting | CPU pitching | CPU fielding |
| --- | --- | --- | --- | --- | --- |
| Super Easy | huge cursor, wide window, pitch location hint, no K on foul tips | big green (never below Rookie), CPU chases a lot | weak eye, low contact | hittable, center-cut | slow reactions |
| Rookie | +40% cursor, +40% window | +40% green | below average | more mistakes | slightly slow |
| Pro (default) | 1.0 | 1.0 | league-like | league-like | league-like |
| All-Star | -15% | -15% | sharp eye | good sequencing | sharp |
| Hall of Fame | -30% | -30% | best eye, sits on pitches | elite sequencing, paints edges | elite |

Values live in `DIFFICULTY` (`ai.js`), like Mini2K: `cursorScale`, `timingScale`, `greenScale`, `throwGreen`, `cpuEye`, `cpuContact`, `cpuCommand`, `cpuSequencing`, `cpuReaction`, `cpuManaging`. Gameplay sliders (Settings, advanced) override any of these per side.

---

## 18. Momentum, fatigue and injuries

- Fatigue: pitchers (8.5); position players a light game-long energy only for catchers (blocking/framing drop a hair late in a long game) and runners after many sprints (cosmetic in short games).
- Injuries: setting off by default. If on: rare (HBP, collisions, pulled hamstring on a steal), player leaves, forced sub.
- Momentum: no hidden "momentum" boosts to ratings. Crowd noise and commentary react, nothing else (keeps results honest).
- Hot/cold streak: a small per-game "feel" roll per batter at game start (±3% contact/power), like Mini2K's small hot/cold factor, shown as a flame/ice icon on the batter card.

---

## 19. Presentation

### 19.1 Score bug and HUD

- Bottom-left bug: away/home codes in club colors, runs, inning with ▲/▼, the base diamond (filled bases), outs (dots), count (B-S), pitch count of the current pitcher, pitch clock, challenge dots.
- Batter card (bottom, at walk-up and on the first pitch): name, number, today, season line, hot/cold zones mini.
- Pitcher card: name, pitch count, energy bar, today's line; pitch arsenal row with selected pitch.
- Meters near the action: pitch meter by the pitcher, throw meter by the fielder, timing feedback by the batter.

### 19.2 Replays

- Instant replay at a dead ball (Z): the last play from the event log + stored ball flight; cameras: broadcast, high home, side; speed 1x / 0.5x / 0.25x; scrub.
- Auto replay for home runs, great catches, close plays at the plate, walk-offs (setting on).
- Highlights at the final: 3-6 best plays by win probability added.

### 19.3 Big moments

- Home run: trot (with per-player trot speed), fireworks in parks that have them (our own pixel burst), dugout high-fives, curtain call for walk-off.
- Walk-off: team runs out to home plate, celebration pile.
- Strikeout to end the inning: pitcher fist pump (per-player package).
- Great catch: crowd jump, replay.

### 19.4 Commentary (text)

- Two-voice text ticker (play-by-play + color) generated from the event log with templates and stats ("That's his 3rd double tonight", "First pitch fastball for a strike, he's 0-1"). Same approach as MiniSoccer.

### 19.5 Audio (WebAudio synth, no files needed)

- Crack of the bat by EV and quality, glove pop by velo, umpire's strike call (synth "stee-rike" blip), crowd murmur, swell on fly balls by distance, organ riffs (our own short motifs) between pitches on Quick Pitch off, walk-up beat (generic), pitch clock tick at 5 s.

### 19.6 Menus

- Pixel menus as in Mini2K (fonts, borders), club colors on cards, ballpark thumbnails.

---

## 20. Stats

All derived from the event log (`boxscore.js`):

- **Box score:** batting (AB R H RBI BB K AVG for the season too, 2B 3B HR SB CS LOB), pitching (IP H R ER BB K HR PC-ST ERA), fielding (E, DP, A), team (LOB, RISP x-for-y).
- **Line score** by inning, R H E.
- **Pitch log:** every pitch (type, velo, location, call, result), per pitcher mix and whiff/CSW %.
- **Batted balls:** EV, LA, distance, spray chart per team/player, xBA from a simple EV/LA lookup table.
- **Win probability graph** (from a simple run-expectancy table by inning, score, outs, bases) and WPA leaders; Player of the Game = top WPA.
- Season stats on cards come from the real data (2026) and are not changed by Quick Games (franchise later).

---

## 21. Animation catalog (target ≈ 210)

Procedural pixel rig from Mini2K (`actors.js` state machine, per-player packages with `style(e)`), new baseball pose sets in `anims.js`. View the full list in `tools/sprite_viewer.html`.

| Group | Count | Examples |
| --- | --- | --- |
| Pitching deliveries | 24 | windup and stretch × (overhand, 3/4, sidearm, submarine), high leg kick, slide step, quick pitch, rocker step, pause-hold (legal), follow-through × arm side fall-off, falls toward 1B/3B |
| Pitcher misc | 14 | get sign (nod/shake), rub ball, step off, pickoff 1B (RHP spin, LHP leg-kick move), pickoff 2B spin, fist pump, glove pop, walk to dugout, mound visit huddle, warm-up toss, bullpen throw, cover 1B, field comebacker |
| Batting stances & routines | 18 | 8 stances (open, closed, crouch, upright, high hands, bat wrap, leg kick, toe tap), step out, adjust gloves, tap plate, practice swing, walk-up, timeout hand |
| Swings | 22 | normal/contact/power × (high, middle, low, inside, outside), check swing, whiff spin, foul off fists, two-strike shorten-up, slap, lefty and righty mirrors (by flip) |
| Bunts | 8 | square early, pivot late, sac bunt, drag (RHB/LHB), push, pull back, pop-up bunt |
| Batter results | 10 | bat drop and run, bat flip (light), stare-and-trot, frustrated walk back, HBP flinch and walk, walk toss bat, strikeout looking turn, called strike glare (light), ABS helmet tap |
| Catcher | 16 | squat, sign flash (hidden), frame low/edge, block dirt ball, pop and throw 2B/3B, throw behind runner, mask off for pop-up, tag at home (sweep), receive and fire back, mound visit, ABS cap tap, run to back up 1B |
| Infield | 30 | ready creep, charge, forehand, backhand, dive left/right, slide stop, barehand slow roller, flip to 2B, DP pivot (2B across, 2B behind, SS across), turn and fire, sidearm throw, jump throw (SS hole), pop-up camp, back-pedal catch, tag at bag, sweep tag, stretch at 1B, scoop, pickoff receive and tag, rundown chase |
| Outfield | 22 | ready, drop step, sprint, running catch, basket catch, sliding catch, diving catch, crash wall, leap at wall, robbery, field single on hop, field off wall, crow hop throw, cut-off throw, hit the cut-off man, sun shade (day), collision avoid wave-off |
| Running | 22 | lead off, shuffle, dive back, steal start, delayed steal, run to 1B, round the base wide/tight, slide feet-first, head-first, hook, pop-up slide, collision avoid at home, tag up, HR trot (×3 speeds), celebration at home, high-fives |
| Umpires / coaches | 12 | strike call (by umpire style ×3), safe, out, foul, fair, infield fly point, balk point, time, 3B coach wave/hold/stop |
| Team / crowd | 12 | dugout rail, celebration pile, handshake line, bullpen warm-up, pitching change walk, manager to mound, mound huddle, fan stand-up, wave (rare) |

Per-player packages: 8 stances, 6 windups, 3 trot speeds, 3 umpire styles, celebration packages, all picked from data and editable in `appearance.json`.

---

## 22. Home Run Derby (own mode)

Like StreetBall in Mini2K: its own rules and look, and every other mode bit-for-bit unchanged (checked by state hashes in `golden.mjs`).

- 1 to 8 hitters (any players, pick from rosters), seeded bracket by season HR.
- Rounds of **3 minutes** (setting 1-4 min), timer stops at 1:00 for a 30 s bonus period; +30 s bonus time if at least one HR went 440+ ft. Final round 2 minutes.
- Batting-practice pitcher (or user pitches for a friend in two-player): soft, middle-in pitches; the user only times and aims (Power swing default).
- Outs don't exist; every non-HR swing is just a "miss". HR distance, EV and a running "longest" leaderboard.
- Look: night, fireworks, brighter crowd, pixel distance numbers popping on landing, "gold ball" (later idea).
- Two-player: hot-seat (take turns) or user pitching vs user hitting.

---

## 23. Practice

- **Batting practice:** choose a pitcher (any), pitch types, zones, count; shows timing/cursor grades, EV/LA, heat map of results.
- **Pitching bullpen:** throw to a catcher target, see grades, movement, location dots.
- **Fielding drills:** grounders (random hops), fly balls (wind on/off), double plays, relays, catcher pop-and-throw.
- **Baserunning:** steal practice vs a pitcher and catcher of your choice, with time readouts (delivery, pop, runner).

---

## 24. Online (later milestone, M9)

- Reuse Mini2K netcode (`src/net/`: host authority, input frames, requests applied at the same step, catch-up/snap, snapshots, fingerprints) and the relay server (`HubLink`, room prefix `mmlb-`).
- Modes: **1v1** (each person controls a whole club), **co-op 2v1 / 2v2** (seats: Pitcher/Catcher + Fielders on defense, Batter + Runners on offense; seat keys like Mini2K's `SEAT_KEYS`).
- Input frames carry the meter holds and the swing timing count (like the Mini2K guest shot timing fix: never let one screen decide a result outside the frames).
- Baseball is friendlier to latency than basketball: a pitch is a discrete event; the hitter's timing is judged on the hitter's own screen count (sent in the frame), and the pitch's flight is identical on both screens from the release frame.
- Pushing to the relay server needs AR's OK (project rule).

---

## 25. Phone build

- Same split as Mini2K Mobile: separate build `dist/minimlb-mobile.html`, touch controls (7.4), fill-the-screen canvas scale, fullscreen + landscape lock on game start, "turn your phone" screen in portrait, settings saved under `minimlb-mobile.settings`.
- Timing only hitting and Classic pitching are the phone defaults (setting can switch).

---

## 26. Technical budgets

- 60 fps on a mid laptop and a 2021+ phone; under 6 ms update + render per frame on desktop Chrome.
- Single file under 2.5 MB (`node tools/build_standalone.mjs`).
- Headless engine sim: a 9-inning CPU vs CPU game in under 40 ms in Node (so `sim_check` with 150 games per matchup stays a few minutes).
- Memory: event log for a 9-inning game ~300 pitches ≈ 150 KB.

---

## 27. Checks and testing

| Check | What it does | Pass rule |
| --- | --- | --- |
| `node tools/sim_check.mjs [--games N]` | sims N games per sample matchup (default 150) headless, prints per-team-per-9 averages | inside tolerance of targets (below) |
| `node tools/test_rules.mjs` | scripted unit tests: counts, walks, infield fly, force/tag, tag-up, ghost runner, pitch clock violations, disengagement limit, three-batter minimum, walk-off, earned runs, save rules, ABS challenge counts | all pass |
| `node tools/live_check.mjs` | plays full games through the live layer with a scripted input bot (user and CPU) | games end, box = pbp, no stuck states |
| `node tools/golden.mjs` | fixed seeds, hashes of event logs; render-only work must stay PASS; `--record` only after an intended gameplay change | PASS |
| `node tools/physics_check.mjs` | known batted balls: 105 mph/28° ≈ 400 ft sea level, Denver +~20 ft, wind out +, wind in − | within ±3% |
| `node tools/net_check.mjs` (M9) | two simulated peers with latency/jitter, same fingerprints at the end | PASS |
| Playwright screenshots | menus, pitch cam, field cam, HR, box score (scripts in the scratchpad, not the repo) | visual check |

**Calibration targets** (per team per 9 innings, CPU vs CPU, Pro; refresh from the latest full MLB season when building M5, these are approximate recent league averages):

| Stat | Target | Tolerance |
| --- | --- | --- |
| Runs | 4.4 | ±0.35 |
| Hits | 8.1 | ±0.6 |
| HR | 1.15 | ±0.2 |
| BB | 3.2 | ±0.4 |
| K | 8.5 | ±0.7 |
| AVG / OBP / SLG | .245 / .315 / .405 | ±.012 / ±.012 / ±.020 |
| BABIP | .290 | ±.015 |
| Pitches per team | 146 | ±10 |
| SB / CS | 0.75 / 0.2 | ±0.2 / ±0.1 |
| Errors | 0.55 | ±0.2 |
| GIDP | 0.75 | ±0.2 |
| Starter IP (9-inn) | 5.3 | ±0.5 |

User-played games are allowed to differ (like Mini2K's harder scoring); a "Realism" slider set can bring them in line.

---

## 28. Milestones (build order, like Mini2K)

| # | Milestone | Contents | Done when |
| --- | --- | --- | --- |
| M0 | Repo + data | folder layout, `CLAUDE.md`, `raw_data.py`, `build_ratings.py`, `players.json` / `teams.json` / `parks.json` for 30 clubs, roster viewer page | roster viewer loads all 30, IL shown |
| M1 | Engine v1 (headless) | rules, count, outs, bases, pitch-by-pitch model, contact → EV/LA/spray, physics, fielding/throw/running timing, subs/bullpen, event log, box score | `sim_check` near targets, `test_rules` pass |
| M2 | Live layer + top-down view | 60 Hz loop, user pitching (meter), hitting (cursor + timing), auto fielding + throw meter, auto running, simple top-down render | play a full game vs CPU in the top-down view |
| M3 | Broadcast view | pitch cam + field cam, pixel parks (5 first, then all 30), rig with ~80 core animations, HUD, score bug, meters | a full game looks like a broadcast |
| M4 | Full controls + coach menu | steals, pickoffs, bunts, guess pitch, manual running/fielding, ABS challenges, pitch clock, pause/coach menu (subs, pitching changes, mound visits, IBB, alignment), box score, pbp | definition of done (section 29) |
| M5 | Calibration + difficulty | tune `MODEL`/`TUNE`/`DIFFICULTY` to targets, 5 difficulty levels, CPU managing, golden baseline recorded | `sim_check` PASS, golden recorded |
| M6 | Presentation | ~210 animations, replays, HR/walk-off sequences, commentary, audio, final screen stats | |
| M7 | Home Run Derby + Practice | own modes, state hashes for other modes unchanged | |
| M8 | Standalone + phone build | `dist/minimlb.html`, `dist/minimlb-mobile.html`, touch controls | both play offline by double-click |
| M9 | Online | 1v1 and co-op on the relay | `net_check` PASS, AR's OK before any relay push |
| M10 | Later | franchise/season, postseason, Higgsfield art (logos of our own design, title screen, portraits) | own PRDs |

---

## 29. Definition of done for the MVP (M4)

- Pick any 2 of the 30 clubs, play a full 9-inning (or shorter) game vs CPU with real rosters and real starting pitchers.
- Pitching meter, hitting cursor + timing, throws with a meter, auto running and manual steals all work.
- Walks, strikeouts, HBP, wild pitches, passed balls, errors, double plays, sac flies, infield fly, tag-ups and force outs all happen.
- Pitch clock violations happen (CPU and, above Rookie, user), disengagement limit enforced, three-batter minimum enforced, extra innings with the runner on 2nd.
- Pitching changes and pinch hitters work from the coach menu and for the CPU; bullpen warm-ups work.
- Box score and line score match the play-by-play; earned runs and W/L/S are right.
- `node tools/sim_check.mjs` and `node tools/test_rules.mjs` pass.

---

## 30. Decisions made in this PRD (mine, AR can change any)

1. **Name:** "MiniMLB" (working title).
2. **Real MLB clubs and players**, ratings from 2026 stats with 2025 blended at 0.35, rosters as of the build date (projected 26 in the offseason). No logos or official kits.
3. **Default game length:** 3 innings (menu 1/2/3/5/7/9). A full 9 with Quick Pitch is ~30-40 min.
4. **Default controls:** Zone hitting (cursor + timing, Contact/Normal/Power on J/Space/K), 3-press pitch meter, auto fielding with manual throw meter, auto running. Base keys 1-4 (and IJKL diamond); gamepad classic diamond layout (B 1st, Y 2nd, X 3rd, A home).
5. **All 2026 MLB rules on by default**, including ABS challenges, pitch clock, ghost runner, DH, shift limits; each has a toggle.
6. **Difficulty:** Super Easy, Rookie, Pro (default), All-Star, Hall of Fame.
7. **StreetBall-equivalent mode** is Home Run Derby, built so other modes stay bit-for-bit unchanged.
8. **Online and franchise are later milestones**, not in the MVP.
9. **Phone build** follows Mini2K Mobile with Timing-only hitting by default.
10. **Text commentary only**, WebAudio synth sounds, no audio files.

### Open questions for AR

1. Is the name OK, or do you want something else (e.g. "Mini MLB", "MiniBall")?
2. Default innings: 3 OK, or 9 like a real game, or 5?
3. Hitting default: cursor (zone) or timing-only (simpler, like a phone game)?
4. Should user scoring be made harder like Mini2K (CPU runs ~4.4 per 9 now), or stay realistic?
5. ABS challenges on by default, or off for simplicity?
6. First 4 clubs to build and tune (Mini2K started with a few teams): e.g. NYY, LAD, BOS, CHC?
7. GitHub repo for this game, or bundles/zips in the project folder like the earlier games?
8. Online in v1, or after the vs-CPU game feels right?
