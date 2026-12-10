# MiniMLB status

## v1 (2026-12-10): first offline build

**Play:** `dist/minimlb.html` (same file as `builds/minimlb-v1.html`). One file, no network, double-click to open.
Source snapshot: `builds/minimlb-v1-src.zip`.

### What's in it
- Modes: Quick Game (vs CPU, pick home or away), Watch CPU vs CPU (1x/2x/4x/instant), Two Players (same keyboard or two gamepads), Home Run Derby (5/7/10 outs), Practice (batting vs any pitcher), Rosters, Settings, Controls.
- 2026 rules: pitch clock (human pitcher; CPU games roll rare violations), ABS challenges (2 per team, kept when won, 1 more in extras), extra-inning runner, universal DH, three-batter minimum (it hides the pitching-change button), walk-off scoring, infield fly, ground-rule doubles.
- Pitching: 3-press meter (start, effort, release on the green line), pitch select 1-5, aim, pickoffs (E + base), intentional walk (V).
- Hitting: zone cursor + timing, normal/contact/power swings, bunt stance, guess pitch, check feedback (PERFECT/GOOD/EARLY/LATE + SQUARE/UNDER/OVER).
- Fielding: auto fielders, manual throws (base key, hold for power, green window; tap = normal throw; press early to queue). Auto runners.
- Pause/coach: pitching change, pinch hitter, box score, speed (watch), controls.
- Final screen: line score, box score with W/L/S, player of the game, play again / swap sides.

### Decisions I made (AR to confirm)
- PRD defaults for the open questions: 3 innings, Pro, zone hitting, 3-press meter, auto fielding + manual throws, auto running, all 2026 rules on.
- Real club names and player names, no logos; parks are "<City> Park".
- Rosters and ratings are **hand-estimated** (mid-2026), labeled in the menu. The PRD's ratings pipeline from real stats is not built yet.
- Camera: pitch cam from center field (offset toward left-center), field cam from behind home that follows the ball.
- Steal on offense: Shift + base (1P), F + base (P1) / ; + base (P2). Pickoff: E + base (1P).

### Checks (all run on the built HTML / engine)
- `node tools/physics_check.mjs`: PASS (105 mph / 28 deg -> 395 ft; Denver +22 ft; wind out/in +40/-47 ft).
- `node tools/sim_check.mjs --games 30` (180 nine-inning CPU games): all targets OK except BABIP .306 (target .290 +/- .015). An earlier 900-game run passed BABIP at .303. ~60 ms per game (PRD budget 40 ms: not met).
- `NODE_PATH=$(npm root -g) node tools/smoke.mjs <outdir>`: every mode starts and reaches its end screen with a bot driving the human side; no console errors.
- `NODE_PATH=$(npm root -g) node tools/live_check.mjs`: IBB, three-batter minimum, pitching change, pickoff, ABS challenge, steal: all PASS.

### Not verified / known gaps
- Feel, look and fun: untested by a person (timing window, meter speed, cursor size, camera). Strike zone is small on screen at 640x360.
- Gamepads: mapped but never tested with a real pad.
- Sound: WebAudio synth, not listened to.
- Not built yet (PRD): manual fielding/running, directional/timing-only hitting, classic pitching, replays, catcher/batter cams, weather, injuries, franchise, online (M9), touch controls, hot/cold zones, CPU pinch hitting, defensive subs, mercy rule, check swings, hit-and-run, tag-up control.
- Sprites are side-view only (the pitcher shows his face in the pitch cam).

### Files
- `src/data.js` rosters/parks, `src/engine.js` headless rules + physics + fielding sim, `src/render.js` canvas drawing, `src/live.js` input/sound/live game, `src/ui.js` menus, `src/index.html` shell.
- `tools/build.mjs [--version N]` inlines everything into `dist/minimlb.html` (and `builds/minimlb-vN.html`).
- `shots/` screenshots from v1.
