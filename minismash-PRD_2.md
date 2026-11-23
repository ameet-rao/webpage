# MiniSmash PRD

Nov 21, 2026 · @AR

## 1. Overview

MiniSmash is a browser platform fighter in the same retro pixel style as Mini2K, MiniSoccer and the other games in this project. Up to four fighters brawl on floating stages. Every hit adds to a damage percent, and the higher your percent, the farther the next hit launches you. You lose a stock when you are knocked past the edge of the screen. Last fighter standing wins.

The roster is AR's friends, drawn as chunky pixel caricatures with cartoon movesets built on their in-jokes (basketballs, a puzzle cube, a volleyball spike, a fizzy bottle, a jacked-skinny boxer), plus six original fighters. Every fighter has a full moveset: jab, three tilts, dash attack, three smash attacks, five aerials, grab and four throws, four specials and an Ultimate.

It ships like the other games: one HTML file you double-click to play, a seeded deterministic engine, keyboard and gamepad, vs CPU, local multiplayer on one computer, and online play for 2 to 4 people through the same Mini2K relay server on Railway.

### Product pillars

1. **Easy to pick up, deep to master.** Two attack buttons, a jump and a shield. Directions change every move. Underneath sit short hops, fast falls, DI, ledge play, shield and parry, and combos.
2. **Knock them off, don't drain a bar.** Percent damage plus growing knockback, off-stage battles, recovery and edge-guarding.
3. **Our friends, cartoon style.** Fifteen friend fighters with movesets everyone in the group will recognize, kept friendly and silly.
4. **Party chaos on a switch.** Items, stage hazards and Ultimates for party nights. Items off, flat stage, 3 stocks for serious 1v1s.
5. **Play together.** 4 players on one computer (keyboard plus gamepads) and 2 to 4 players online with rollback netcode, so it feels good even on school wifi.
6. **Juicy pixel feel.** Hit freeze, screen shake, big hit sparks, KO blasts, slow-mo on the final KO.

### What carries over from Mini2K and MiniSoccer

| Mini2K / MiniSoccer element | MiniSmash equivalent |
| --- | --- |
| Vanilla JS modules, Canvas 2D, no build step, no new dependencies | Same |
| `src/engine/` with `MODEL`, `TUNE`, `DIFFICULTY`, real-time `live.js` | Same layout: fighter physics, hitboxes, knockback model, CPU brains |
| Seeded RNG, fixed 60 Hz steps, stats from the event log | Same. Determinism is also what makes rollback netcode possible. |
| Procedural pixel rig, per-player animation packages | Same rig idea, fighter-sized sprites (about 48 px tall at 1x), about 70 animations per fighter |
| Pixel menus and fonts (`pixelfont.js`) | Reused, fighting-game skin |
| Coach menu (P), controls panel (H), fullscreen (M) | Pause (P / Start), controls panel (H), fullscreen (M) |
| Online: relay server, room codes, Online now list, empty seat = CPU, rejoin by code | Same server and lobby. Netcode upgraded from host-authority to rollback for 2 to 4 players. |
| `golden.mjs`, `test_rules.mjs`, `live_check.mjs`, `net4_check.mjs` | Same checks plus `frame_check.mjs` (move frame data) and `rollback_check.mjs` |
| Difficulty: Super Easy, Rookie, Pro, All-Star | CPU level 1 to 9, grouped as Super Easy (1-2), Rookie (3-4), Pro (5-6), All-Star (7-8), Legend (9) |

## 2. Scope, non-goals, originality and content rules

### In scope (v1)

- **Brawl:** 2 to 4 fighters, any mix of humans and CPUs, free-for-all or teams (2v2, 2v1v1, 3v1).
- **Rules:** Stock (default 3), Time (default 2 min, KOs minus falls), Stamina (HP bars, 150 HP), sudden death.
- **Local multiplayer:** up to 4 humans on one computer (2 on keyboard, the rest on gamepads, or 4 gamepads).
- **Online:** 1v1, free-for-all and 2v2 for 2 to 4 people through the Mini2K relay server, with the Online now list, room codes, empty seats filled by CPU, rejoin, and rematch.
- **Training:** pick any fighter and a dummy, show hitboxes, frame data, percent controls, CPU behavior (stand, jump, shield, attack, DI out), slow motion, frame advance.
- **Gauntlet:** fight 8 CPUs in a row with rising levels, ending in a 2-on-1 boss match against a giant fighter. Best time and score saved in browser storage. (Last milestone.)
- **Home-Run Box:** 10 seconds to damage a sandbag dummy, then launch it as far as you can. Distance leaderboard in browser storage.
- 21 fighters (15 friends, 6 originals), 9 stages each with a Flat version and a hazards toggle, 20 items, Ultimates.
- Results screen with stats, replays of the last match (input recording, so replays are tiny).

### Out of scope (v1)

- Story mode, adventure mode, unlockables, collectibles, a stage builder.
- Ranked matchmaking with strangers. Online is for friends with a code or the Online now list.
- Voice acting. Sound effects and music are synthesized in Web Audio.
- Touch controls on phones.
- 3D. MiniSmash is 2D pixel art.

### Originality rules

AR first asked for a one-to-one copy of a well-known commercial platform fighter, using its characters. We are not doing that, even for personal use. MiniSmash is an original game in the platform-fighter genre:

- No characters, names, stages, items, music, sound effects, menus, HUD design, logos or look from any commercial fighting game. Fighters, stages and items are ours.
- Genre mechanics are shared conventions and are fine to use: percent damage, knockback that grows with percent, stocks, ledges, shields, dodges, grabs, tilts and smashes, specials, items, launch-off-screen KOs. Every number and formula in this PRD is our own tuning.
- Names to avoid on purpose: no "Final Smash", "Smash Ball", "Assist Trophy", "Battlefield", "Final Destination", "Home-Run Bat" or any series names. We use **Ultimate**, **Hype meter**, **Hype Orb**, **Flat** stage versions, and our own item names.
- The working title "MiniSmash" uses a common word and is fine for a personal project. If AR ever shares it publicly, consider a new name (see section 27).

### Content rules for the friend fighters

The fifteen friend fighters are real people, so their movesets are cartoon and friendly, the kind of jokes everyone in the group can laugh at, including the person being drawn. Specific calls made in this PRD:

- **Mihir.** The requested moves were made non-sexual. Mihir is a showman dancer whose comedy move is the hip bump. The Ultimate is **Bump Quake**, a giant hip-bump that sends a shockwave across the stage. The "lesbian attack" idea was left out, since a real person's sexuality isn't used as a gag.
- **Aayan.** No alcohol. The vodka and wine became cartoon **fizzy bottles**: shaken-soda splash attacks, a slippery puddle, and a **Grand Cork Cannon** Ultimate.
- **Devesh.** Nobody gets thrown. Devesh summons **Ren**, an ally who sprints in and shoulder-charges. The Ultimate is **Ren's Rush**, a tag-team combo with Ren.
- **Manav.** An original big-ape bruiser archetype (chest beats, ground pounds, a giant log), not based on any existing game character.
- **Neil.** "Throws random stuff" became a random-object toss from a silly loot table (rubber duck, slipper, pizza slice, phone, rare anvil).
- **Rohit.** A coder whose attacks are keystrokes, code blocks and a thrown **Supercomputer** Ultimate.
- **Josh.** Thrown crabs plus a map-pin "geolocation" attack. It stays cartoon: a pin marks you, then a giant pin falls on you (**Locked On** Ultimate).
- **Alek.** Textbooks of different subjects, and a **Knowledge Attack** Ultimate that ends with a giant A+ stamp.
- **Ryan.** Tennis serves, tosses and returns, with the **TENNIS SLAM** Ultimate.
- **Vaibhav.** Soccer kicks and dribbling, with the **Golazo** giant-kick Ultimate.
- Everyone else's moves follow AR's notes directly.

Each fighter has family-friendly taunts and victory poses. Sprites are caricatures by hairstyle, clothes and signature prop. No photo likenesses are drawn into the game unless AR supplies art.

## 3. Research summary: what makes the genre work

Sources read: the platform-fighter knockback and hitstun write-ups on SmashWiki (Knockback page) and the dragdown wiki (hitstun = 0.4 × knockback, "Hitting the Opponent"), the Rivals of Aether II "How to Play" guide on dragdown wiki (ledge rules, recovery resources, tilt vs tap inputs, keyboard defaults), and an open-source platform-fighter design doc (makgora, `docs/design/platform-fighters.md`). Takeaways that drive this PRD:

1. **Knockback = base + growth × damage state.** Every hitbox has a base knockback (how far it sends at 0%) and a growth (how much it scales with the target's percent). Light fighters fly farther, heavy fighters less. This single formula is the heart of the genre. Ours is in section 8.3.
2. **Hitstun is proportional to knockback** (about 0.4 frames per unit in the reference games). That makes low-percent hits combo and high-percent hits launch. We use the same ratio as a starting point and tune it.
3. **Launch speed decays each frame**, so a launched fighter slows down and can recover if they weren't hit hard enough. Blast zones beyond the screen edge decide KOs.
4. **Directional Influence (DI).** The launched player nudges their launch angle by holding a direction. It is the main defensive skill and turns combos into a guessing game.
5. **Recovery resources refresh on landing or ledge grab:** one double jump, one air dodge, one up special, one wall jump. Up special usually ends in a helpless fall.
6. **Ledges** auto-grab when you are close, give brief invincibility, and offer four getups (neutral, attack, roll, jump). Repeated regrabs without touching ground lose the invincibility, which stops ledge stalling.
7. **Tilt versus tap.** A soft direction gives walk and tilts. A hard flick gives dash and smashes. On keyboards this needs a walk modifier or a dedicated smash key. We do both (section 10).
8. **Shield and parry.** A shrinking bubble shield that breaks when overused, and a precise-timing parry that rewards reads.
9. **Stale moves.** Reusing the same move in a short window weakens it, which pushes variety.
10. **Hit freeze (hitlag)** for a few frames on every hit sells the impact and is the cheapest juice in the genre.

## 4. Technical approach and architecture

Vanilla JavaScript ES modules drawing to one Canvas 2D element. No build step, no third-party libraries. `tools/build_standalone.mjs` inlines everything into one file (`dist/minismash.html`) exactly like Mini2K and MiniSoccer.

### Layers

| Layer | Folder | Responsibility |
| --- | --- | --- |
| Data | `data/` | `fighters/*.js` (one file per fighter: stats, moves, hitboxes, frame data, animation refs), `stages.js`, `items.js`, `palettes.js`. Hand-authored, checked by `frame_check.mjs`. |
| Rules | `src/rules/` | Match setup, stock/time/stamina rules, KOs and respawns, sudden death, team attack, handicap. |
| Engine | `src/engine/` | `physics.js` (movement, collision with stage and platforms, ledges), `combat.js` (hitboxes, hurtboxes, priority, knockback, hitstun, DI, shields, grabs), `model.js` (`MODEL`: knockback and hitstun constants, staling, launch rate), `items.js`, `hazards.js`, `ai.js` (`TUNE`, `DIFFICULTY`, CPU brains), `live.js` (60 Hz match loop), `state.js` (whole-match state as plain arrays and numbers so it can be copied fast for rollback). |
| Render | `src/render/` | Stage, backgrounds and parallax, fighter sprites, hit sparks, particles, camera, HUD, replay player. |
| UI | `src/ui/` | Pixel font, title, character select, stage select, rules, results, training panel, settings, controls remap. |
| Audio | `src/audio/` | Web Audio synth for hits (by strength), whiffs, shield, KO blast, crowd, per-stage chiptune loops. |
| Input | `src/input/` | Keyboard and Gamepad API to abstract buttons per player slot, tap/tilt detection, input buffer, remapping. |
| Net | `src/net/` | `peer.js` and lobby copied from Mini2K (relay server, WebRTC, TURN, Online now list). New `rollback.js`. |
| Tools | `tools/` | Standalone build, golden, rules, live, frame, net and rollback checks. |

### Core rules of the codebase

- **Seeded RNG only.** One `rng` per match. No `Math.random`, no clock reads in the engine. Same seed and same inputs give the same match, byte for byte. Needed for replays, golden checks and rollback.
- **Fixed 60 Hz steps, integer frames.** All timing in frames. Positions in fixed-point (1/256 pixel) integers so every computer computes the same result. Rendering interpolates.
- **Whole match state is copyable in under 0.2 ms.** Rollback saves a snapshot every frame and may re-simulate up to 8 frames in one render frame.
- **Event log is the truth.** Hits, KOs, falls, items, Ultimates, parries. Results screen stats come from it.
- **Moves are data.** A move is a list of frames with hitboxes, hurtbox changes, movement, and flags (section 8.1). The engine never has fighter-specific `if` statements except through named special-move scripts.
- **Tuning lives in `MODEL`, `TUNE`, `DIFFICULTY` and each fighter's data file.**
- **Commit after each milestone** and rebuild `dist/` files.

### Units

World units are pixels at 1x (fighters are about 40 to 64 px tall). The base screen is 480 × 270 scaled up by whole numbers (2x = 960 × 540, 4x = 1920 × 1080). Time in frames at 60 per second.

### Match state machine

`CHAR_SELECT → STAGE_SELECT → INTRO (3, 2, 1, GO) → LIVE ⇄ PAUSED → (SUDDEN_DEATH) → GAME! → RESULTS`. A fighter's own states are listed in section 7.6.

## 5. Game modes and menus

### Title and main menu

Pixel title "MINISMASH" with the roster running across the screen. Main menu: **Brawl**, **Online**, **Training**, **Gauntlet**, **Home-Run Box**, **Replays**, **Settings**, **Controls**.

### Brawl flow

1. **Rules screen** (shortcut: last rules remembered): Stock / Time / Stamina, stock count 1 to 9, time 1 to 9 min or infinite, team battle on/off, team attack on/off, items (off / low / medium / high + per-item switches), hazards on/off, launch rate 0.5x to 2.0x, Ultimate meter on/off, Hype Orb on/off, handicap per player (starting percent 0 to 300).
2. **Character select:** 4 player slots (HMN / CPU / off), fighter grid of 21 plus Random, 6 color palettes per fighter, CPU level 1 to 9, team colors when teams are on, name tag entry.
3. **Stage select:** 9 stages plus Random, a Flat toggle (shows the Flat version), and a Hazards toggle.
4. Match.
5. **Results:** placings, KOs, falls, self-destructs, damage dealt and taken, longest combo, biggest launch, Ultimates landed, a title for each player ("Ledge Goblin", "Glass Cannon", "Pacifist"). Buttons: Rematch, Change fighters, Change stage, Save replay, Main menu.

### Other screens

- **Training:** section 22.
- **Settings:** pixel scale, screen shake (off / low / full), hit flash on/off (photosensitivity), music and SFX volume, damage numbers on/off, show input display, frame delay for local play (0 to 2).
- **Controls:** per-player remap, presets, tap-jump on/off, tap-smash on/off, shield-to-dodge timing (section 10).
- **Pause:** Resume, Controls, Quit. In online play pause is disabled after the first 10 seconds unless all players agree.

## 6. Match rules

### Stock (default)

- Each fighter starts with N stocks (default 3). Falling past a blast zone loses one.
- Respawn on a floating platform above the stage center after 60 frames. Invincible for 120 frames or until the first action after leaving the platform; the platform vanishes after 300 frames.
- A fighter with no stocks is out. In team battle, a teammate with 2 or more stocks can **share a stock** by pressing Jump + Shield + Attack while their partner is out.
- Last fighter (or team) with stocks wins.

### Time

- Score = KOs minus falls, minus 1 for each self-destruct. Ties go to sudden death.
- A KO is credited to whoever last hit the fighter within the last 6 seconds before they fell. No credit = self-destruct.

### Stamina

- Each fighter has 150 HP (setting 50 to 300). Hits subtract HP. Knockback still grows as HP drops (uses 150 minus HP as the percent). At 0 HP the fighter is KO'd on the spot. Falling off still KOs.

### Sudden death

All tied fighters start at 300%. After 20 seconds, bombs (Boom Crates) start dropping from above, faster over time. First KO wins.

### Teams and team attack

Red, Blue, Green, Yellow teams. With team attack off, your attacks and projectiles pass through teammates. With it on, teammates take half damage and full knockback.

### Launch rate

Global multiplier on all knockback (0.5x to 2.0x, default 1.0x). Shortens or lengthens matches.

### Damage display

0% to 999%. The number turns from white to yellow (60%), orange (100%), red (150%) and dark red (200%). It shakes on each hit by an amount based on damage.

## 7. Movement and physics

All numbers are starting values. Each fighter overrides them in its data file (section 11.1).

### 7.1 Ground movement

| Action | Input | Behavior |
| --- | --- | --- |
| Walk | Soft direction (Walk modifier held, or light stick tilt) | 0.8 to 1.4 px/frame depending on fighter. Can tilt-attack out of it. |
| Dash | Hard tap of a direction | Initial dash 10 to 14 frames at dash speed. Turning back during the dash = dash dance. |
| Run | Hold direction after the dash | 1.6 to 2.6 px/frame. Run can go into dash attack, jump, shield, grab (dash grab, longer reach, more end lag) or specials. |
| Skid / turnaround | Opposite direction while running | 10 frames of skid, then turn. |
| Crouch | Down | Lowers hurtbox about 30%. Crouch-cancel: hits taken while crouching do 15% less knockback below 60%. |
| Crawl | Down + forward | Only some fighters (Aashrith, Pip). |
| Drop through platform | Down tap on a soft platform | Falls through in 4 frames. |

### 7.2 Air movement

| Action | Details |
| --- | --- |
| Jumpsquat | 3 to 6 frames before leaving the ground (light fighters faster). |
| Full hop / short hop | Hold Jump through jumpsquat = full hop. Release before it ends = short hop (about 45% height). Also: Jump + Attack pressed together always gives a short-hop aerial. |
| Double jump | 1 for most fighters, 2 for Aashrith and Pip. Can change direction. |
| Air drift | Air acceleration and max air speed per fighter. |
| Fast fall | Tap down at or after the peak of a jump. Falls at 1.6x normal max fall speed. Shows a small spark. |
| Wall jump | Tap away from a wall while touching it in the air. 1 per airtime. Fighters with `wallJump: true` only (light and medium fighters). |
| Air dodge | Shield in the air. Neutral: 30 frames, invincible frames 3 to 28. Directional: a short burst in that direction, invincible frames 3 to 18, then 10 frames of free fall at reduced air speed. 1 per airtime. Landing during it = 10 frames landing lag (wavedash-style slide with directional air dodge into the ground, a small advanced trick we keep on purpose). |
| Helpless fall | After most up specials. Can drift but no actions until landing or ledge grab. 20 frames landing lag if it lands. |

### 7.3 Landing

- Normal landing: 4 frames.
- Aerial landing lag: per move (6 to 22 frames). Landing before the hitbox ends uses the move's landing lag. Auto-cancel windows at the start and end of some aerials give 4 frames.
- Hard landing after tumble: 20 frames unless teched (section 8.7).

### 7.4 Stage collision

- **Solid ground and walls** (the main stage). Cannot pass through.
- **Soft platforms** (thin floating platforms). Jump up through, stand on top, drop through with down.
- **Ledges** at both ends of the main stage and some solid platforms.
- **Blast zones**: a rectangle beyond the camera edges per stage. Crossing it = KO. Top blast zone only counts while in tumble (a fighter who simply jumps high doesn't die).

### 7.5 Ledges

- Auto-grab when the fighter's ledge box overlaps the ledge while falling or rising slowly, not in tumble or hitstun. Also grabs from behind on most fighters.
- Ledge hold: invincible for 30 frames on the first grab. The second and third grabs without touching the stage give 15 and 5 frames, then 0 (anti-stall). Grabbing refreshes double jump, air dodge, wall jump and up special.
- **Ledge trump:** grabbing a ledge someone is holding pops them off into the air with 30 frames of reduced control.
- Max ledge hang: 5 seconds, then the fighter lets go automatically.
- Getups (all with brief invincibility): **neutral** (up or forward), **attack** (Attack), **roll** (Shield), **jump** (Jump), and **drop** (down or away). Above 100% the neutral, attack and roll getups get slower by about 30%.

### 7.6 Fighter states

`IDLE, WALK, DASH, RUN, SKID, CROUCH, JUMPSQUAT, AIR, FASTFALL, LAND, ATTACK, SPECIAL, ULTIMATE, SHIELD, SHIELD_STUN, PARRY, ROLL, SPOT_DODGE, AIR_DODGE, GRAB, GRABBED, THROW, THROWN, HITLAG, HITSTUN, TUMBLE, TECH, MISSED_TECH, GETUP, LEDGE, LEDGE_GETUP, HELPLESS, SHIELD_BREAK, DIZZY, ITEM_PICKUP, ITEM_THROW, TAUNT, KO, RESPAWN, ENTRANCE, VICTORY`. Each state lists the actions it can be cancelled into, as data.

## 8. Combat

### 8.1 Moves as data

Every move is described like this (excerpt):

```js
fsmash: {
  frames: 46, chargeFrame: 8, maxChargeFrames: 60,
  hitboxes: [
    { from: 14, to: 17, id: 0, x: 18, y: -20, r: 9, dmg: 16, angle: 38,
      bkb: 30, kbg: 98, hitlag: 1.2, sfx: 'hitHeavy', spark: 'big' },
    { from: 14, to: 17, id: 1, x: 8, y: -20, r: 7, dmg: 13, angle: 40,
      bkb: 28, kbg: 95 }
  ],
  iasa: 40,           // can act after frame 40
  landingLag: null,   // ground move
  armor: null, intangible: null, move: [[10, 1.5], [16, 0]]
}
```

- **Hitbox fields:** frames active, position relative to the fighter (flipped when facing left), radius, damage, launch angle (0 = forward, 90 = up, 361 = "sakurai-style" low angle at low knockback, which we call `AUTO`), base knockback (`bkb`), knockback growth (`kbg`), fixed knockback (`fkb`, optional), hitlag multiplier, element (`normal`, `fire`, `zap`, `splash`, `slip`, `stun`), ground/air only flags, whether it can hit the shield, and shield damage bonus.
- Hitboxes with lower `id` win when two of the same move touch the same target in one frame. A move hits each target once unless the move says `rehit: n`.
- **Hurtboxes** are 2 to 4 capsules per fighter per animation frame, generated from the rig and stored in the fighter file.

### 8.2 Damage and staling

- Damage is added to the target's percent after the hit (max 999%).
- **Stale moves:** the last 9 moves that hit are kept in a queue per fighter. Each copy of the same move in the queue reduces its damage: 8%, 7%, 6%, 5%, 4%, 3%, 2%, 1%, 1% for positions 1 to 9 (up to 37% total). Knockback uses the staled damage. A move that isn't in the queue gets a 5% **fresh bonus**.
- Charged smash attacks deal up to 1.4x damage at full charge (linear with charge frames).

### 8.3 Knockback

Our formula (original, tuned for MiniSmash):

```
P   = target percent after the hit
D   = staled damage of the hit
W   = 200 / (100 + target.weight)          // weight 60 (light) to 130 (heavy), avg 100 → W = 1.0
KB  = (bkb + kbg/100 × (P × (0.10 + 0.012 × D)) × W × 1.3) × launchRate × rage
```

- `fkb` set: `KB = fkb × W × launchRate` (ignores percent; used for jabs, some multi-hits and combo starters).
- **Rage:** the attacker's knockback grows from 1.00x at 35% to 1.08x at 150% of their own percent.
- **Crouch cancel:** 0.85x below 60%.
- **Launch speed** = KB × 0.03 px/frame, decaying by 0.051 px/frame per frame. Gravity still pulls during the launch.
- **Tumble:** KB ≥ 80 puts the target in tumble (can't act until they press something after hitstun; must tech or they hard land).
- **Hitstun frames** = floor(KB × 0.4). Airdodge is locked for 20 extra frames after hitstun ends in tumble launches (prevents instant escape and keeps combos honest).
- **KO targets** (launch rate 1.0, average weight, center stage, no DI) for tuning: average forward smash about 105%, average up smash about 115%, average back aerial about 125%, average forward tilt about 150%, strongest throws about 160%. Ultimates KO at about 50 to 80%.

### 8.4 Hitlag (hit freeze)

- Both attacker and target freeze for `floor((D × 0.45 + 4) × hitlagMult)` frames, max 20. Electric (`zap`) hits ×1.5. Shields freeze for 60% of that.
- During the target's hitlag they can **SDI**: each fresh direction press nudges them 4 px. Lets players wiggle out of multi-hits.
- Camera micro-shake scales with hitlag. Final hit of a stock on the last stock plays a 30-frame zoom and slow-mo (section 19).

### 8.5 Directional Influence (DI)

- The direction held at the end of hitlag rotates the launch angle by up to 18° toward the perpendicular of the launch. Holding along the launch line does nothing; holding perpendicular gives the full 18°.
- CPU levels 5 and up DI to survive. Training mode shows the DI'd trajectory.

### 8.6 Shields, parries, dodges

| Defense | Details |
| --- | --- |
| Shield | Hold Shield on the ground. A bubble that shrinks as it loses health (50 HP, regenerates 0.08/frame when not shielding, drains 0.15/frame while held). Hits deal damage × 1.2 + shield bonus. Shield stun = floor(D × 0.8 + 2) frames. Shield drop 11 frames. Can jump, grab, up special or up smash out of shield (out-of-shield options). |
| Shield tilt | Directions while shielding move the bubble a little to cover gaps. |
| Shield break | Shield at 0 HP: the fighter is launched upward slightly, then **dizzy** for 300 frames minus 1 frame per percent (min 120). Huge punish window. |
| Parry | Release shield within 5 frames of being hit (or tap shield to hit a shield on the first 5 frames). Attacker takes 15 frames of extra end lag, defender gets a white flash and can act at once. Projectiles parried are dropped. A short **parry chime**. |
| Spot dodge | Down while shielding. Invincible frames 3 to 17, 26 total. |
| Roll | Left or right while shielding. Invincible frames 4 to 16, 30 total, moves about 40 px. Gets slower if used repeatedly (staling for dodges, 2 frames per recent use, resets after 2 s). |
| Air dodge | Section 7.2. |

### 8.7 Techs

When a tumbling fighter hits the ground, a wall or a ceiling, pressing Shield in the 11 frames before impact techs:
- Ground tech in place, tech roll left or right (invincible 20 frames).
- Wall tech and ceiling tech (stick to the surface, then pop off). Wall tech + Jump = wall-tech jump.
- Missed tech: bounce, lie down 30 frames, then a getup (stand, roll, getup attack). Lying down too long (3 s) forces a stand-up.
- Teching has a 40-frame lockout after a failed press, so mashing doesn't work.

### 8.8 Grabs and throws

- Grab: Grab key, or Shield + Attack. Standing grab (frame 7), dash grab (frame 9, longer reach), pivot grab (frame 10, longest reach). Grabs beat shields.
- Hold: up to 90 frames + 1 per 1% of the target's percent; the target mashes to escape faster.
- **Pummel:** Attack while holding, 1 to 2% each, slows release.
- **Throws:** forward, back, up, down. Each has its own damage and knockback (throws use the same formula). Down throws are usually combo starters, back throws usually the KO throw.
- Grab release: if the grabber is hit, both are released.

### 8.9 Projectiles and reflectors

- Projectiles are entities with their own hitboxes, speed, gravity, life, and `clank` priority. Two projectiles that collide cancel if their damage is within 8% of each other; otherwise the stronger keeps going with less damage.
- Reflectors (on some down specials) send projectiles back at 1.5x speed and 1.4x damage, owned by the reflector.
- Absorbers heal the user for the projectile's damage.
- Fighters' own projectiles are limited (each fighter file states its max on screen).

### 8.10 Priority and clanking

- Two ground attacks whose hitboxes touch each other cancel ("clank") if their damage is within 9%; both fighters bounce back 12 frames. Bigger hit wins otherwise, at reduced damage.
- Aerials do not clank; both hit (trade).
- Armor: a move with `armor: n` takes hits under n damage without flinching (takes the damage). Super armor ignores knockback entirely (used only in Ultimates and Manav's chest beat).

### 8.11 Self-destruct protection

None. Recovering is the player's job. CPUs below level 3 get a 10% wider ledge grab box.

## 9. Ultimates and the Hype meter

Every fighter has one **Ultimate**: a huge, screen-filling move that can KO at 50 to 80%.

### 9.1 How you get it (default: Hype meter)

- Each fighter has a **Hype meter** under their portrait, 0 to 100.
- It fills from damage dealt (1 point per 1%), damage taken (0.6 per 1%), parries (+8), and ledge getups that avoid a hit (+2). It stays filled after losing a stock.
- At 100 the portrait glows and the fighter sparkles. Press **Special + Attack together** (or the Ultimate key on gamepad) to fire it. Full meter is lost if the fighter is KO'd while holding it for more than 15 seconds (prevents sitting on it forever).
- Meter rate setting: off, slow (0.5x), normal, fast (2x).

### 9.2 Hype Orb (optional item, off by default)

A rolling pixel disco ball drifts across the stage. Hitting it a few times breaks it and gives a full meter at once. Only one can exist at a time.

### 9.3 How Ultimates work

- Three types: **cinematic** (a hit-check then a scripted scene, everyone else paused), **stage-wide** (a big hitbox that sweeps the screen, others can dodge), and **transform** (the fighter powers up for 8 to 12 seconds).
- Fighters hit during a cinematic Ultimate take the listed damage and knockback at the end. Players not caught keep playing.
- All Ultimates have super armor on startup and a brief screen darken + portrait flash. They cannot be parried, but stage-wide ones can be dodged.
- Ultimate damage does not stale and is not stale-queued.

## 10. Controls

### 10.1 Abstract buttons

`LEFT, RIGHT, UP, DOWN, ATTACK, SPECIAL, JUMP, SHIELD, GRAB, SMASH, WALK, TAUNT, ULTIMATE, PAUSE`. Every input source (keyboard half, gamepad, network) produces these per frame, plus a "hard press" flag per direction.

### 10.2 Keyboard, Player 1 (default)

| Key | Button |
| --- | --- |
| W A S D | Up / Left / Down / Right |
| J | Attack |
| K | Special |
| Space | Jump (also W if tap-jump is on; default off on keyboard) |
| L | Shield (in the air = air dodge) |
| ; (semicolon) | Grab |
| I | Smash (direction + I = smash attack, no flick needed; hold to charge) |
| Left Shift | Walk modifier (soft direction: walk and tilts) |
| U | Ultimate (same as J + K together) |
| T | Taunt (cycles 3 taunts with Up/Side/Down) |
| Esc or P | Pause |
| H | Controls panel |
| M | Fullscreen |

How tilts and smashes work on a keyboard:
- Direction + Attack = **tilt** by default (keyboard has no analog stick).
- A **double-tap** of a direction within 8 frames, or a direction pressed on the same frame as Attack (within 3 frames), = **smash attack** when "tap-smash" is on (default on).
- **Smash key (I)** always does a smash in the held direction (or forward if none). Holding it charges.
- Running uses double-tap of a direction (or hold the direction for 10 frames without Walk held = auto-run, setting).

### 10.3 Keyboard, Player 2 (shared keyboard)

Arrow keys move. Numpad 1 Attack, 2 Special, 0 Jump, 3 Shield, 4 Grab, 5 Smash, Right Shift Walk, 6 Ultimate, 7 Taunt, Enter pause. (Without a numpad: `, . / ' ]` row mapping preset.)

### 10.4 Gamepad (standard mapping, any Gamepad API controller)

| Input | Button |
| --- | --- |
| Left stick | Move (light tilt = walk/tilt, flick = dash/smash, threshold settings) |
| Right stick | Smash attacks in that direction (on ground) / aerials in that direction (in air). Setting: "tilts" instead. |
| A / Cross | Attack |
| B / Circle | Special |
| X / Square, Y / Triangle | Jump |
| LB / L1 | Grab |
| RB / R1, LT / L2, RT / R2 | Shield |
| D-pad | Taunts |
| A + B / Cross + Circle, or right-stick click | Ultimate |
| Start | Pause |

Up to 4 gamepads. A pad that is unplugged mid-match pauses the game (local) or hands control to the CPU for that slot after 5 seconds (online, section 21).

### 10.5 Input handling details

- **Input buffer:** 5 frames. A press during the last 5 frames of an action comes out on the first actionable frame.
- **Tap detection:** a direction "hard press" = moved from neutral to full within 2 frames (stick) or a fresh key press (keyboard, unless Walk is held).
- **Jump + Attack on the same frame** = short-hop aerial. **Shield + Attack** = grab. **Attack + Special** = Ultimate (if meter full), else neutral special.
- Remapping per slot, saved in browser storage. A name tag can carry its own control layout.
- Input display (setting) shows each player's buttons under their portrait, useful for Training.

## 11. Fighter design framework

### 11.1 Fighter stats

| Stat | Range | Notes |
| --- | --- | --- |
| Weight | 60 to 130 | Higher = launched less. Average 100. |
| Size | S / M / L / XL | Hurtbox scale and sprite height (40 / 48 / 56 / 64 px). |
| Walk speed | 0.8 to 1.4 px/f | |
| Run speed | 1.6 to 2.6 px/f | |
| Air speed | 0.85 to 1.35 px/f | |
| Air acceleration | 0.04 to 0.10 | |
| Gravity | 0.07 to 0.13 px/f² | |
| Max fall speed | 1.4 to 2.2 px/f | |
| Jumps | 2 or 3 (ground + air) | |
| Jumpsquat | 3 to 6 frames | |
| Wall jump | yes / no | |
| Crawl | yes / no | |

### 11.2 Move slots (every fighter has all of these)

| Slot | Input |
| --- | --- |
| Jab (1-2-3 or rapid) | Attack |
| Forward tilt | Side + Attack |
| Up tilt | Up + Attack |
| Down tilt | Down + Attack |
| Dash attack | Attack while running |
| Forward smash | Side + Smash (chargeable) |
| Up smash | Up + Smash |
| Down smash | Down + Smash |
| Neutral aerial | Attack in air |
| Forward aerial | Toward + Attack in air |
| Back aerial | Away + Attack in air |
| Up aerial | Up + Attack in air |
| Down aerial | Down + Attack in air (many are spikes) |
| Grab, pummel | Grab, Attack while holding |
| Forward / back / up / down throw | Direction while holding |
| Neutral special | Special |
| Side special | Side + Special |
| Up special (recovery) | Up + Special |
| Down special | Down + Special |
| Ultimate | Attack + Special with full meter |
| Getup attack, ledge attack | Automatic slots |
| 3 taunts, entrance, 3 victory poses, idle | Cosmetic |

### 11.3 Archetypes in the roster

| Archetype | Feel | Fighters |
| --- | --- | --- |
| All-rounder | Medium everything, good at all ranges | Ameet, Volta, Vaibhav |
| Rushdown | Fast, light, combo-heavy | Aashrith, Sriram, Pip |
| Zoner | Projectiles, keeps you out | Arnav, Neil, Nimbus, Rohit, Alek |
| Bruiser / heavy | Slow, heavy, kills early | Manav, Captain Dune |
| Grappler | Strong grabs and throws | Coach Brickley |
| Trickster / setup | Puddles, summons, traps | Aayan, Devesh, Saffron, Josh |
| Showman | Big disjointed hitboxes, swagger | Mihir, Chris Z, Ryan |

Each fighter's moveset below lists damage (%) and what the move is for. Frame data (startup, active, end lag) is written in each fighter file and kept within the genre's usual bands: jabs frame 2 to 4, tilts 5 to 9, smashes 10 to 18, aerials 4 to 14, grabs 6 to 10.

## 12. Roster: the friends

All fifteen friend fighters are drawn as chunky, cartoon pixel caricatures. Colors and outfits are placeholders until AR gives notes on how each friend dresses (section 27).

### 12.1 Mihir, "The Showman"

Archetype: showman, medium weight. A dance-floor hype man in a shiny jacket who fights with spins, struts and the hip bump. Big, flashy hitboxes; a bit slow out of moves.

Stats: weight 98, size M, run 2.0, air 1.05, jumps 2, wall jump yes.

| Slot | Move | Dmg | Notes |
| --- | --- | --- | --- |
| Jab | Finger Snap Combo | 2, 2, 5 | Snap, snap, spin-kick finisher. |
| Forward tilt | Strut Kick | 9 | Long-legged runway kick, good spacing. |
| Up tilt | Arm Wave | 7 | Rolling arm wave above the head, anti-air. |
| Down tilt | Floor Sweep | 6 | Breakdance leg sweep, trips at low %. |
| Dash attack | Knee Slide | 10 | Slides on knees with arms out, hits twice. |
| Forward smash | Hip Bump | 17 | Signature move. Wind-up shimmy, then a big sideways hip bump. Huge knockback, sweet spot at the hip. |
| Up smash | Spotlight Pose | 15 | Strikes a pose under a pixel spotlight, the light beam hits upward. |
| Down smash | Split Drop | 14 | Drops into a split, hits both sides. |
| Neutral aerial | Twirl | 9 | Spinning twirl, good out-of-shield. |
| Forward aerial | Air Strut | 11 | Mid-air kick, autocancels on a short hop. |
| Back aerial | Reverse Hip Check | 13 | Hip bump backward in the air. KO move at the edge. |
| Up aerial | Jazz Hands | 8 | Hands sparkle overhead, juggles. |
| Down aerial | Stage Stomp | 12 | Spike on the clean hit. |
| Grab / pummel | Arm Link / Elbow Nudge | 1.5 | |
| Throws | Dance Partner (F) / Dip (B) / Lift (U) / Floor Drop (D) | 8 / 11 / 9 / 6 | Back throw dips the opponent like a ballroom dance, then sends them flying. Down throw combos into up air. |
| Neutral special | Disco Ball | 4 to 12 | Tosses a mini disco ball that hovers 2 seconds and pulses light hitboxes. Max 1. |
| Side special | Moonwalk | 7 | Slides backward while facing forward, then a spin hit. Fakes direction, crosses up. |
| Up special | Spin Lift | 3 × 4 | Spins upward like a top. Recovery, then helpless. |
| Down special | Hype Counter | 1.3x | Strikes a pose. If hit in the first 20 frames, counters with a hip bump at 1.3x the damage taken. |
| **Ultimate** | **Bump Quake** | 40 | Mihir winds up, the music stops, and they do one gigantic hip bump on the floor. A pixel shockwave ripples across the whole stage. Anyone touching the ground or a platform is launched upward. Airborne fighters are safe if they stay in the air. |

Taunts: dance shuffle, finger guns, slow clap. Victory: spotlight pose.

### 12.2 Aayan, "Fizz Master"

Archetype: trickster, medium-light. Fights with shaken fizzy bottles: sprays, slippery puddles and popping corks. Controls space with puddles that make opponents slip.

Stats: weight 92, size M, run 1.9, air 1.1, jumps 2, wall jump yes.

| Slot | Move | Dmg | Notes |
| --- | --- | --- | --- |
| Jab | Bottle Bop | 3, 3, 4 | Two bottle taps, then a fizz burst. |
| Forward tilt | Bottle Swing | 9 | Swings a green bottle. |
| Up tilt | Shake Up | 6 × 2 | Shakes a bottle overhead, two fizz hits. |
| Down tilt | Spill | 5 | Low spray, leaves a small puddle (2 s). |
| Dash attack | Slide Spill | 9 | Slides on their own spill. |
| Forward smash | Fizz Blast | 16 | Uncorks a shaken bottle forward. Long, disjointed spray. More charge = longer spray. |
| Up smash | Geyser | 15 | Bottle pointed up, a fizz geyser shoots up. |
| Down smash | Double Pour | 13 | Pours two bottles to both sides, makes puddles. |
| Neutral aerial | Fizz Spin | 8 | Spinning spray around them. |
| Forward aerial | Bottle Clonk | 12 | Overhead bottle swing, meteor at the tip. |
| Back aerial | Backspray | 11 | Sprays behind and drifts forward a little (helps recovery). |
| Up aerial | Pop Top | 9 | Bottle cap pops up. |
| Down aerial | Fizz Rocket | 10 | Sprays down, slows their fall, hits below. |
| Grab / pummel | Hold / Fizz Spritz | 1.5 | |
| Throws | Shove (F) / Spin Toss (B) / Fizz Launch (U) / Puddle Slam (D) | 8 / 11 / 10 / 7 | Down throw leaves a puddle. |
| Neutral special | Shake and Spray | 2 to 14 | Hold to shake (bottle bubbles), release to spray. Pushes at low charge, launches at full. Can store charge. |
| Side special | Cork Shot | 6 | Fires a cork projectile in an arc. Max 2 on screen. |
| Up special | Fizz Jet | 4 | Shaken bottle used as a jetpack. Aimable. Helpless after. |
| Down special | Slick Puddle | 0 | Drops a big puddle (5 s). Opponents who dash or land on it slip and trip. Max 1 puddle. |
| **Ultimate** | **Grand Cork Cannon** | 35 | Aayan rolls out a giant cartoon bottle, shakes it for a full second (screen rumbles), and the giant cork fires across the stage like a cannonball. Anyone hit by the cork is launched far; the foam wave behind it pushes everyone else off balance. |

Taunts: shakes a bottle and it fizzes over their hand, bows, spins a bottle on one finger. Victory: pops a cork and gets drenched in foam.

### 12.3 Aashrith, "Cube Kid"

Archetype: rushdown, the smallest and lightest fighter. Fast, three jumps, crawls, and fights with a colorful puzzle cube that they twist into new shapes.

Stats: weight 66, size S, run 2.5, air 1.3, jumps 3, wall jump yes, crawl yes.

| Slot | Move | Dmg | Notes |
| --- | --- | --- | --- |
| Jab | Quick Twists | 1 × n, 3 | Rapid cube taps, then a push finisher. |
| Forward tilt | Cube Punch | 7 | Short and fast. |
| Up tilt | Toss Up | 6 | Tosses the cube up and catches it. Combo tool. |
| Down tilt | Ankle Tap | 4 | Frame 4, combos into itself at low %. |
| Dash attack | Tumble Roll | 8 | Rolls into a ball. |
| Forward smash | Corner Strike | 14 | Swings the cube by its corner. |
| Up smash | Stack Up | 13 | Cube stacks into a tall tower that pops up. |
| Down smash | Side Swap | 11 | Twists the cube's halves out to both sides. |
| Neutral aerial | Spin Cube | 7 | |
| Forward aerial | Tri-Twist | 3, 3, 4 | Three quick hits, carries forward. |
| Back aerial | Back Kick | 10 | Their best KO aerial. |
| Up aerial | Flip | 8 | |
| Down aerial | Cube Drop | 9 | Stall-then-fall drop with the cube under them. Spike on clean hit. |
| Grab / pummel | Small Grab / Poke | 1 | |
| Throws | Push (F) / Swing (B) / Pop (U) / Sit (D) | 6 / 9 / 7 / 5 | Weak throws, but down throw combos a lot. |
| Neutral special | Color Match | 3 to 9 | Twists the cube; the face color decides the shot: red (fire burst), blue (slowing ice square), green (bouncing block), yellow (zap). Cycles each use. |
| Side special | Cube Slide | 8 | Throws the cube along the ground like a hockey puck; it bounces back to them. |
| Up special | Stack Jump | 5 | Stacks three cube blocks under themself and jumps off the top. Blocks stay 1 second as tiny platforms. |
| Down special | Scramble | 0 | Spins the cube and teleports a short distance in the held direction. Not helpless. |
| **Ultimate** | **Giant Cube** | 30 to 45 | A giant puzzle cube drops on the stage and traps every fighter it touches inside its squares. Aashrith "solves" it in three twists (each twist hits everyone inside, 10% each), and on the last twist the solved cube bursts and launches everyone out. |

Taunts: speed-solves in 2 seconds, holds cube up proudly, yawns. Victory: solved cube held over their head.

### 12.4 Arnav, "Hoops"

Archetype: zoner. Throws basketballs at every angle, a nod to Mini2K. Strong at range, average up close.

Stats: weight 100, size M, run 2.0, air 1.0, jumps 2, wall jump yes.

| Slot | Move | Dmg | Notes |
| --- | --- | --- | --- |
| Jab | Crossover Jab | 2, 2, 4 | Dribble, crossover, push. |
| Forward tilt | Chest Pass | 8 | Close-range ball push, ball returns. |
| Up tilt | Finger Roll | 7 | |
| Down tilt | Low Dribble | 5 | Ball bounce hits low. |
| Dash attack | Euro Step | 9 | Two-step that dodges through and bumps. |
| Forward smash | Slam Dunk Swing | 17 | Swings the ball down like a dunk in front of them. |
| Up smash | Alley-Oop | 15 | Tosses up and spikes the catch, hits twice. |
| Down smash | Behind-the-Back | 13 | Ball swings around their back, hits both sides. |
| Neutral aerial | Spin Dribble | 8 | Ball orbits them. |
| Forward aerial | Air Pass | 10 | |
| Back aerial | Fadeaway | 12 | Kicks backward while fading away. |
| Up aerial | Tip-In | 9 | |
| Down aerial | Rim Rocker | 12 | Dunks downward, spike. |
| Grab / pummel | Box Out / Ball Bonk | 1.5 | |
| Throws | Outlet Pass (F) / No-Look (B) / Tip-Off (U) / Bounce Pass (D) | 9 / 11 / 9 / 6 | Up throw combos into up air. |
| Neutral special | Jump Shot | 6 to 12 | Shoots a basketball in an arc. Hold to aim higher, tap for a flat pass. Max 3 balls on screen; they bounce on the ground. |
| Side special | Fast Break | 10 | Dribbles forward fast; press Special again to shoot the ball at close range. |
| Up special | Dunk Contest | 12 | Huge leap with a ball. Press down to dunk early (spike). Helpless after. |
| Down special | Ball Rack | 0 | Drops a rack of 3 balls that sit on the floor. They can kick or pick them up; opponents can trip on them. |
| **Ultimate** | **The Big Ball** | 40 | Arnav pulls out a basketball the size of a house and dribbles it once (the stage shakes). Then they shoot it in a slow arc across the stage. It bounces three times, flattening everything on the ground, and launches whoever it hits. |

Taunts: spins ball on finger, mini jump-shot pose, points to their wrist ("too easy"). Victory: swish into an invisible hoop.

### 12.5 Ameet, "Skinny Jacked"

Archetype: all-rounder boxer. Skinny build with oversized arms that flex every time they hit, as a running joke. Fast punches, good combos, a big slam to finish.

Stats: weight 94, size M, run 2.1, air 1.05, jumps 2, wall jump yes.

| Slot | Move | Dmg | Notes |
| --- | --- | --- | --- |
| Jab | 1-2 Combo | 2, 2, then rapid 0.8 × n, 3 | Classic boxing jab, cross, then flurry. |
| Forward tilt | Straight Right | 9 | Can be angled up or down. |
| Up tilt | Uppercut | 8 | Fast anti-air. |
| Down tilt | Body Shot | 6 | Low hook. |
| Dash attack | Shoulder Rush | 10 | |
| Forward smash | Haymaker | 18 | Big windup, arms puff up for a frame, then a huge punch. |
| Up smash | Flex Pop | 15 | Double-bicep flex; the flex pops opponents upward. |
| Down smash | Double Hook | 14 | Hooks left and right. |
| Neutral aerial | Combo Punches | 3 × 3 | |
| Forward aerial | Superman Punch | 12 | |
| Back aerial | Spinning Backfist | 13 | KO aerial. |
| Up aerial | Rising Uppercut | 10 | |
| Down aerial | Hammer Fist | 13 | Spike on clean hit. |
| Grab / pummel | Clinch / Knee | 2 | |
| Throws | Push Off (F) / Suplex (B) / Press (U) / Bench Slam (D) | 8 / 12 / 10 / 7 | Up throw is a bench-press toss. |
| Neutral special | Charge Punch | 6 to 26 | Hold to charge (arm gets bigger), release to punch. Can store charge. Full charge KOs about 100%. |
| Side special | Lunge Jab | 9 | Steps in fast with a jab. Recovers horizontally. |
| Up special | Rising Haymaker | 12 | Spinning uppercut upward, helpless after. |
| Down special | Pump Up | 0 | Does a quick set of curls. For 8 seconds their next 3 attacks do 1.2x. Can be hit out of it. |
| **Ultimate** | **Mega Slam** | 50 | Ameet bulks up to triple size, leaps off-screen, and comes down in a giant body slam on the nearest opponent's spot. Anyone in the landing zone is caught, slammed into the floor and bounced off-screen. A big crater stays for a second. |

Taunts: flexes (arms comically huge for a moment), shadow-boxes, checks their tiny bicep. Victory: flex pose with pixel sparkles.

### 12.6 Manav, "Mountain"

Archetype: heavy bruiser. A huge ape-style brawler (original design: shaggy fur, sweatband, giant fists). Slow, heavy, launches early, strong carry throws.

Stats: weight 128, size XL, run 1.8, air 0.95, jumps 2, wall jump no.

| Slot | Move | Dmg | Notes |
| --- | --- | --- | --- |
| Jab | Big Paws | 4, 6 | Two heavy slaps. |
| Forward tilt | Long Swat | 11 | Huge reach. |
| Up tilt | Overhead Clap | 10 | Claps above head. |
| Down tilt | Knuckle Drag | 7 | Trips. |
| Dash attack | Rolling Charge | 13 | Rolls forward like a boulder. |
| Forward smash | Double Fist | 22 | Clasps fists and swings. Slow, kills very early. |
| Up smash | Fist Fountain | 18 | Both fists up. |
| Down smash | Ground Pound | 17 | Slams both fists into the floor, hits both sides. |
| Neutral aerial | Belly Flop | 11 | |
| Forward aerial | Big Swing | 16 | Meteor at the fist on the clean hit. |
| Back aerial | Backhand | 13 | Fast for a heavy, their best aerial. |
| Up aerial | Head Butt Up | 12 | |
| Down aerial | Stomp | 15 | Spike. |
| Grab / pummel | Bear Hug / Squeeze | 3 | |
| Throws | Carry (F) / Hurl (B) / Toss Up (U) / Floor Slam (D) | 11 / 13 / 10 / 8 | Forward throw lets them **carry** the opponent on their shoulders, walk and jump, then throw in any direction (carry throw). |
| Neutral special | Chest Beat Punch | 10 to 28 | Beats their chest to charge (2 hits of armor while charging), releases a giant punch. Can store charge. |
| Side special | Log Swing | 14 | Pulls out a big log and swings it. Buries grounded opponents at low % (they're stuck in the floor for a moment). |
| Up special | Whirlwind | 3 × 5 | Spins with arms out, rises slowly, good horizontal reach. Not helpless but slow. |
| Down special | Earthquake Slap | 6 × 3 | Slaps the ground repeatedly; hits grounded fighters nearby and pops them up. |
| **Ultimate** | **Jungle Stampede** | 45 | Manav beats their chest, roars, and a stampede of giant pixel animals (rhinos, elephants, buffalo) charges across the stage from their side. Manav rides on top of the lead rhino. Everyone hit by the herd is trampled and launched. |

Taunts: chest beat (with armor on the first frames, a bait), scratches head, flexes. Victory: roars on a rock.

### 12.7 Sriram, "Rambunctious"

Archetype: rushdown chaos. Can't stand still, bouncing off walls and people. Hits come in bursts. Fun to play, hard to pin down.

Stats: weight 85, size M, run 2.4, air 1.25, jumps 2, wall jump yes (and can wall-cling).

| Slot | Move | Dmg | Notes |
| --- | --- | --- | --- |
| Jab | Flail | 1 × n, 3 | Arms windmill, then a push. |
| Forward tilt | Cartwheel Kick | 8 | Moves them forward a bit. |
| Up tilt | Handstand Kick | 7 | |
| Down tilt | Scramble Kick | 5 | |
| Dash attack | Belly Slide | 9 | Slides on their belly like on a waterslide. |
| Forward smash | Flying Elbow | 15 | Leaps forward with an elbow. Moves a lot. |
| Up smash | Pogo Pop | 14 | Bounces on their head, hits upward. |
| Down smash | Breakdance Tornado | 3 × 4 | Multi-hit spin on their back. |
| Neutral aerial | Starfish | 9 | Spreads arms and legs. |
| Forward aerial | Drop Kick | 11 | |
| Back aerial | Mule Kick | 12 | |
| Up aerial | Bicycle | 3 × 3 | |
| Down aerial | Cannonball | 11 | Tucks and drops; bounces off whoever they hit. |
| Grab / pummel | Tackle Hug / Noogie | 1.5 | |
| Throws | Piggyback Spin (F) / Wrestling Roll (B) / Bounce (U) / Pile-On (D) | 9 / 10 / 8 / 6 | |
| Neutral special | Pinball | 7 | Curls up and launches in a straight line, bouncing off walls, platforms and fighters (up to 4 bounces). |
| Side special | Leapfrog | 6 | Vaults over an opponent, kicking them on the way down. Crosses up shields. |
| Up special | Trampoline Bounce | 8 | Bounces upward off nothing. Can do it twice before helpless. |
| Down special | Tantrum | 2 × n | Hammers the floor in a tantrum. Gains speed buff for 5 s after. |
| **Ultimate** | **Rambunctious Rampage** | 3 × 15 | Sriram goes into overdrive and becomes a glowing pixel pinball for 8 seconds, ricocheting around the whole screen at high speed. Sriram hits everyone they pass through (3% each, last hit launches). The player steers by holding directions. |

Taunts: hops in place, spins, does a goofy dance. Victory: running laps around the screen.

### 12.8 Devesh, "Tag Team"

Archetype: setup / summoner. Fights alongside their ally **Ren**, who runs in on command. Devesh is average alone and strong when Ren is out.

Stats: weight 97, size M, run 2.0, air 1.05, jumps 2, wall jump yes.

Ren: a separate sprite (sporty, ponytail, sneakers), not controllable, not hittable while charging in, and limited to 1 on screen. Ren never gets thrown or used as a projectile; Ren always runs in on foot.

| Slot | Move | Dmg | Notes |
| --- | --- | --- | --- |
| Jab | Quick Combo | 2, 3, 4 | |
| Forward tilt | Step Kick | 9 | |
| Up tilt | High Kick | 7 | |
| Down tilt | Low Sweep | 6 | |
| Dash attack | Baseball Slide | 9 | |
| Forward smash | Two-Hand Shove | 16 | |
| Up smash | Hand Spring | 14 | |
| Down smash | Spin Sweep | 12 | |
| Neutral aerial | Spin Kick | 8 | Simple spinning kick, lingers. |
| Forward aerial | Axe Kick | 12 | Meteor on clean hit. |
| Back aerial | Back Kick | 12 | |
| Up aerial | Flip Kick | 9 | |
| Down aerial | Double Stomp | 11 | |
| Grab / pummel | Wrist Lock / Knee | 1.5 | |
| Throws | Hand-Off (F) / Hip Toss (B) / Launch Pad (U) / Floor Pin (D) | 8 / 11 / 9 / 6 | During forward throw Ren runs in and kicks the opponent away (Ren is never thrown). |
| Neutral special | Call Ren | 9 | Ren sprints in from off-screen and shoulder-charges straight across the stage. 8-second cooldown (shown under their portrait). |
| Side special | Ren Dash | 11 | Devesh points; Ren runs in toward that side and does a sliding kick. Shares Ren's cooldown. |
| Up special | Boost Off | 6 | Ren appears under them and boosts them upward with clasped hands. Not helpless if Ren is ready; helpless if on cooldown (smaller jump). |
| Down special | Ren Guard | 0 | Ren stands in front of them for 1.5 seconds and blocks one hit, counter-kicking. Shares cooldown. |
| **Ultimate** | **Ren's Rush** | 45 | Devesh and Ren pose back to back, then charge in together. If the charge connects, a tag-team combo plays: Ren's sliding kick, Devesh's uppercut, Ren's spinning kick, and a double-team finisher that launches the opponent off the screen. |

Taunts: high five with Ren (Ren appears for a moment), phone check, thumbs up. Victory: Devesh and Ren fist bump.

### 12.9 Neil, "Random"

Archetype: zoner / chaos. Throws whatever is in their backpack, and nobody, including Neil, knows what comes out next.

Stats: weight 96, size M, run 1.9, air 1.0, jumps 2, wall jump no.

**The backpack table** (used by neutral special and some other moves). Rolled with the match RNG so online stays in sync.

| Roll | Object | Dmg | Effect |
| --- | --- | --- | --- |
| 25% | Rubber duck | 4 | Squeaks, light push. |
| 20% | Slipper | 6 | Flat, fast, straight line. |
| 15% | Pizza slice | 5 | Sticks to the opponent, they move slower for 2 s. |
| 12% | Old phone | 8 | Heavy arc. |
| 10% | Water balloon | 7 | Splash area. |
| 8% | Garden gnome | 12 | Big hit, slow. |
| 6% | Bowling ball | 15 | Rolls along the ground, buries. |
| 3% | Kitchen sink | 18 | Strong launch. |
| 1% | Anvil | 30 | Falls from above the target. KO move. |

| Slot | Move | Dmg | Notes |
| --- | --- | --- | --- |
| Jab | Backpack Bop | 3, 4 | |
| Forward tilt | Umbrella Poke | 9 | Pulls a random umbrella out. |
| Up tilt | Hat Toss | 6 | |
| Down tilt | Skateboard Kick | 6 | |
| Dash attack | Trip | 8 | Trips and falls into the opponent. |
| Forward smash | Frying Pan | 16 | Pulls a random heavy object: pan, guitar or traffic cone (same hitbox, different look and sound). |
| Up smash | Lamp Shade | 14 | |
| Down smash | Backpack Spin | 12 | |
| Neutral aerial | Junk Orbit | 8 | Objects orbit them. |
| Forward aerial | Racket Swing | 11 | |
| Back aerial | Plunger | 12 | Plunger sticks for a moment then pops. |
| Up aerial | Pillow | 7 | |
| Down aerial | Bucket Drop | 11 | Drops a bucket; spike on clean hit. |
| Grab / pummel | Grab / Bonk with a loaf of bread | 1.5 | |
| Throws | Toss (F) / Bin (B) / Balloon (U) / Sit On It (D) | 8 / 11 / 10 / 6 | Up throw ties a balloon to them and it floats them up. |
| Neutral special | Backpack Toss | table | Throws a random object from the table. |
| Side special | Lucky Dip | 0 to 20 | Spins a pixel wheel above their head (1 to 6). The number decides strength and element of a forward swing. |
| Up special | Umbrella Float | 5 | Shoots up with a random umbrella, can float down slowly. |
| Down special | Junk Pile | 0 | Drops a pile of junk that blocks projectiles for 3 s. |
| **Ultimate** | **Garage Sale** | 3 to 30 each | Neil flips their backpack upside down and a storm of random objects rains over the whole stage for 6 seconds (rolled from the table, with the anvil chance raised to 5%). |

Taunts: digs in backpack and finds a sandwich, shrugs, reads a tiny book. Victory: sitting on a pile of junk.

### 12.10 Chris Z, "Spike"

Archetype: showman / aerial. A volleyball player who lives in the air: great jumps, strong spikes, a volleyball as their projectile.

Stats: weight 99, size M (tall), run 1.9, air 1.15, jumps 2, wall jump yes, jumpsquat 3 (fast).

| Slot | Move | Dmg | Notes |
| --- | --- | --- | --- |
| Jab | Bump, Set | 3, 4 | Two forearm bumps. |
| Forward tilt | Dig | 8 | Diving forearm dig. |
| Up tilt | Set | 7 | Pops opponents up for juggles. |
| Down tilt | Pancake | 5 | Low flat-hand slide. |
| Dash attack | Dive | 10 | Full-length dive. |
| Forward smash | Serve | 17 | Tosses the ball and hits a jump-serve forward (the ball travels a short distance). |
| Up smash | Block | 15 | Jumps with both arms up like a net block. |
| Down smash | Double Dig | 12 | |
| Neutral aerial | Spin | 8 | |
| Forward aerial | Tip | 10 | |
| Back aerial | Back Row Attack | 13 | |
| Up aerial | Overhead | 9 | |
| Down aerial | Spike | 14 | The strongest spike in the game on the clean hit. |
| Grab / pummel | Catch / Ball Bonk | 1.5 | |
| Throws | Serve (F) / Back Set (B) / Toss (U) / Ground Spike (D) | 9 / 11 / 9 / 7 | Up throw is a set to themself, links into up air. |
| Neutral special | Volleyball | 7 | Serves a volleyball forward in an arc. If they jump and hit their own ball again (any aerial), it becomes a spike projectile (14%). Max 1 ball. |
| Side special | Approach | 9 | Three-step approach run and a forward spike-jump. |
| Up special | Skyball Jump | 10 | Huge vertical jump with an arm swing; helpless after. |
| Down special | Block Wall | 0 | Raises arms: reflects projectiles for 12 frames. |
| **Ultimate** | **Mega Spike** | 45 | A giant volleyball drops in, Chris Z leaps to the top of the screen, and spikes it into the stage. The ball slams down where Chris Z aims (moving crosshair for 1 s), with a shockwave. Anyone hit is spiked straight down; off-stage = instant KO, on stage = buried, then launched. |

Taunts: spins ball on finger, ready stance, high-fives the air. Victory: jump spike with a pixel crowd cheering.

### 12.11 Rohit, "The Compiler"

Archetype: zoner / setup, medium. A coder who fights by typing: every attack is a keystroke, a code block or a runaway program. Projectiles are made of glowing pixel code, and the big finish is hurling a whole supercomputer.

Stats: weight 92, size M, run 1.9, air 1.0, jumps 2, wall jump yes.

| Slot | Move | Dmg | Notes |
| --- | --- | --- | --- |
| Jab | Keystrokes | 2, 2, 4 | Type, type, then a hard **Enter** key slam. |
| Forward tilt | Laptop Slam | 9 | Swings a laptop shut like a clamshell. |
| Up tilt | Monitor Pop | 7 | Holds a tiny monitor overhead, a static burst hits above. |
| Down tilt | Cable Trip | 5 | Whips a USB cable along the floor, trips at low %. |
| Dash attack | Rage Quit Rush | 10 | Slams the laptop lid and shoulder-charges forward. |
| Forward smash | Compile Strike | 17 | Types a line of code (the charge), then fires a huge glowing `{ }` block forward. More charge = more lines of code = bigger block. |
| Up smash | Stack Overflow | 15 | A tower of code lines erupts upward and spills over the top. Hits twice. |
| Down smash | Reboot Pulse | 13 | Hits the power button, a circular shockwave pulses out on both sides. |
| Neutral aerial | Scroll Spin | 8 | Spins with a scrolling wall of code around them. |
| Forward aerial | Alt-Tab Kick | 11 | Snap kick, a blur of windows flicks past. |
| Back aerial | Backspace | 13 | Rewinds a swing: a backward kick that erases pixels off the target. KO aerial. |
| Up aerial | Tab Pop | 9 | A browser tab pops up from their head. |
| Down aerial | Delete Key | 12 | Stomps down with a giant **DEL** key. Spike on the clean hit. |
| Grab / pummel | Cable Tether / Keyboard Whack | 1.5 | |
| Throws | Upload (F) / Download (B) / Refresh (U) / Recycle Bin (D) | 8 / 11 / 9 / 6 | Back throw turns the opponent into a progress bar, then flings them out at 100%. Down throw drops them in a bin. |
| Neutral special | Code Block | 4 to 12 | Hold to type more code (the block grows), release to fire a `{ }` projectile in an arc. Max 2 on screen. |
| Side special | Infinite Loop | 3 × n | Throws a glowing ring of code that loops around and returns like a boomerang. Hits on the way out and back. |
| Up special | Cloud Upload | 6 | Rides a column of data bits upward. Helpless after. |
| Down special | Firewall | 0 | A flaming wall of pixels. Reflects projectiles for 20 frames (1.5x speed, 1.4x damage). |
| **Ultimate** | **Supercomputer Throw** | 50 | Rohit's screen fills with error windows, then a refrigerator-sized supercomputer tower drops in. They hoist it over their head (cables swinging, status lights flashing), and **throw** it across the stage. Anything it touches is carried along and crushed into the far wall, where the supercomputer detonates into a **blue-screen** shockwave and a storm of error popups. |

Taunts: furious typing, "it works on my machine" shrug, sips an energy drink. Victory: a green "BUILD PASSED" banner.

**Animation direction:** typing moves use a fast keyboard-clatter loop with a smear on the Enter slam. Code projectiles leave a trail of tiny pixel glyphs that fade out. Every Rohit hit adds a flash of scrolling code on the spark. Ultimate: the music cuts to a boot-up beep, the camera pulls back as the supercomputer drops (shake), the throw has a long anticipation lean and a heavy follow-through, and the blue-screen impact freezes the frame for 6 frames before it bursts.

### 12.12 Josh, "Crab Cartographer"

Archetype: trickster / zoner, medium-light. Fights with a bucket of crabs and a pixel map. The crabs scuttle, pinch and get launched; the map marks you, and then a giant pin finds you wherever you are.

Stats: weight 90, size M, run 2.0, air 1.1, jumps 2, wall jump yes.

| Slot | Move | Dmg | Notes |
| --- | --- | --- | --- |
| Jab | Pincer Pokes | 2, 2, 4 | Two crab pinches, then a snap that flings the crab. |
| Forward tilt | Crab Toss | 8 | Underhand toss of a crab that skids along the floor in front of them. |
| Up tilt | Claw Up | 7 | Holds a crab overhead, claws snap upward. |
| Down tilt | Scuttle | 5 | A crab scuttles low across the floor and nips. |
| Dash attack | Sand Slide | 9 | Slides in on their back with a crab on their chest, kicks up sand. |
| Forward smash | Crab Cannon | 16 | Winds up and hurls a giant king crab forward. It spins, hits twice, and pinches at the end. |
| Up smash | Crab Fountain | 14 | Tosses a bucket of crabs upward; they rain down and hit again on the way down. |
| Down smash | Pincer Ring | 13 | A ring of crabs spins out around both sides. |
| Neutral aerial | Crab Spin | 8 | A crab on each hand, spinning like a propeller. |
| Forward aerial | Claw Swipe | 11 | Snapping claw in front, a good edge-guard. |
| Back aerial | Back Pinch | 12 | A crab clamped on their back pinches whoever is behind. KO aerial. |
| Up aerial | Shell Pop | 9 | A crab shell flips overhead. |
| Down aerial | Crab Stomp | 11 | Lands on a crab like a skateboard. Spike on the clean hit. |
| Grab / pummel | Hold / Pinch | 1.5 | A crab pinches the held opponent. |
| Throws | Toss (F) / Sidewalk Crab (B) / Crab Basket (U) / Pile of Crabs (D) | 8 / 11 / 9 / 7 | Down throw leaves a small crab pile that trips. |
| Neutral special | Crab Throw | 5 to 10 | Throws a crab that scuttles along the floor and climbs walls and ledges. Hold to throw it farther. Max 3 crabs on screen. |
| Side special | Geo Ping | 6 | Fires a radar ring. Anyone hit is **pinned** (a bouncing red map pin over their head) for 5 s. |
| Up special | Crab Launcher | 4 | Stands on a giant crab that springs them skyward. Helpless after. |
| Down special | Pin Drop | 14 | A crosshair sweeps to the nearest opponent (or a pinned one, with priority and +20% damage). After 40 frames a giant map pin falls onto that spot. Spike on the clean hit. |
| **Ultimate** | **Locked On** | 45 | Josh opens his map and the camera zooms out to a spinning globe. Every opponent gets a pin and a "LOCATION FOUND" tag, a satellite beam lines up over each, and a giant red map pin crashes down on every pinned fighter (a wave of crabs scuttles in behind it). Anyone caught is slammed into the ground and launched out at the end. Dodge window: the pin takes 1.5 seconds to land, so staying mobile helps. |

Taunts: counts crabs in a bucket, unfolds a map upside down, taps a compass. Victory: plants a flag pin on the podium with a crab saluting.

**Animation direction:** crabs are tiny pixel sprites with their own idle scuttle, so every crab move has a lively little character. Throws have a bouncy squash-and-stretch on the crab. Geo Ping is a green radar sweep with a "blip" tick, then the pin icon bounces over the target. Pin Drop and Locked On show a shrinking crosshair on the ground, a streak of light from above, and a heavy 8-frame freeze when the pin lands, followed by a ring of dust and flying crabs.

### 12.13 Alek, "Honor Roll"

Archetype: zoner / heavy-ish all-rounder, medium. A straight-A student with a backpack stuffed with oversized textbooks. Every textbook is a different subject with a different property. The longer they study, the harder they hit.

Stats: weight 102, size M, run 1.8, air 0.95, jumps 2, wall jump no.

| Slot | Move | Dmg | Notes |
| --- | --- | --- | --- |
| Jab | Page Turner | 2, 2, 4 | Two flaps with an open book, then a slam shut. |
| Forward tilt | Hardcover | 9 | Swings a thick hardcover. Good reach. |
| Up tilt | Study Toss | 7 | Tosses a book up and catches it. Anti-air. |
| Down tilt | Backpack Trip | 5 | Swings the backpack low. |
| Dash attack | Late Bell Dash | 9 | Sprints with the backpack bouncing, bumps with it. |
| Forward smash | Encyclopedia Slam | 17 | Raises a huge encyclopedia over their head and slams it forward. A cloud of dust and pages flies out. |
| Up smash | Book Tower | 15 | A stack of books grows upward under their hands, topped with a dictionary. Hits twice. |
| Down smash | Pop Quiz | 13 | Slaps a stack of papers down on both sides. Pages flutter after. |
| Neutral aerial | Page Flutter | 8 | An open book spins around them, pages flapping. |
| Forward aerial | Spine Strike | 11 | Hits with the corner of a book. |
| Back aerial | Heavy Reader | 13 | Swings the backpack behind them. KO aerial. |
| Up aerial | Bookmark Flick | 9 | Flicks a bookmark upward. |
| Down aerial | Textbook Drop | 12 | Drops a giant textbook straight down. Spike on the clean hit. |
| Grab / pummel | Headlock / Pencil Poke | 1.5 | |
| Throws | Hand-In (F) / Overdue (B) / Reading List (U) / Drop the Class (D) | 8 / 11 / 10 / 6 | Up throw stacks books under the opponent and launches them with a book fountain. |
| Neutral special | Textbook Throw | 6 to 14 | Throws a textbook. Hold to flip through the **subjects**: Math (fast, straight), Science (small zap burst on hit), History (slow, heavy, big launch) and English (boomerang, returns). Max 2 on screen. |
| Side special | Sharp Pencil | 7 | Hurls a sharpened pencil in a flat line. Sticks into walls for a moment. |
| Up special | Page Glide | 5 | Opens a big book like wings and flaps upward, then glides. Not helpless but slow. |
| Down special | Study Break | 0 | Reads for a moment. Each use adds one **Knowledge** star (max 3): textbook attacks hit 10% harder per star for 15 s. Can be hit out of it. |
| **Ultimate** | **Knowledge Attack** | 45 | Alek opens a book the size of a door and everything stops. Equations, maps and words stream out of the pages as a swirling pixel storm and strike every opponent in range. The whole library rains down, ending with a giant glowing **A+** stamp that slams on the opponent and blasts them away. If Alek has 3 Knowledge stars, the storm lasts longer and the stamp hits harder (up to 55). |

Taunts: adjusts glasses, flips a page confidently, taps a pencil on their chin. Victory: holds up a perfect test with sparkles.

**Animation direction:** every textbook has a different cover color so subjects read at a glance, and books flap open and shut on launch and catch. Hits shed loose pages that float down. The encyclopedia slam has a long anticipation, a screen shake and a puff of paper. Knowledge Attack builds from a glowing page, to a ring of orbiting symbols, to the A+ stamp, which lands with a 10-frame freeze and a red-ink burst.

### 12.14 Ryan, "Match Point"

Archetype: showman / all-rounder, medium (tall). A tennis player with great footwork, serves and tosses. Attacks come in clean, precise lines and ball placement; the serve can be timed for a speed boost. The Ultimate is the biggest slam in the game.

Stats: weight 96, size M (tall), run 2.1, air 1.05, jumps 2, wall jump yes, jumpsquat 3 (fast).

| Slot | Move | Dmg | Notes |
| --- | --- | --- | --- |
| Jab | Racket Taps | 2, 2, 4 | Two quick taps, then a forehand drive. |
| Forward tilt | Forehand | 9 | Clean forehand swing with long reach. |
| Up tilt | Overhead Pop | 7 | Pops the ball up with the racket, then hits it. Anti-air. |
| Down tilt | Low Slice | 5 | A sliding low slice. |
| Dash attack | Net Rush | 9 | Sprints to the net and shoulder-bumps. |
| Forward smash | Serve Smash | 17 | Tosses a ball, hits a big serve forward. The ball travels a short distance. More charge = longer toss and bigger serve. |
| Up smash | Lob | 15 | A huge upward lob swing with a vertical ball trail. |
| Down smash | Double Sweep | 13 | Two rackets-wide sweeps on the ground. |
| Neutral aerial | Racket Spin | 8 | Spins the racket in an overhead circle. |
| Forward aerial | Volley | 10 | A quick volley in front, good for approaches. |
| Back aerial | Backhand | 13 | Powerful backhand behind them. KO aerial. |
| Up aerial | Smash Overhead | 9 | Overhead swing straight up. |
| Down aerial | Drop Shot | 12 | A soft-looking drop shot that spikes the ball downward. |
| Grab / pummel | Net Grab / Ball Bonk | 1.5 | |
| Throws | Cross-Court (F) / Backhand Flick (B) / Lob (U) / Net Cord Slam (D) | 8 / 11 / 9 / 6 | Up throw lobs them, then Ryan smashes them with an overhead. |
| Neutral special | Serve | 5 to 11 | Tosses a ball up (it hangs). Press Special again to hit it. Time it at the top of the toss for a **perfect serve** (+40% speed and damage, "ace" sparkle). Max 1 ball. |
| Side special | Ground Stroke | 8 | A powerful forehand sending a fast ball low along the ground. It bounces once and keeps going. |
| Up special | Lob Jump | 8 | Tosses the ball up and leaps to smash it, rising fast. Helpless after. |
| Down special | Return Stance | 0 | A ready stance with the racket forward: reflects projectiles for 14 frames (1.5x speed, 1.4x damage). |
| **Ultimate** | **TENNIS SLAM** | 50 | The lights dim and a crowd roars. Ryan tosses a giant glowing tennis ball far into the air, **leaps** to the top of the screen and slams a huge overhead onto the court. The ball crashes down in a streak of light, and the court lines ripple outward as a massive shockwave. Everyone hit is blasted off-stage, and the scoreboard flashes **GAME, SET, MATCH**. |

Taunts: bounces the ball and spins the racket, fixes their headband, points the racket at the crowd. Victory: raises a trophy while the pixel crowd cheers.

**Animation direction:** Ryan's moves use a smooth wind-up, with a smear arc that traces the racket and a fuzzy yellow spark when the ball hits strings. The serve has a clear toss with a hang frame, then a sharp crack on the hit. TENNIS SLAM: the toss slows the screen to 50% for the ball's rise, Ryan jumps with a 1-frame silhouette flash, the slam has a huge pixel-arc streak and a 12-frame freeze at impact, then the court lines glow and ripple across the whole stage before the knockback.

### 12.15 Vaibhav, "Striker"

Archetype: all-rounder, medium. A soccer player who fights with his feet. Quick and balanced, great at aerial kicks and ball control, with a ball he can dribble, trap and blast. His Ultimate is a giant, stage-clearing kick.

Stats: weight 100, size M, run 2.2, air 1.05, jumps 2, wall jump yes.

| Slot | Move | Dmg | Notes |
| --- | --- | --- | --- |
| Jab | Toe Taps | 2, 2, 4 | Two quick taps and a push kick. |
| Forward tilt | Instep Kick | 9 | Clean, long forward kick. |
| Up tilt | Header | 7 | Heads the ball up and hits above. |
| Down tilt | Slide Poke | 5 | A low poke with the toe. |
| Dash attack | Slide Tackle | 10 | A full-length slide tackle. |
| Forward smash | Power Shot | 17 | A big wind-up and a thunderous shot. A ball flies a short distance forward and leaves a streak. Charge adds range. |
| Up smash | Bicycle Kick | 15 | An overhead bicycle kick that sweeps upward in an arc. |
| Down smash | Heel Flick | 13 | Flicks both heels out, one on each side. |
| Neutral aerial | Ball Spin | 8 | A spinning kick with a ball orbiting them. |
| Forward aerial | Volley Kick | 11 | A diagonal volley. |
| Back aerial | Rabona | 13 | Crosses a leg behind the standing leg. KO aerial. |
| Up aerial | Flick Header | 9 | A flick overhead. |
| Down aerial | Stud Stomp | 12 | A downward stomp. Spike on the clean hit. |
| Grab / pummel | Shirt Pull / Elbow | 1.5 | |
| Throws | Throw-In (F) / Backheel (B) / Header Flick (U) / Dribble Pin (D) | 8 / 11 / 10 / 6 | Forward throw is a two-hand throw-in over the head. Up throw heads them upward. |
| Neutral special | Free Kick | 6 to 13 | Hold to line up and charge a curling shot, release to kick. Can store charge. Max 1 ball. |
| Side special | Dribble Rush | 9 | Dribbles a ball forward fast; press Special again to shoot it. |
| Up special | Header Leap | 8 | A huge leap ending in a header. Helpless after. |
| Down special | Ball Trap | 0 | Traps a projectile or the ball under their foot. Press Special to kick it back (stored shot). Absorbs the projectile's damage as heal. |
| **Ultimate** | **Golazo** | 45 | The crowd noise swells. Vaibhav sets a giant ball down and winds up a **huge soccer kick**: the whole screen shakes, the ball becomes a blazing comet and a shockwave pushes everyone back. Anyone hit is launched far; anyone near the edge is knocked toward the blast zone. A goal horn blares as the ball flies off. |

Taunts: juggles the ball, celebration slide on the knees, points to the sky. Victory: shirt-over-head celebration with the crowd cheering.

**Animation direction:** all kicks have a bright foot-smear arc, a little grass puff and a snappy ball bounce. Power Shot and Golazo use an exaggerated wind-up (a long back-swing, a single held frame, then a fast release with a motion-blur trail behind the ball). Golazo shows speed lines, a 10-frame impact freeze, a screen-wide shockwave ring that visibly pushes fighters backward, and fighters are launched along the shockwave direction.

## 13. Roster: original fighters

Six original fighters fill the roster to 21. They cover archetypes the friends don't (pure grappler, heavy zoner, tiny robot) and keep the select screen varied.

### 13.1 Volta, "The Courier"

All-rounder. An electric bike courier on light-up rollerblades who delivers zaps. Weight 95, size M, run 2.3, air 1.1, jumps 2, wall jump yes.

| Slot | Move | Dmg | Notes |
| --- | --- | --- | --- |
| Jab | Zap Jabs | 2, 2, 4 | Last hit `zap`. |
| Forward tilt | Skate Kick | 9 | |
| Up tilt | Antenna Arc | 7 | |
| Down tilt | Low Spark | 5 | |
| Dash attack | Grind | 10 | Grinds on her skates. |
| Forward smash | Parcel Punt | 16 | Kicks a parcel; `zap`. |
| Up smash | Voltage Fountain | 15 | |
| Down smash | Skate Spin | 13 | |
| Aerials (N / F / B / U / D) | Spark Spin / Bolt Kick / Back Heel / Coil / Plug Drop | 8 / 11 / 12 / 9 / 12 | Down air is a spike. |
| Throws (F / B / U / D) | Deliver / Return to Sender / Air Mail / Grounded | 8 / 11 / 10 / 6 | Grounded (down throw) stuns 10 frames with `zap`. |
| Neutral special | Parcel Toss | 6 | Throws a parcel; detonates with a zap if hit again. |
| Side special | Express Lane | 10 | Rolls forward on a line of light. |
| Up special | Zip Line | 8 | Fires a cable diagonally and zips along it; also a tether that grabs ledges. |
| Down special | Static Charge | 0 | Stores charge; next attack gains `zap` and +30% damage. |
| **Ultimate** | **Rush Hour** | 40 | Volta becomes a beam of light and dashes across the screen 6 times in a "delivery route," hitting everyone in the path. |

### 13.2 Captain Dune, "The Sand Pirate"

Heavy zoner. A desert pirate with an anchor and a sand cannon. Weight 120, size L, run 1.7, air 0.9, jumps 2, wall jump no.

| Slot | Move | Dmg | Notes |
| --- | --- | --- | --- |
| Jab | Anchor Bash | 4, 7 | |
| Forward tilt | Anchor Poke | 12 | Long reach. |
| Up tilt | Hat Swat | 9 | |
| Down tilt | Chain Sweep | 8 | |
| Dash attack | Shoulder Charge | 12 | |
| Forward smash | Anchor Drop | 21 | Swings the anchor down in front. Buries at low %. |
| Up smash | Mast Swing | 17 | |
| Down smash | Anchor Spin | 16 | |
| Aerials (N / F / B / U / D) | Chain Twirl / Anchor Arc / Hook Back / Spyglass Jab / Anchor Away | 10 / 15 / 14 / 11 / 16 | Down air drops the anchor straight down (strong spike, lots of end lag). |
| Throws (F / B / U / D) | Walk the Plank / Overboard / Crow's Nest / Keelhaul | 10 / 14 / 11 / 8 | |
| Neutral special | Sand Cannon | 8 to 20 | Charge a cannonball of sand. Can store charge. |
| Side special | Hook Pull | 6 | Throws the anchor on a chain and pulls the opponent in (command grab at range). |
| Up special | Sail Glide | 5 | A small sail pops out and he glides up and across. |
| Down special | Sandbag | 0 | Drops a sandbag wall that blocks projectiles; can be knocked into people. |
| **Ultimate** | **Desert Storm** | 35 | A sand ship sails across the screen firing a broadside of cannonballs while a sandstorm pushes everyone toward the blast zone. |

### 13.3 Pip, "Wind-Up"

Tiny rushdown robot with a wind-up key on its back. Lightest fighter (weight 60), size S, run 2.6, air 1.35, jumps 3, wall jump yes, crawl yes.

| Slot | Move | Dmg | Notes |
| --- | --- | --- | --- |
| Jab | Tick Tock | 1 × n, 2 | |
| Forward tilt | Gear Punch | 6 | |
| Up tilt | Spring Head | 6 | |
| Down tilt | Wheel Kick | 4 | |
| Dash attack | Wind Down | 7 | |
| Forward smash | Overclock Punch | 13 | |
| Up smash | Pop Spring | 12 | |
| Down smash | Gear Spin | 10 | |
| Aerials (N / F / B / U / D) | Cog / Drill Kick / Back Spring / Propeller / Screwdriver | 6 / 2 × 4 / 9 / 7 / 8 | Down air is a drill, multi-hit. |
| Throws (F / B / U / D) | Push / Spring Toss / Launch / Rivet | 5 / 8 / 7 / 5 | |
| Neutral special | Wind-Up Bolt | 4 | Fires a small bolt; faster when wound. |
| Side special | Toy Car | 7 | Releases a wind-up car that drives along the floor. |
| Up special | Propeller Hat | 3 × 3 | Long, slow recovery. |
| Down special | Wind Key | 0 | Winds its key. Each full wind (3 presses) speeds Pip up 10%, up to 3 levels, slowly unwinds over 15 s. |
| **Ultimate** | **Toy Box** | 30 | A giant toy box opens and an army of wind-up toys marches across the stage, exploding on contact. |

### 13.4 Coach Brickley, "The Grappler"

Pure grappler. A gym coach with a whistle, a clipboard and very strong arms. Weight 115, size L, run 1.8, air 0.95, jumps 2, wall jump no.

| Slot | Move | Dmg | Notes |
| --- | --- | --- | --- |
| Jab | Clipboard Slap | 3, 5 | |
| Forward tilt | Stiff Arm | 11 | |
| Up tilt | Whistle Blow | 8 | Short sound-wave hitbox. |
| Down tilt | Leg Sweep | 7 | |
| Dash attack | Tackle | 12 | Dash attack is a running tackle that becomes a grab on hit. |
| Forward smash | Dodgeball Hurl | 18 | |
| Up smash | Jump Rope | 16 | |
| Down smash | Medicine Ball Slam | 15 | |
| Aerials (N / F / B / U / D) | Belly Bump / Clothesline / Back Elbow / Head Butt / Body Drop | 10 / 13 / 13 / 11 / 14 | |
| Throws (F / B / U / D) | Push-Up Toss / German Suplex / Spike Ball / Piledriver | 12 / 16 / 12 / 11 | Strongest throws in the game. Back throw KOs about 115%. |
| Neutral special | Dodgeball | 8 | Throws a red rubber ball that bounces once. |
| Side special | Running Grab | 13 | Command grab that ignores shields; leads into a slam. |
| Up special | Rope Climb | 8 | Climbs a pixel gym rope upward, then drops a kick. |
| Down special | Whistle | 0 | Blows the whistle: every fighter within range is frozen for 20 frames (not reset on repeated use within 6 s). |
| **Ultimate** | **Laps!** | 40 | Coach blows the whistle and everyone caught in a short-range zone has to "run laps": they run in place on a treadmill until Coach's big medicine ball slam launches them all. |

### 13.5 Saffron, "The Spice Chef"

Trickster. A street-food chef who throws chili peppers, flips a wok and leaves fire on the floor. Weight 90, size M, run 2.0, air 1.05, jumps 2, wall jump yes.

| Slot | Move | Dmg | Notes |
| --- | --- | --- | --- |
| Jab | Spatula Taps | 2, 2, 4 | |
| Forward tilt | Wok Swing | 10 | |
| Up tilt | Flip | 7 | Flips a pancake up. |
| Down tilt | Ladle Poke | 5 | |
| Dash attack | Hot Plate | 10 | `fire`. |
| Forward smash | Flame Wok | 17 | `fire`. |
| Up smash | Fire Toss | 15 | Tosses stir-fry upward in flames. |
| Down smash | Chop Chop | 12 | Twin spatula chops to both sides. |
| Aerials (N / F / B / U / D) | Wok Spin / Pan Smack / Back Ladle / Pepper Pop / Pot Drop | 8 / 12 / 12 / 9 / 12 | |
| Throws (F / B / U / D) | Serve / Toss Salad / Flambé / Simmer | 8 / 11 / 11 / 7 | Flambé sets them on fire (small damage over time). |
| Neutral special | Chili Pepper | 5 | Throws a pepper. Green = fast weak, red = medium, ghost (1 in 5) = big fire burst. |
| Side special | Wok Toss | 9 | The wok flies out and returns like a boomerang. |
| Up special | Steam Jet | 6 | Rides a burst of steam up. |
| Down special | Hot Oil | 0 | Leaves a sizzling patch on the floor for 4 s that does 2% per touch. |
| **Ultimate** | **Five-Alarm Feast** | 40 | A giant pot drops onto the stage; anyone in it is cooked (multi-hit), then launched out by a pillar of fire. |

### 13.6 Nimbus, "The Weather Kid"

Zoner. A small wizard who carries a cloud in a jar and controls the weather. Weight 78, size S, run 1.8, air 1.15, jumps 2 (plus floats), wall jump no.

| Slot | Move | Dmg | Notes |
| --- | --- | --- | --- |
| Jab | Drizzle | 1 × n | |
| Forward tilt | Gust | 7 | Pushes. |
| Up tilt | Updraft | 6 | |
| Down tilt | Puddle Kick | 5 | |
| Dash attack | Fog Rush | 8 | |
| Forward smash | Thunderclap | 16 | `zap`. |
| Up smash | Rainbow Arc | 14 | Big arc above. |
| Down smash | Hail | 12 | |
| Aerials (N / F / B / U / D) | Mist / Gale / Back Draft / Sun Flare / Downpour | 7 / 10 / 11 / 9 / 10 | |
| Throws (F / B / U / D) | Breeze / Twister / Lift / Hailstone | 7 / 10 / 10 / 6 | |
| Neutral special | Rain Cloud | 2 × n | Places a small rain cloud that follows the nearest opponent for 4 s. |
| Side special | Wind Push | 0 | Wind that pushes everyone (no damage). Great for edge-guarding. |
| Up special | Cloud Ride | 0 | Rides a cloud up; can travel for 1 s. Not helpless. |
| Down special | Lightning Rod | 14 | Calls a lightning bolt straight down at a marked spot (slow). |
| **Ultimate** | **Perfect Storm** | 40 | The screen goes dark; rain, wind and 8 lightning strikes hit across the stage. The wind pushes everyone toward the edge. |

## 14. Stages

All stages are original. Each has a **Flat** version (single flat main stage, no platforms, no hazards, same size and blast zones as the standard legal flat layout) and a **Hazards** toggle. Stage music is an original chiptune loop per stage.

| # | Stage | Layout | Hazards (when on) | Size |
| --- | --- | --- | --- | --- |
| 1 | **Rooftop Court** | Main stage plus 3 soft platforms in a triangle (neutral competitive layout). A city basketball court on a rooftop at sunset, a nod to Mini2K. | None (the competitive starter). | Medium |
| 2 | **Pixel Pitch** | Long flat stage with 2 low side platforms. A soccer field at night, a nod to MiniSoccer. | Stray soccer balls roll across every 20 s (5%). | Large |
| 3 | **Ferry Crossing** | The deck of a ferry; platforms are cabins; the boat leans slowly left and right. | Seagulls swoop (push only), a wave splashes the deck. | Medium |
| 4 | **Library Stacks** | Tall stage with bookshelf platforms at 4 heights. | Shelves collapse briefly when hit hard; a librarian shushes (everyone 10 frames slow). | Medium, tall |
| 5 | **Night Market** | Market stalls as platforms; lanterns overhead. | A food cart drives through (12%, strong knockback), with a warning bell. | Large |
| 6 | **School Gym** | Bleachers on the sides as walls, a stage at the back. | Dodgeballs fly in from the bleachers. | Small |
| 7 | **Volcano Lab** | A lab on a volcano rim; the main stage is metal. | Lava rises every 60 s for 8 s (fire damage, launches up). | Medium |
| 8 | **Moving Day** | A moving truck drives along a highway; platforms are boxes on top that shift. | Highway signs come by (duck or get hit). | Medium |
| 9 | **Training Room** | Grid background, plain flat stage. Used by Training and Home-Run Box. | None. | Medium |

Stage rules:
- **Blast zones** are set per stage, about 1.6x the stage width horizontally and 1.4x the height vertically from center.
- **Camera bounds** per stage; the camera zooms to fit all fighters with a margin, clamped between the stage's min and max zoom.
- **Spawn points** for 4 fighters and the respawn point.
- Competitive preset (Settings): items off, hazards off, 3 stocks, 7 minutes, stages 1, 2 (with hazards off) and Flat versions only.

## 15. Items

Item frequency: off, low, medium, high, plus per-item switches. Items spawn in a pixel puff at random safe spots chosen by the match RNG. Pick up with Attack while standing on an item (or Grab in the air). Throw with Grab, or with Attack + direction (smash throw if done with Smash). All items are original.

| Item | Type | Effect |
| --- | --- | --- |
| Foam Bat | Battering | Big swing, KO power on smash attack. |
| Party Popper | Throwing / explosive | Explodes on impact with confetti. |
| Boom Crate | Container / explosive | Breaks open to drop items, 1 in 5 explodes. |
| Mystery Box | Container | Opens with 1 to 3 items. |
| Spring Pad | Placeable | Bounces anyone who lands on it. |
| Heart Burger | Healing | Heals 30%. |
| Snack Bag | Healing | Scatters 5 small snacks, 3% each. |
| Jet Sneakers | Power-up | Run speed +40% for 10 s. |
| Shield Bubble | Power-up | Blocks the next 2 hits. |
| Ghost Pepper | Power-up | Attacks gain `fire` and +20% damage for 8 s; you also take 1% every 2 s. |
| Gold Star | Power-up | Invincible for 8 s (rare). |
| Tiny Potion | Power-up | Shrinks you for 10 s (smaller, lighter, faster). |
| Huge Potion | Power-up | Grows you for 10 s (bigger, heavier, stronger). |
| Rubber Chicken | Battering | Weak, but squeaks. Rapid swings. |
| Banana Peel | Placeable | Trips anyone who runs on it. |
| Magnet Gun | Shooting | Pulls opponents toward you; 3 uses. |
| Water Blaster | Shooting | Pushes, no damage; great for edge-guarding. |
| Mini Rocket | Throwing | Flies straight, explodes. |
| Robo Buddy | Ally | A small robot that fights for you for 10 s. |
| Hype Orb | Special | Fills the Ultimate meter (off by default, section 9.2). |

## 16. CPU AI

CPUs use the same inputs as humans (no cheating on positions or frame data, only on reaction time and decision quality).

### 16.1 Brain layers

1. **Situation:** on stage, off stage (recovering), edge-guarding, at ledge, in hitstun, in shield, holding an item.
2. **Goals:** approach, space, retreat, punish, edge-guard, recover, get item, avoid hazard.
3. **Actions:** pick a move from the fighter's `aiHints` table (range, angle, safety on shield, KO power) using a utility score.
4. **Reaction delay:** frames between seeing an opponent's action and responding.

### 16.2 Difficulty table

| Level | Reaction (frames) | DI | Shield / parry | Edge-guard | Combos | Recovery mixups |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 40 | never | rarely shields | never | no | none |
| 2 | 32 | never | sometimes | never | no | none |
| 3 | 26 | 20% | sometimes | rarely | 2-hit | low |
| 4 | 22 | 40% | yes | sometimes | 2-hit | low |
| 5 | 18 | 60% | yes, some parries | yes | 3-hit | some |
| 6 | 15 | 75% | yes, parries | yes | 3-hit | some |
| 7 | 12 | 85% | good | aggressive | 4-hit | yes |
| 8 | 10 | 95% | very good | aggressive | 4-hit + kill confirms | yes |
| 9 (Legend) | 8 | 100% | best | aggressive | full | full |

Level 9 is meant to be tough but beatable: it still has an 8-frame reaction and makes "human" mistakes 5% of the time.

### 16.3 Team AI

CPU teammates avoid hitting partners when team attack is on, share stocks, and focus the opponent with the highest percent.

## 17. Fighter rendering and animation

- **Sprite size:** S 40 px, M 48 px, L 56 px, XL 64 px tall at 1x (2x, 3x, 4x scaling on screen). Chunky outline, 3 to 4 shade levels per color, same palette rules as Mini2K.
- **Rig:** the Mini2K procedural rig (body parts as pixel pieces on a skeleton) is extended with prop slots (cube, bottle, ball, anchor, wok), facial expressions (normal, hurt, angry, smug), and a squash-and-stretch pass for juice.
- **Palettes:** 6 per fighter, plus a team-color override.
- **Animations per fighter (about 70):** idle, walk, dash, run, skid, turn, crouch, crawl (some), jumpsquat, jump, double jump, fall, fast fall, land, 3 jab frames sets, 3 tilts, dash attack, 3 smash charge + release, 5 aerials, grab (3 types), pummel, 4 throws, 4 specials (+ air versions), Ultimate, shield, parry, spot dodge, roll, air dodge, hurt (light, heavy, tumble), tech, missed tech, getup (3), ledge hang, 4 ledge getups, helpless, shield break, dizzy, item hold, item throw (4), 3 taunts, entrance, 3 victory poses, KO spin, sleep (dizzy alt). About 1,450 animations total.
- **Hitbox drawing in Training:** red = hitbox, yellow = hurtbox, blue = intangible, green = grab box, purple = armor.

## 18. Camera

- Zoom and pan so all living fighters (and the respawn platform) fit, with smoothing.
- Off-screen fighters get a **magnifier bubble** at the screen edge showing them and their distance.
- Big hits: 4-frame zoom punch toward the target plus screen shake (scaled by hitlag; setting).
- Last KO of the match: slow-mo (25% speed for 45 frames), zoom on the victim, then "GAME!".

## 19. Presentation and effects

- **HUD:** one card per player along the bottom: portrait, name tag, damage % (color-coded), stock icons, Hype meter bar, team color, Ren cooldown (Devesh) or wind level (Pip) where needed.
- **Hit sparks:** small, medium, big, plus element sparks (fire, zap, splash, slip, stun). Big hits add a 2-frame white flash on the target (setting).
- **KO blast:** a colored pillar of light at the blast zone in the fighter's color, a big boom sound, screen shake, and a "+1" for whoever gets credit.
- **Star KO:** about 1 in 6 top blast zone KOs sends the fighter "into the sky" as a twinkle instead (purely cosmetic).
- **Damage popups** (setting): small numbers above the target on each hit.
- **Announcer text:** pixel banners: "3, 2, 1, GO!", "GAME!", "TIME!", "SUDDEN DEATH", "ULTIMATE!", fighter name on win. No voice.
- **Results screen:** winner pose on a podium, other fighters clapping, stats (section 5).
- **Pause stats:** current percent, KOs, damage per player.

## 20. Audio

Web Audio synth, no audio files (keeps one-file size small), as in the other games.
- Hit sounds in 4 strengths, plus element sounds (sizzle, zap, splash, squeak).
- Whiffs, jumps, landings, shields, parry chime, shield break crack, KO boom, crowd cheer on big hits, crowd "ooh" on near KOs.
- Fighter signature sounds (fizz pop, basketball bounce, cube clicks, volleyball thump, whistle).
- 9 stage chiptune loops plus menu, character select, results and Ultimate stinger. Original compositions generated from a small pattern sequencer.

## 21. Online multiplayer

### 21.1 What carries over

- The **Mini2K relay server** (live at https://mini2k.up.railway.app) and its client (`peer.js`): room codes, WebRTC with TURN, relay fallback when direct fails (school wifi), the Online now list with "Name - City, ST", "Player N" default names, rejoin by the same code and name.
- The server is message-agnostic and allows up to 10 in a room, so MiniSmash needs **no server change**. Rooms are named `msmash-4-<code>`. Nothing has to be pushed to the relay repo for v1 (pushes there still need AR's OK each time).
- The page ships as its own file (`dist/minismash.html`). Adding it to the relay's hosted pages (for example `/smash`) is optional and would need AR's OK.

### 21.2 Lobby

Create room (shows a 4-letter code) or Join (code or click a name in Online now). The host picks rules and stage; each person picks a fighter and color on a shared character select. Empty slots can be set to CPU or off. Modes: 1v1, free-for-all (3 or 4), 2v2.

### 21.3 Netcode: rollback

Fighting games feel bad with input delay, and AR's school wifi forces the relay path, which adds latency. Mini2K's host-authority with prediction works for basketball but would feel laggy for a fighter. MiniSmash uses **rollback**:

1. Every player sends their inputs for each frame (tiny: 2 bytes per frame) to everyone, through WebRTC or the relay.
2. Each computer runs the match locally with a **small input delay** (default 2 frames, auto 1 to 4 based on ping).
3. When a remote input hasn't arrived, the engine **predicts** it (repeat the last input) and keeps going.
4. When the real input arrives and differs, the engine **rolls back** to the saved state of that frame and re-simulates to now (up to 8 frames) in the same render frame. Effects and sounds from rolled-back frames are de-duplicated.
5. If a player is more than 8 frames behind, everyone briefly waits (frame-advantage balancing, a gentle slow-down instead of a stutter).
6. A **state hash** every 30 frames catches desyncs. On a desync, the host sends a full snapshot (state is small, about 20 KB) and everyone resumes from it.

Why this works here: the engine is already deterministic (seeded RNG, fixed-point, fixed steps), and the state is small arrays, so saving 9 copies and re-simulating is cheap.

### 21.4 Disconnects and rejoin

- A player who drops for 5 seconds is replaced by a CPU at their level setting (default 5) until they rejoin by reloading and entering the same code (id kept in sessionStorage, as in MiniSoccer).
- Host leaving: the next player becomes host (host only matters for rules, stage and snapshots).

### 21.5 Network settings

Input delay (auto / 1 to 4), show ping and rollback frames overlay, TURN settings (same panel as Mini2K).

## 22. Training, Home-Run Box, Gauntlet

### 22.1 Training

- Any fighter vs a dummy (any fighter). Dummy behavior: stand, crouch, walk, jump, shield, attack, CPU level n, record and play back (records 10 s of your inputs, the dummy repeats them).
- Dummy settings: percent (set directly), DI (none, in, out, random), tech (none, in place, roll, random), shield (always, after first hit).
- Overlays: hitboxes and hurtboxes, frame data panel (startup, active, end lag, on-shield advantage), combo counter (true combos only, in red when the dummy could have escaped), launch trajectory with DI, input display.
- Speed: 1x, 0.5x, 0.25x, frame advance (F key).
- Items: spawn any item.

### 22.2 Home-Run Box

10 seconds on the Training Room stage with a sandbag dummy (weight 100) and a Foam Bat. Rack up damage, then launch it as far as possible to the right. A long scrolling field with distance markers. Best distance per fighter saved in browser storage.

### 22.3 Gauntlet

8 fights in a row with rising CPU levels (2, 3, 4, 5, 5, 6, 7, 8), with stage and opponent picked at random, damage carries between fights (a heal between rounds 4 and 5). Final fight: 2-on-1 against a giant (2x size) version of a random fighter with super armor on smash attacks. Score from time, damage taken and KOs. Best score per fighter saved.

## 23. Technical budgets

| Item | Budget |
| --- | --- |
| Frame time (engine step, 4 fighters, items on) | under 1 ms |
| Rollback re-sim of 8 frames | under 6 ms |
| State snapshot (copy) | under 0.2 ms, under 32 KB |
| Render at 1080p | 60 fps on a school laptop (integrated graphics) |
| One-file size | under 2 MB |
| Load to title screen | under 1.5 s |
| Input to screen (local) | 2 frames + display |

## 24. Checks and testing

| Check | What it does |
| --- | --- |
| `node tools/golden.mjs` | Runs fixed-seed CPU matches (all fighters, several stages) and compares event log hashes. Must stay PASS for render-only work; `--record` only after a deliberate gameplay change. |
| `node tools/frame_check.mjs` | Validates every fighter file: all move slots present, frames in range, no overlapping hitbox ids, IASA after last hitbox, landing lag sane, KO percent of each move against the targets in 8.3 (reports outliers). |
| `node tools/test_rules.mjs` | Stocks, time scoring, stamina, sudden death, team attack, stock share, KO credit, ledge regrab rules, tech window, staling queue. |
| `node tools/live_check.mjs` | 100 CPU vs CPU matches per fighter at levels 5 and 9: no stuck states, no self-destructs by bugs, matches end in a sane time (3-stock 1v1 about 2 to 5 minutes). |
| `node tools/balance_check.mjs` | Round-robin CPU level 9 matches: win rates. Flags any fighter above 60% or below 40% overall. |
| `node tools/rollback_check.mjs` | Simulates random input delays and packet loss for 2 to 4 players; all copies must end with the same hash. Also checks rollbacks never play duplicate sounds or effects. |
| `node tools/net4_check.mjs` | Same as Mini2K: 4 headless pages through a local copy of the relay, with added lag, for full online flow (lobby, match, rejoin, rematch). |
| Playwright screenshots | Visual check of every fighter's animations and every stage, at 2x, kept out of the repo. |

AR asks for a short playtest before each handover, so every milestone handover includes a recorded CPU match and the check results.

## 25. Milestones

| Milestone | Contents | Playable result |
| --- | --- | --- |
| M0 | Repo, build script, pixel font, menus skeleton, input layer (keyboard + gamepad, 4 slots) | Menus work |
| M1 | Physics: movement, jumps, platforms, ledges, blast zones, KO and respawn, camera. One test fighter (Ameet) with placeholder moves | Run, jump and fall off a stage with 4 players |
| M2 | Combat core: hitboxes, knockback formula, hitlag, hitstun, DI, shield, parry, dodges, grabs, techs, staling | Two Ameets can fight properly |
| M3 | Friend fighters batch 1: Ameet, Arnav, Chris Z, Manav, Aashrith (full movesets and art) + Rooftop Court, Training Room + HUD and results | First real roster match |
| M4 | Friend fighters batch 2: Mihir, Aayan, Sriram, Devesh (with Ren), Neil + Ultimates and Hype meter for all 10 | All friends playable |
| M4b | Friend fighters batch 3: Rohit, Josh, Alek, Ryan, Vaibhav (full movesets, signature animations, Ultimates) | All 15 friends playable |
| M5 | CPU AI levels 1 to 9, Training mode | Fight the CPU |
| M6 | Original fighters (Volta, Captain Dune, Pip, Coach Brickley, Saffron, Nimbus), remaining 7 stages, items | Full party game |
| M7 | Online with rollback through the Mini2K relay (2 to 4 players), lobby, rejoin | Play friends online |
| M8 | Balance pass, presentation polish (KO effects, slow-mo, music), replays | Ship candidate |
| M9 | Home-Run Box, Gauntlet | Extra modes |

Each milestone: commit, rebuild `dist/minismash.html`, save a git bundle and zip to `/mnt/project-files/minismash/`, run the checks.

## 26. Decisions made in this PRD

These are my calls, and AR can change any of them.

- **Original game, not a copy.** Genre mechanics yes; no characters, stages, items, names, music or look from any commercial fighting game. Ultimates and the Hype meter replace the series' own super-move system.
- **Friend fighter content calls** (section 2): Mihir's moves are a non-sexual hip-bump showman set with a **Bump Quake** shockwave Ultimate, and the "lesbian attack" idea was dropped. Aayan's vodka and wine became cartoon **fizzy bottles** with a **Grand Cork Cannon** Ultimate. Devesh summons **Ren**, who runs in and charges (nobody is thrown), with a **Ren's Rush** tag-team Ultimate. Manav is an original big-ape bruiser, not an existing character. Neil throws random harmless junk from a loot table.
- Roster of 21: 15 friends plus 6 originals (Volta, Captain Dune, Pip, Coach Brickley, Saffron, Nimbus).
- Default rules: 3 stocks, 7-minute timer, items medium, hazards on, Hype meter on, Hype Orb off.
- Keyboard: WASD + J/K/Space/L/;/I, Left Shift for walk, tap-smash on, tap-jump off. Gamepad: standard layout with right stick smashes.
- Knockback formula is our own, tuned so smash attacks KO around 100 to 120% (section 8.3).
- Online: rollback netcode over the existing relay, rooms `msmash-4-<code>`, no relay server change needed.
- Same stack and rules as Mini2K: vanilla JS, Canvas 2D, seeded RNG, fixed-point, event log, golden checks, one-file build, no new dependencies.
- Milestones M0 to M9 as in section 25, friends first.

## 27. Open questions for AR

1. **Looks:** what does each friend look like (hair, skin tone, height, usual clothes)? Sprites are placeholders until then. Photos aren't needed; a sentence each is enough.
2. **Name:** keep "MiniSmash" or pick another title?
3. **Is Ameet you?** If so, want any changes to your own fighter?
4. **Ultimates:** Hype meter only (default), or also the Hype Orb item?
5. **Friends' OK:** since these are real people, do you want a "rename fighter" option so anyone can change their own fighter's name and look in Settings?
6. **Default rules:** 3 stocks and items on medium, or a competitive default (items off, Flat stages)?
7. **Online:** add a `/smash` page on the relay server later (needs a push you'd approve), or keep it as a separate file?
8. **Build:** start building right away after this PRD (like MiniSoccer), or wait for your notes?
