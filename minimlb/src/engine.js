// MiniMLB engine: pure and headless (no DOM, no canvas). Same seed + same inputs = same game.
// The live layer decides where and when (aim, timing, which base); the engine decides what happens.
'use strict';
(function (root) {
const MLB = root.MLB || (root.MLB = {});

// ---------------- helpers ----------------
const DEG = Math.PI / 180;
const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
const lerp = (a, b, t) => a + (b - a) * t;
const hyp = Math.hypot;
function hashStr(s) { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
function mulberry32(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
class RNG {
  constructor(seed) { this.f = mulberry32(seed >>> 0); }
  next() { return this.f(); }
  range(a, b) { return a + (b - a) * this.f(); }
  int(n) { return Math.floor(this.f() * n); }
  chance(p) { return this.f() < p; }
  gauss() { let u = this.f(); if (u < 1e-12) u = 1e-12; const v = this.f(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); }
  pick(a) { return a[this.int(a.length)]; }
}

// ---------------- tuning ----------------
const MODEL = {
  drag: 0.0023, lift: 0.0009, spinExp: 4.5, g: 32.17,
  bounceE: 0.42, bounceH: 0.70, rollDec: 13,
  catchZ: 8.0, wallJumpZ: 10.5,
};
const TUNE = {
  cpuTimingMs: 36, cpuCursorIn: 2.75, foulBase: 0.28, timingNorm: 60, cursorBase: 4.6,
  zSwing: 0.64, oSwing: 0.44, stealRate: 0.012, pickoffRate: 0.025,
};
const DIFFICULTY = {
  superEasy: { name: 'Super Easy', cursorScale: 1.8, timingScale: 1.9, greenScale: 2.0, throwGreen: 1.8, cpuEye: 0.6, cpuContact: 0.72, cpuCommand: 1.45, cpuReaction: 1.25, hint: true },
  rookie:    { name: 'Rookie', cursorScale: 1.4, timingScale: 1.4, greenScale: 1.4, throwGreen: 1.4, cpuEye: 0.8, cpuContact: 0.86, cpuCommand: 1.22, cpuReaction: 1.1 },
  pro:       { name: 'Pro', cursorScale: 1, timingScale: 1, greenScale: 1, throwGreen: 1, cpuEye: 1, cpuContact: 1, cpuCommand: 1, cpuReaction: 1 },
  allStar:   { name: 'All-Star', cursorScale: 0.85, timingScale: 0.85, greenScale: 0.85, throwGreen: 0.85, cpuEye: 1.12, cpuContact: 1.07, cpuCommand: 0.9, cpuReaction: 0.95 },
  hof:       { name: 'Hall of Fame', cursorScale: 0.7, timingScale: 0.7, greenScale: 0.7, throwGreen: 0.7, cpuEye: 1.25, cpuContact: 1.14, cpuCommand: 0.8, cpuReaction: 0.9 },
};
const PITCHES = {
  FF: { name: 'Four-Seam', h: 7, v: 8, fast: 1 }, SI: { name: 'Sinker', h: 15, v: 3, fast: 1 }, FC: { name: 'Cutter', h: -3, v: 5, fast: 1 },
  SL: { name: 'Slider', h: -6, v: -1 }, ST: { name: 'Sweeper', h: -15, v: -1 }, SV: { name: 'Slurve', h: -10, v: -8 },
  CU: { name: 'Curveball', h: -8, v: -14 }, KC: { name: 'Knuckle Curve', h: -7, v: -13 }, CH: { name: 'Changeup', h: 14, v: -2 },
  FS: { name: 'Splitter', h: 9, v: -6 }, KN: { name: 'Knuckleball', h: 0, v: -4 }, EP: { name: 'Eephus', h: 0, v: -20 },
};
const POSN = ['P', 'C', '1B', '2B', '3B', 'SS', 'LF', 'CF', 'RF'];
const BASE_XY = [[0, 0], [63.64, 63.64], [0, 127.28], [-63.64, 63.64]];
const baseXY = b => BASE_XY[((b % 4) + 4) % 4];
function progXY(p) {
  if (p <= 0 || p >= 4) return [0, 0];
  const s = Math.floor(p), f = p - s, a = BASE_XY[s % 4], b = BASE_XY[(s + 1) % 4];
  return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f];
}

// ---------------- rosters ----------------
let PLAYERS = null, TEAMS = null;
function loadData() {
  if (TEAMS) return;
  PLAYERS = {}; TEAMS = {};
  for (const t of MLB.TEAM_DATA) {
    const team = { code: t.c, city: t.city, name: t.name, full: (t.city ? t.city + ' ' : '') + t.name, lg: t.lg, div: t.div, col: t.col,
      park: parkFrom(t), hitters: [], pitchers: [], lineup: [], rotation: [], bullpen: [], bench: [] };
    t.h.forEach((s, i) => {
      const a = s.split('|');
      const p = { id: t.c + 'h' + i, team: t.c, name: a[0], pos: a[1], bats: a[2], con: +a[3], pow: +a[4], eye: +a[5], spd: +a[6], def: +a[7], arm: +a[8], isP: false };
      finishPlayer(p); PLAYERS[p.id] = p; team.hitters.push(p.id);
      if (i < 9) team.lineup.push(p.id); else team.bench.push(p.id);
    });
    t.p.forEach((s, i) => {
      const a = s.split('|');
      const pitches = a[5].split(',').map(x => { const q = x.trim().split(/\s+/); let ty = q[0] === 'SW' ? 'ST' : q[0]; return { t: ty, v: +q[1], s: +q[2] }; });
      const p = { id: t.c + 'p' + i, team: t.c, name: a[0], throws: a[1], role: a[2], stam: +a[3], ctrl: +a[4], pitches, isP: true,
        pos: 'P', bats: a[1], con: 28, pow: 25, eye: 30, spd: 40, def: 48, arm: 72 };
      const w = pitches.map((q, k) => (PITCHES[q.t] && PITCHES[q.t].fast ? 1.3 : 1) * (k === 0 ? 1.3 : 1));
      p.stuff = Math.round(pitches.reduce((s2, q, k) => s2 + q.s * w[k], 0) / w.reduce((x, y) => x + y, 0));
      p.velo = Math.max(...pitches.filter(q => PITCHES[q.t] && PITCHES[q.t].fast).map(q => q.v), 88);
      finishPlayer(p); PLAYERS[p.id] = p; team.pitchers.push(p.id);
      if (p.role === 'SP') team.rotation.push(p.id); else team.bullpen.push(p.id);
    });
    // two-way: Ohtani bats and pitches; the hitter entry is the DH.
    const hs = team.hitters.map(id => PLAYERS[id]), ps = team.pitchers.map(id => PLAYERS[id]);
    team.hit = Math.round(avg(hs.slice(0, 9).map(p => p.bat)));
    team.pitch = Math.round(avg(ps.map(p => p.ovr)));
    team.defR = Math.round(avg(hs.slice(0, 9).map(p => p.def)));
    team.ovr = Math.round(team.hit * 0.45 + team.pitch * 0.4 + team.defR * 0.15);
    TEAMS[t.c] = team;
  }
}
function avg(a) { return a.reduce((x, y) => x + y, 0) / (a.length || 1); }
function parkFrom(t) {
  const p = t.park;
  return { name: (t.city || 'Sacramento') + ' Park', lf: p[0], lcf: p[1], cf: p[2], rcf: p[3], rf: p[4], wl: p[5], wc: p[6], wr: p[7], alt: p[8], roof: p[9], foul: 42 };
}
function finishPlayer(p) {
  p.hgt = (MLB.HEIGHTS && MLB.HEIGHTS[p.name]) || (71 + hashStr(p.name) % 6);
  p.launch = 9 + (p.pow - 50) * 0.17;
  const h = hashStr(p.name + '#');
  p.tone = h % 5; p.hair = (h >> 3) % 4; p.beard = ((h >> 6) % 3) === 0;
  if (p.isP) {
    p.ovr = Math.round(clamp(p.stuff * 0.55 + p.ctrl * 0.3 + (p.role === 'SP' ? p.stam * 0.2 : p.stuff * 0.2) - 4, 40, 99));
    p.bat = 30;
  } else {
    p.bat = p.con * 0.4 + p.pow * 0.42 + p.eye * 0.18;
    const w = { C: 0.3, SS: 0.3, CF: 0.26, '2B': 0.22, '3B': 0.2, LF: 0.12, RF: 0.14, '1B': 0.08, DH: 0, UT: 0.2, IF: 0.2, OF: 0.15 }[p.pos] || 0.15;
    const raw = p.bat * (0.95 - w) + p.def * w + p.spd * 0.05;
    p.ovr = Math.round(clamp(40 + (raw - 40) * 1.25, 40, 99));
  }
}

// ---------------- park / physics ----------------
function fenceDist(park, ang) {
  const A = [-45, -22.5, 0, 22.5, 45], D = [park.lf, park.lcf, park.cf, park.rcf, park.rf];
  ang = clamp(ang, -45, 45);
  for (let i = 0; i < 4; i++) if (ang <= A[i + 1]) { const f = (ang - A[i]) / 22.5; return D[i] + (D[i + 1] - D[i]) * (f * f * (3 - 2 * f)); }
  return D[4];
}
function wallHeight(park, ang) { return ang < -15 ? park.wl : ang > 15 ? park.wr : park.wc; }

// Fly the ball. Returns path arrays at 60 Hz from contact plus key indices.
function simFlight(ev, la, spray, park, env) {
  env = env || {};
  const rho = Math.exp(-(park.alt || 0) / 40000) * (env.rho || 1);
  const wx = env.wind ? env.wind[0] : 0, wy = env.wind ? env.wind[1] : 0;
  let v = ev * 1.4667, L = la * DEG, S = spray * DEG;
  let vx = v * Math.cos(L) * Math.sin(S), vy = v * Math.cos(L) * Math.cos(S), vz = v * Math.sin(L);
  let x = 0, y = 1.5, z = 3.0;
  const spin = (la > 8 ? 1 : la > -5 ? 0.25 : -0.5) * Math.pow(ev / 95, MODEL.spinExp);
  const MAXF = 60 * 14, X = [], Y = [], Z = [];
  let land = -1, hr = -1, grd = false, wall = -1, out = -1, rolling = false, landed = false, stopped = -1;
  const sub = 4, h = 1 / (60 * sub);
  for (let fr = 0; fr < MAXF; fr++) {
    for (let s = 0; s < sub; s++) {
      if (!rolling) {
        const rx = vx - (z > 0.5 ? wx : 0), ry = vy - (z > 0.5 ? wy : 0), rz = vz, sp = hyp(rx, ry, rz) || 1e-6;
        let ax = -MODEL.drag * rho * sp * rx, ay = -MODEL.drag * rho * sp * ry, az = -MODEL.g - MODEL.drag * rho * sp * rz;
        if (!landed) {
          const hs = hyp(rx, ry) || 1e-6, k = MODEL.lift * rho * spin * sp * sp;
          ax += k * (-rx / hs) * (rz / sp); ay += k * (-ry / hs) * (rz / sp); az += k * (hs / sp);
        }
        vx += ax * h; vy += ay * h; vz += az * h; x += vx * h; y += vy * h; z += vz * h;
        if (z <= 0 && vz < 0 && hr < 0) {
          z = 0; if (land < 0) land = fr; landed = true;
          const dirt = hyp(x, y - 60) < 95 && y < 160;
          const hk = vz < -30 ? MODEL.bounceH : 0.9; vz = -vz * MODEL.bounceE * (dirt ? 1.05 : 1); vx *= hk; vy *= hk;
          if (vz < 4) { vz = 0; rolling = true; }
        }
      } else {
        const hs = hyp(vx, vy), dec = MODEL.rollDec * h;
        if (hs <= dec) { vx = 0; vy = 0; } else { vx -= vx / hs * dec; vy -= vy / hs * dec; }
        x += vx * h; y += vy * h;
      }
      const r = hyp(x, y), ang = Math.atan2(x, y) / DEG;
      if (Math.abs(ang) <= 45 && hr < 0) {
        const fd = fenceDist(park, ang);
        if (r >= fd) {
          if (z > wallHeight(park, ang)) { hr = fr; if (landed) grd = true; }
          else {
            const ux = x / r, uy = y / r, vr = vx * ux + vy * uy;
            if (vr > 0) { vx -= 1.45 * vr * ux; vy -= 1.45 * vr * uy; }
            x = ux * (fd - 0.6); y = uy * (fd - 0.6); if (wall < 0) wall = fr;
          }
        }
      } else if (hr < 0 && out < 0 && Math.abs(ang) > 45) {
        const perp = Math.abs(Math.abs(x) - y) * 0.7071;
        if ((perp > park.foul && r > 40) || y < -55) out = fr;
      }
      if (hr >= 0 && z < 0) z = 0;
    }
    X.push(x); Y.push(y); Z.push(Math.max(0, z));
    if (hr >= 0 && fr > hr + 70) break;
    if (out >= 0 && fr > out + 20) break;
    if (rolling && vx === 0 && vy === 0) { stopped = fr; break; }
  }
  const n = X.length;
  return { X, Y, Z, n, land, hr, grd, wall, out, stopped, ev, la, spray };
}
// Fair/foul by MLB logic (simplified): past the bases judge where it lands; before the bases judge where it passes/settles.
function classifyFair(fl) {
  if (fl.hr >= 0 && !fl.grd) return true;
  const angAt = i => Math.atan2(fl.X[i], fl.Y[i]) / DEG;
  if (fl.land >= 0) {
    const r = hyp(fl.X[fl.land], fl.Y[fl.land]);
    if (r >= 95) return Math.abs(angAt(fl.land)) <= 45 && fl.Y[fl.land] > 0;
    for (let i = fl.land; i < fl.n; i++) if (hyp(fl.X[i], fl.Y[i]) >= 95) return Math.abs(angAt(i)) <= 45;
    const e = fl.n - 1; return Math.abs(angAt(e)) <= 45 && fl.Y[e] > 1;
  }
  return Math.abs(fl.spray) <= 45;
}

// ---------------- strike zone ----------------
function zoneOf(p) { return { bot: p.hgt * 0.27, top: p.hgt * 0.535 }; }
function edgeDist(x, z, zone) { // >0 inside the zone (inches to nearest edge), <0 outside
  const hx = 8.5 + 1.45, dx = hx - Math.abs(x), dzb = z - (zone.bot - 1.45), dzt = (zone.top + 1.45) - z;
  const inside = Math.min(dx, dzb, dzt);
  if (inside >= 0) return inside;
  const ox = Math.max(0, -dx), oz = Math.max(0, -dzb, -dzt);
  return -hyp(ox, oz);
}

// ---------------- Game ----------------
class Game {
  constructor(o) {
    loadData();
    this.o = Object.assign({ innings: 3, diff: 'pro', human: [false, false], ghost: true, abs: true, clock: true, manualThrows: true, seed: 1 }, o);
    this.rng = new RNG(this.o.seed);
    this.P = PLAYERS; this.innings = this.o.innings; this.diff = DIFFICULTY[this.o.diff] || DIFFICULTY.pro;
    this.human = this.o.human.slice();
    const home = TEAMS[this.o.home], away = TEAMS[this.o.away];
    this.park = this.o.park ? TEAMS[this.o.park].park : home.park;
    this.env = { wind: this.o.wind || [0, 0], rho: 1 };
    this.teams = [this.makeSide(away, this.o.awaySP, 0), this.makeSide(home, this.o.homeSP, 1)];
    this.inning = 1; this.half = 0; this.outs = 0; this.balls = 0; this.strikes = 0;
    this.bases = [null, null, null]; this.score = [0, 0]; this.log = []; this.over = false;
    this.challenges = [2, 2]; this.needPA = true; this.paPitches = 0; this.disengage = 0; this.hits = [0, 0]; this.errs = [0, 0];
    this.lineRuns = [[0], []];
    this.log.push({ k: 'game', away: away.code, home: home.code, innings: this.innings, seed: this.o.seed });
    for (const s of [0, 1]) this.log.push({ k: 'sub', side: s, type: 'SP', in: this.teams[s].pitcher, lead: 0 });
    this.log.push({ k: 'half', inn: 1, half: 0 });
    this.teams[1].inningStart = true;
  }
  makeSide(team, spId, idx) {
    const s = { idx, team, code: team.code, lineup: team.lineup.map(pid => ({ pid, pos: PLAYERS[pid].pos })), bi: 0,
      bench: team.bench.slice(), bullpen: team.bullpen.slice(), used: new Set(), energy: {}, faced: 0, inningStart: false, def: {} };
    // positions: DH lineups; fix UT/IF/OF entries
    s.lineup.forEach(sl => { if (!POSN.includes(sl.pos) && sl.pos !== 'DH') sl.pos = 'DH'; });
    s.pitcher = spId && PLAYERS[spId] ? spId : team.rotation[0];
    s.used.add(s.pitcher); s.energy[s.pitcher] = 100;
    this.setDefense(s);
    return s;
  }
  setDefense(s) {
    s.def = { P: s.pitcher };
    for (const sl of s.lineup) if (sl.pos !== 'DH') s.def[sl.pos] = sl.pid;
    // any hole: fill from bench
    for (const pos of POSN) if (!s.def[pos]) { const b = s.bench[0] || s.lineup[0].pid; s.def[pos] = b; }
  }
  // accessors
  batSide() { return this.half; } fieldSide() { return 1 - this.half; }
  get bat() { return this.teams[this.half]; } get fld() { return this.teams[1 - this.half]; }
  batter() { const s = this.bat; return PLAYERS[s.lineup[s.bi].pid]; }
  pitcher() { return PLAYERS[this.fld.pitcher]; }
  energy(pid) { const s = this.fld; return s.energy[pid] == null ? 100 : s.energy[pid]; }
  fatigue() { const e = this.energy(this.fld.pitcher); return clamp((60 - e) / 60, 0, 1); }
  batHand(b, p) { return b.bats === 'S' ? (p.throws === 'R' ? 'L' : 'R') : b.bats; }
  zone() { return zoneOf(this.batter()); }
  cpuFactor(side, key) { return this.human[side] ? 1 : (this.human[1 - side] ? this.diff[key] : 1); }
  isLastInning() { return this.inning >= this.innings; }
  runnersOn() { return this.bases.filter(Boolean).length; }

  // ----- PA flow -----
  beginPA() {
    if (!this.needPA) return;
    this.needPA = false; this.balls = 0; this.strikes = 0; this.paPitches = 0; this.disengage = 0;
    if (!this.human[this.fieldSide()]) this.cpuManageDefense();
    if (!this.human[this.batSide()]) this.cpuManageOffense();
    this.fld.inningStart = false;
    this.fld.faced++;
    this.paStartScore = this.score.slice();
  }
  pitchClockSeconds() { return this.runnersOn() ? 18 : 15; }

  // CPU chooses pitch + target (inches) + effort
  cpuPitchChoice() {
    const P = this.pitcher(), B = this.batter(), zn = this.zone(), r = this.rng;
    const b = this.balls, s = this.strikes;
    const w = P.pitches.map((q, k) => {
      let x = Math.pow(q.s / 60, 2) * (k === 0 ? 1.6 : 1) * (PITCHES[q.t] && PITCHES[q.t].fast ? 1.25 : 1);
      if (b >= 2 && b > s) x *= PITCHES[q.t] && PITCHES[q.t].fast ? 1.8 : 0.6;
      if (s === 2) x *= PITCHES[q.t] && PITCHES[q.t].fast ? 0.8 : 1.5;
      if (this.lastPitch && this.lastPitch.pi === k && this.lastPitch.rep >= 2) x *= 0.3;
      return x;
    });
    let tot = w.reduce((a, c) => a + c, 0), u = r.next() * tot, pi = 0;
    for (; pi < w.length - 1; pi++) { u -= w[pi]; if (u <= 0) break; }
    const q = P.pitches[pi], fast = PITCHES[q.t] && PITCHES[q.t].fast;
    let pZone = 0.54;
    if (b === 3) pZone = 0.82; else if (s === 2 && b < 2) pZone = 0.32; else if (b > s) pZone = 0.66;
    if (s === 2 && b === 0) pZone = 0.22;
    const hand = this.batHand(B, P), inside = hand === 'R' ? -1 : 1;
    const mid = (zn.bot + zn.top) / 2, hh = (zn.top - zn.bot) / 2;
    let tx, tz;
    if (r.next() < pZone) {
      const side = r.next() < 0.5 ? inside : -inside;
      tx = side * r.range(2, 8.5); tz = mid + (r.next() < 0.5 ? -1 : 1) * r.range(0.2, 0.95) * hh;
      if (!fast && r.next() < 0.6) tz = zn.bot + r.range(1, 6);
    } else {
      const kind = r.next();
      if (!fast && kind < 0.55) { tz = zn.bot - r.range(2, 8); tx = r.range(-8, 8) - inside * r.range(0, 5); }
      else if (fast && kind < 0.35) { tz = zn.top + r.range(2, 7); tx = r.range(-7, 7); }
      else { tx = (r.next() < 0.65 ? -inside : inside) * r.range(11, 14.5); tz = mid + r.gauss() * hh * 0.6; }
    }
    const effort = s === 2 ? 0.9 : 0.75;
    return { pi, tx, tz, effort };
  }
  // Build the actual pitch. grade = null (CPU roll) or a meter grade string for a human.
  makePitch(ch, grade, opts) {
    const P = this.pitcher(), r = this.rng, q = P.pitches[ch.pi] || P.pitches[0], fat = this.fatigue();
    const info = PITCHES[q.t] || PITCHES.FF;
    const hiEffort = ch.effort > 0.85;
    let velo = q.v - 3 * fat + (hiEffort ? 1.5 : 0) + (opts && opts.slide ? -1 : 0) + r.gauss() * 0.7;
    let stuff = q.s - 12 * fat + (hiEffort ? 3 : 0);
    let sx, sz, hang = false;
    if (grade) {
      const spread = { perfect: 1.0, good: 2.5, okay: 4.5, poor: 7.5, miss: 12 }[grade] || 4.5;
      const k = spread * (1.3 - P.ctrl / 100) * (1 + fat * 0.5) * 1.6;
      sx = k; sz = k; if (grade === 'miss') { hang = r.next() < 0.5; stuff -= 15; }
      if (grade === 'perfect') stuff += 5;
    } else {
      const k = (2.0 + (100 - P.ctrl) * 0.054) * (1 + 0.6 * fat) * (hiEffort ? 1.15 : 1) * this.cpuFactor(this.fieldSide(), 'cpuCommand');
      sx = k; sz = k * 1.1;
      if (r.next() < 0.015 + fat * 0.04) { hang = true; stuff -= 12; }
    }
    let x = ch.tx + r.gauss() * sx, z = ch.tz + r.gauss() * sz;
    if (hang) { const zn = this.zone(); z = lerp(z, (zn.bot + zn.top) / 2 + 3, 0.6); x = lerp(x, 0, 0.5); }
    const e = this.fld.energy;
    e[P.id] = Math.max(0, this.energy(P.id) - (100 / (P.role === 'SP' ? 45 + P.stam * 0.8 : 10 + P.stam * 0.6)) * (hiEffort ? 1.35 : 1) * (this.runnersOn() ? 1.1 : 1));
    if (this.lastPitch && this.lastPitch.pi === ch.pi) this.lastPitch.rep++; else this.lastPitch = { pi: ch.pi, rep: 1 };
    const flight = 54.5 / (velo * 1.4667 * 0.925);
    const pitch = { pi: ch.pi, type: q.t, name: info.name, velo, stuff, x, z, tx: ch.tx, tz: ch.tz, flight, hang, throws: P.throws,
      brk: { h: info.h * (P.throws === 'L' ? 1 : -1), v: info.v } };
    pitch.edge = edgeDist(x, z, this.zone());
    pitch.strike = pitch.edge >= 0;
    this.paPitches++;
    return pitch;
  }
  umpCall(pitch) {
    let strike = pitch.strike;
    if (Math.abs(pitch.edge) < 1.5 && this.rng.next() < 0.14) strike = !strike;
    return strike ? 'S' : 'B';
  }
  // CPU batter: swing decision + timing / cursor error
  cpuSwing(pitch) {
    const B = this.batter(), P = this.pitcher(), r = this.rng, side = this.batSide();
    const eyeF = (B.eye - 50) / 50 * this.cpuFactor(side, 'cpuEye');
    const b = this.balls, s = this.strikes;
    let p;
    if (pitch.edge >= 0) {
      p = TUNE.zSwing + 0.12 * s - (b === 3 && s < 2 ? 0.4 : 0) - (b >= 2 && s === 0 ? 0.1 : 0);
      if (pitch.edge < 2) p -= 0.08;
      if (pitch.hang) p += 0.15;
    } else {
      const d = -pitch.edge;
      p = (TUNE.oSwing - 0.12 * eyeF) * Math.exp(-d / 4.5) + 0.12 * s * Math.exp(-d / 6);
      p *= 1 + (pitch.stuff - 55) / 120;
      if (b === 3 && s === 0) p *= 0.15;
    }
    if (b === 3 && s === 0) p *= 0.45;
    if (this.forceTake) { p = 0; }
    if (r.next() >= clamp(p, 0, 0.97)) return { swing: false };
    let type = 'normal';
    if (s === 2 && r.next() < 0.45) type = 'contact';
    else if (b > s && B.pow > 65 && r.next() < 0.35) type = 'power';
    const cf = this.cpuFactor(side, 'cpuContact');
    const stuffF = 1 + (pitch.stuff - 55) / 110;
    const conF = 1.18 - B.con / 200;
    const locF = pitch.edge >= 0 ? 0.82 : 1 + 0.07 * Math.min(12, -pitch.edge);
    const st = TUNE.cpuTimingMs * stuffF * conF / cf, sc = TUNE.cpuCursorIn * stuffF * conF * locF / cf;
    return { swing: true, type, tErr: r.gauss() * st, dx: r.gauss() * sc, dz: r.gauss() * sc };
  }
  cursorRadius(B, P, type, side, guess) {
    const hand = this.batHand(B, P);
    let R = TUNE.cursorBase * (0.8 + B.con / 250) * ({ contact: 1.25, normal: 1, power: 0.75, bunt: 1.6 }[type] || 1);
    if (this.human[side]) R *= this.diff.cursorScale;
    if (guess === 1) R *= 1.2; else if (guess === 2) R *= 1.32; else if (guess === -1) R *= 0.85;
    if (B.isP) R *= 0.7;
    return R * (hand === P.throws ? 0.97 : 1.03);
  }
  timingWindow(B, type, side, guess) {
    let w = TUNE.timingNorm * ({ contact: 1.4, normal: 1, power: 0.72, bunt: 2.2 }[type] || 1) * (0.85 + B.con / 330);
    if (this.human[side]) w *= this.diff.timingScale;
    if (guess === 1) w *= 1.25; else if (guess === 2) w *= 1.35; else if (guess === -1) w *= 0.85;
    return w;
  }
  // The contact model. sw = {type, tErr(ms), dx, dz (ball minus cursor, inches), guess}
  resolveSwing(pitch, sw) {
    const B = this.batter(), P = this.pitcher(), r = this.rng, side = this.batSide();
    const R = this.cursorRadius(B, P, sw.type, side, sw.guess || 0);
    const W = this.timingWindow(B, sw.type, side, sw.guess || 0);
    const rr = hyp(sw.dx, sw.dz) / R, tn = sw.tErr / W;
    const res = { kind: 'whiff', rr, tn, R, W };
    if (rr > 1 || Math.abs(tn) > 1.8) {
      if (rr < 1.22 && Math.abs(tn) < 1.8 && r.next() < 0.3) res.kind = 'foul';
      return res;
    }
    if (sw.type === 'bunt') {
      if (r.next() < 0.08 + rr * 0.3) { res.kind = r.next() < 0.6 ? 'foul' : 'whiff'; return res; }
      res.kind = 'contact';
      res.ev = 28 + r.range(0, 16) + (1 - rr) * 6; res.la = -18 + (sw.dz / R) * 45 + r.gauss() * 6;
      res.spray = clamp((sw.aimX || 0) * 3 + r.gauss() * 14, -60, 60);
      return res;
    }
    const pWhiff = clamp(0.04 + (pitch.stuff - 55) * 0.0045 + 0.2 * rr * rr + 0.12 * tn * tn + 0.035 * Math.max(0, -pitch.edge), 0.01, 0.9);
    if (r.next() < pWhiff) return res;
    if (r.next() < clamp(TUNE.foulBase + 0.3 * Math.abs(tn) + 0.35 * rr * rr, 0, 0.8)) { res.kind = 'foul'; res.back = rr > 0.6; return res; }
    const sq = clamp(1 - (0.55 * rr * rr + 0.45 * tn * tn), 0, 1);
    const hand = this.batHand(B, P);
    const pow = B.pow + (hand === P.throws ? -3 : 3);
    const maxEV = 93.6 + pow * 0.22;
    let ev = 40 + (maxEV - 40) * (0.2 + 0.8 * Math.pow(sq, 1.3)) + r.gauss() * 4;
    ev *= { contact: 0.92, normal: 1, power: 1.05 }[sw.type] || 1;
    if (this.strikes === 2 && sw.type !== 'power') ev *= 0.98;
    ev += (pitch.velo - 92) * 0.15;
    if (B.isP) ev *= 0.85;
    ev = clamp(ev, 30, maxEV + 2);
    const la = B.launch + (sw.dz / R) * 44 + r.gauss() * 7;
    const pull = hand === 'L' ? 1 : -1;
    const spray = pull * (-tn * 34 + 7) + r.gauss() * 13 + (sw.aimX || 0);
    Object.assign(res, { kind: 'contact', ev, la, spray, sq });
    return res;
  }
  // Apply a non-contact pitch result to the count. kind: 'B','C' (called strike),'S' (swinging),'F' (foul),'FT' (foul tip),'H' (hbp)
  // Returns {end:'BB'|'K'|'HBP'|null}
  applyCount(kind, pitch, extra) {
    const pit = this.fld.pitcher, bat = this.batter().id;
    this.log.push({ k: 'pitch', side: this.fieldSide(), pit, bat, type: pitch ? pitch.type : '-', velo: pitch ? Math.round(pitch.velo) : 0,
      x: pitch ? +pitch.x.toFixed(1) : 0, z: pitch ? +pitch.z.toFixed(1) : 0, call: kind, inn: this.inning, half: this.half, b: this.balls, s: this.strikes });
    if (kind === 'B') { this.balls++; if (this.balls >= 4) { this.walk('BB'); return { end: 'BB' }; } }
    else if (kind === 'C' || kind === 'S' || kind === 'FT') { this.strikes++; if (this.strikes >= 3) { this.strikeout(kind, extra); return { end: 'K' }; } }
    else if (kind === 'F') { if (this.strikes < 2) this.strikes++; else if (extra && extra.bunt) { this.strikes++; this.strikeout('S'); return { end: 'K' }; } }
    else if (kind === 'H') { this.walk('HBP'); return { end: 'HBP' }; }
    return { end: null };
  }
  walk(res) {
    const B = this.batter();
    const forced = this.forceAdvance(B.id);
    this.endPA(res, { rbi: forced.runs.length, runs: forced.runs, outs: 0 });
  }
  intentionalWalk() { this.beginPA(); this.walk('IBB'); }
  // batter to first, forced runners move up; returns runs
  forceAdvance(batterId) {
    const runs = [], b = this.bases, pit = this.fld.pitcher;
    const nb = [null, null, null];
    let carry = { pid: batterId, resp: pit, earned: true };
    for (let i = 0; i < 3; i++) {
      if (!carry) { nb[i] = b[i]; continue; }
      if (b[i]) { nb[i] = carry; carry = b[i]; } else { nb[i] = carry; carry = null; }
    }
    if (carry) runs.push(carry);
    this.bases = nb;
    for (const r of runs) this.scoreRun(r);
    return { runs };
  }
  strikeout(kind, extra) {
    // uncaught third strike: in the dirt, first open or 2 outs
    if (extra && extra.dirt && (!this.bases[0] || this.outs === 2) && this.rng.next() < 0.35) {
      const B = this.batter(); this.bases[0] = { pid: B.id, resp: this.fld.pitcher, earned: true };
      this.endPA('K', { rbi: 0, runs: [], outs: 0, note: 'reaches on a wild pitch' }); return;
    }
    this.outs++;
    this.endPA('K', { rbi: 0, runs: [], outs: 1, looking: kind === 'C' });
  }
  scoreRun(r) {
    const side = this.batSide();
    this.score[side]++;
    this.log.push({ k: 'run', pid: r.pid, pit: r.resp, side, earned: r.earned !== false, inn: this.inning, half: this.half });
    const lr = this.lineRuns[side]; lr[lr.length - 1]++;
  }
  endPA(res, info) {
    const B = this.batter();
    const e = { k: 'pa', inn: this.inning, half: this.half, bat: B.id, pit: this.fld.pitcher, res, rbi: info.rbi || 0, outs: info.outs || 0,
      bb: info.bb || null, desc: info.desc || '', looking: !!info.looking, fielder: info.fielder || null, side: this.batSide(), pitches: this.paPitches };
    this.log.push(e);
    if (['1B', '2B', '3B', 'HR'].includes(res)) this.hits[this.batSide()]++;
    this.lastPA = e;
    const s = this.bat; s.bi = (s.bi + 1) % 9;
    this.needPA = true; this.lastPitch = null; this.forceTake = false;
    this.checkWalkoff();
    if (!this.over && this.outs >= 3) this.endHalf();
  }
  checkWalkoff() {
    if (this.half === 1 && this.inning >= this.innings && this.score[1] > this.score[0]) this.finish();
  }
  endHalf() {
    const lob = this.runnersOn();
    this.log.push({ k: 'lob', side: this.batSide(), n: lob, inn: this.inning, half: this.half });
    this.outs = 0; this.balls = 0; this.strikes = 0; this.bases = [null, null, null];
    if (this.half === 0) {
      if (this.inning >= this.innings && this.score[1] > this.score[0]) { this.lineRuns[1].push('X'); return this.finish(); }
      this.half = 1; this.lineRuns[1].push(0);
    } else {
      if (this.inning >= this.innings && this.score[0] !== this.score[1]) return this.finish();
      this.half = 0; this.inning++; this.lineRuns[0].push(0);
      if (this.inning > this.innings && this.challenges[0] === 0) this.challenges[0] = 1;
      if (this.inning > this.innings && this.challenges[1] === 0) this.challenges[1] = 1;
    }
    this.log.push({ k: 'half', inn: this.inning, half: this.half });
    this.fld.inningStart = true;
    for (const s of this.teams) for (const pid in s.energy) s.energy[pid] = Math.min(100, s.energy[pid] + 2);
    // extra-inning runner on second
    if (this.o.ghost && this.inning > this.innings) {
      const s = this.bat, prev = (s.bi + 8) % 9;
      this.bases[1] = { pid: s.lineup[prev].pid, resp: null, earned: false, ghost: true };
    }
    if (!this.human[this.fieldSide()]) this.cpuInningStart();
  }
  finish() { if (this.over) return; this.over = true; this.log.push({ k: 'final', score: this.score.slice() }); }

  // ----- substitutions -----
  canChangePitcher(side) {
    const s = this.teams[side];
    return s.inningStart || s.faced >= 3 || this.fieldSide() !== side;
  }
  changePitcher(side, pid) {
    const s = this.teams[side];
    if (s.used.has(pid)) return false;
    const lead = this.score[side] - this.score[1 - side];
    s.used.add(pid); s.pitcher = pid; s.energy[pid] = s.energy[pid] == null ? 100 : s.energy[pid]; s.faced = this.fieldSide() === side && !this.needPA ? 1 : 0;
    s.def.P = pid;
    this.log.push({ k: 'sub', side, type: 'P', in: pid, lead, inn: this.inning, outs: this.outs });
    return true;
  }
  pinchHit(side, pid) {
    const s = this.teams[side], i = s.bench.indexOf(pid);
    if (i < 0) return false;
    const slot = side === this.batSide() ? s.bi : s.bi;
    const out = s.lineup[slot].pid;
    s.bench.splice(i, 1);
    s.lineup[slot] = { pid, pos: s.lineup[slot].pos };
    for (const k in s.def) if (s.def[k] === out) s.def[k] = pid;
    this.log.push({ k: 'sub', side, type: 'PH', in: pid, out, slot });
    return true;
  }
  availableRelievers(side) {
    const s = this.teams[side];
    return s.team.pitchers.filter(pid => !s.used.has(pid));
  }
  cpuInningStart() {
    // closer in a save situation for the last scheduled inning
    const side = this.fieldSide(), s = this.teams[side], lead = this.score[side] - this.score[1 - side];
    const cl = s.team.bullpen.find(pid => PLAYERS[pid].role === 'CL');
    if (this.inning >= this.innings && lead >= 1 && lead <= 3 && cl && !s.used.has(cl) && s.pitcher !== cl) {
      const cur = PLAYERS[s.pitcher];
      if (!(cur.role === 'SP' && this.energy(cur.id) > 55 && this.innings <= 3)) this.changePitcher(side, cl);
    }
  }
  cpuManageDefense() {
    const side = this.fieldSide(), s = this.teams[side], P = PLAYERS[s.pitcher], e = this.energy(P.id);
    if (!this.canChangePitcher(side)) return;
    const ra = this.log.filter(x => x.k === 'run' && x.pit === P.id).length;
    let pull = e < 18 || (e < 30 && this.runnersOn() >= 2) || (ra >= 5 && s.faced >= 9) || (P.role !== 'SP' && e < 30 && s.faced >= 3);
    if (!pull) return;
    const lead = this.score[side] - this.score[1 - side];
    let pool = this.availableRelievers(side).filter(pid => PLAYERS[pid].role !== 'SP' || this.innings >= 7);
    if (!pool.length) return;
    const save = this.inning >= this.innings && lead >= 1 && lead <= 3;
    const cl = pool.find(pid => PLAYERS[pid].role === 'CL');
    let pick;
    if (save && cl) pick = cl;
    else {
      const B = this.batter(), nonCl = pool.filter(pid => PLAYERS[pid].role !== 'CL');
      const cand = nonCl.length ? nonCl : pool;
      pick = cand.slice().sort((a, b) => this.relScore(PLAYERS[b], B) - this.relScore(PLAYERS[a], B))[0];
    }
    this.changePitcher(side, pick);
  }
  relScore(P, B) { return P.stuff * 0.6 + P.ctrl * 0.4 + (B && this.batHand(B, P) === P.throws ? 4 : 0); }
  cpuManageOffense() { /* v1: no CPU pinch hitting yet */ }

  // ----- pre-pitch CPU strategy -----
  // returns {steal:[bases]} for the batting CPU and {pickoff:base} for the fielding CPU
  cpuPrePitch() {
    const out = { steal: [], pickoff: 0 }, r = this.rng;
    const bs = this.batSide(), fs = this.fieldSide();
    if (!this.human[bs]) {
      const r1 = this.bases[0], r2 = this.bases[1];
      const lead = this.score[bs] - this.score[fs];
      const late = this.inning >= this.innings && Math.abs(lead) >= 3;
      if (r1 && !r2 && !late && !(this.balls === 3 && this.strikes === 2 && this.outs === 2)) {
        const sp = PLAYERS[r1.pid].spd, C = PLAYERS[this.fld.def.C];
        const p = Math.max(0, sp - 56) * TUNE.stealRate * (1 + (55 - C.arm) / 120) * (this.strikes < 2 ? 1 : 0.7);
        if (r.next() < p) out.steal.push(1);
      } else if (r2 && !this.bases[2] && this.outs < 2 && !late) {
        const sp = PLAYERS[r2.pid].spd;
        if (r.next() < Math.max(0, sp - 70) * TUNE.stealRate * 0.5) out.steal.push(2);
      }
    }
    if (!this.human[fs] && this.bases[0] && !this.bases[1] && this.disengage < 2) {
      const sp = PLAYERS[this.bases[0].pid].spd;
      if (r.next() < TUNE.pickoffRate * (sp > 70 ? 1.6 : 0.6)) out.pickoff = 1;
    }
    return out;
  }
  // pickoff attempt. bigLead: runner took a big lead. Returns 'out'|'safe'|'balk'|'error'
  pickoff(base, bigLead) {
    const R = this.bases[base - 1]; if (!R) return 'none';
    const P = this.pitcher(), r = this.rng;
    this.disengage++;
    const third = this.disengage >= 3;
    let pOut = 0.025 + (bigLead ? 0.12 : 0) + (P.throws === 'L' && base === 1 ? 0.03 : 0) - (PLAYERS[R.pid].spd - 50) * 0.0004;
    if (r.next() < 0.012) { this.advanceAll(1, 'error'); this.errs[this.fieldSide()]++; this.log.push({ k: 'err', side: this.fieldSide(), pid: this.fld.def['1B'], how: 'pickoff' }); return 'error'; }
    if (r.next() < pOut) {
      this.bases[base - 1] = null; this.outs++;
      this.log.push({ k: 'po', pid: R.pid, pit: P.id, base, side: this.batSide(), inn: this.inning, half: this.half });
      if (this.outs >= 3) { this.needPA = true; this.endHalfNoPA(); }
      return 'out';
    }
    if (third) { this.advanceAll(1, 'balk'); this.log.push({ k: 'balk', pit: P.id }); return 'balk'; }
    return 'safe';
  }
  endHalfNoPA() { this.endHalf(); }
  advanceAll(n, why) {
    const b = this.bases, nb = [null, null, null], runs = [];
    for (let i = 2; i >= 0; i--) if (b[i]) { const t = i + n; if (t >= 3) runs.push(b[i]); else nb[t] = b[i]; }
    this.bases = nb;
    for (const r of runs) { if (why === 'error') r.earned = false; this.scoreRun(r); }
    this.checkWalkoff();
    return runs;
  }
  wildPitch(pitch) {
    // in the dirt or way off: chance the catcher can't block it
    if (!this.runnersOn()) return false;
    const C = PLAYERS[this.fld.def.C];
    const bad = pitch.z < 5 || Math.abs(pitch.x) > 21 || pitch.z > (this.zone().top + 18);
    if (!bad) return false;
    if (this.rng.next() < 0.17 - (C.def - 50) * 0.003) {
      const runs = this.advanceAll(1, 'wp');
      this.log.push({ k: 'wp', pit: this.fld.pitcher, runs: runs.length, side: this.fieldSide() });
      return true;
    }
    return false;
  }
  hbpCheck(pitch) {
    const B = this.batter(), hand = this.batHand(B, this.pitcher()), inside = hand === 'R' ? -1 : 1;
    const zn = this.zone();
    if (pitch.x * inside > 20.5 && pitch.z > 8 && pitch.z < zn.top + 16) return this.rng.next() < 0.75;
    return false;
  }
  // ABS challenge (CPU rule). Returns true if the CPU side challenges.
  cpuWantsChallenge(side, call, pitch) {
    if (!this.o.abs || this.challenges[side] <= 0 || this.human[side]) return false;
    const truth = pitch.strike ? 'S' : 'B';
    if (truth === call) return this.rng.next() < 0.03;
    const conf = Math.abs(pitch.edge);
    const lev = (this.inning >= this.innings ? 0.2 : 0) + (this.strikes === 2 || this.balls === 3 ? 0.25 : 0);
    const need = this.challenges[side] === 1 ? 0.9 : 0.5;
    return conf + lev * 2 > need && this.rng.next() < 0.75;
  }
  // returns true if overturned
  challenge(side, call, pitch) {
    if (this.challenges[side] <= 0) return false;
    const truth = pitch.strike ? 'S' : 'B';
    const ok = truth !== call;
    if (!ok) this.challenges[side]--;
    this.log.push({ k: 'abs', side, ok, inn: this.inning, half: this.half });
    return ok;
  }

  // ----- swing → result (shared by live and headless) -----
  // Returns {kind:'whiff'|'foul'|'play', play, flight, sw}
  contact(pitch, sw) {
    const res = this.resolveSwing(pitch, sw);
    if (res.kind !== 'contact') return { kind: res.kind, res };
    const fl = simFlight(res.ev, res.la, res.spray, this.park, this.env);
    const fair = classifyFair(fl);
    const play = new Play(this, { kind: 'bip', fl, fair, res, steals: sw.steals || [], bunt: sw.type === 'bunt' });
    if (!fair && !play.foulCatchable) return { kind: 'foul', res, fl, play: null };
    return { kind: 'play', res, fl, play };
  }
  // Steal play after a pitch that was not put in play
  stealPlay(steals, pitch) {
    return new Play(this, { kind: 'steal', steals, pitch });
  }
  // Commit a finished Play to the game state.
  commitPlay(pl) {
    const r = pl.result;
    if (pl.kind === 'steal') {
      for (const ev of r.stealEvents) this.log.push(Object.assign({ side: this.batSide(), pit: this.fld.pitcher, inn: this.inning, half: this.half }, ev));
      this.outs += r.outs;
      this.bases = r.bases;
      for (const x of r.runs) this.scoreRun(x);
      if (r.errors) this.errs[this.fieldSide()] += r.errors;
      this.checkWalkoff();
      if (!this.over && this.outs >= 3) { this.needPA = true; this.endHalf(); }
      return;
    }
    if (r.foulOut === false) return; // dead foul handled by caller
    this.outs += r.outs;
    this.bases = r.bases;
    let runs = r.runs;
    // walk-off: only the winning run counts unless it is a home run
    if (this.half === 1 && this.inning >= this.innings && r.res !== 'HR') {
      const need = this.score[0] - this.score[1] + 1;
      if (need > 0 && runs.length > need) runs = runs.slice(0, need);
    }
    for (const x of runs) this.scoreRun(x);
    if (r.errors) { this.errs[this.fieldSide()] += r.errors; for (const e of r.errList) this.log.push({ k: 'err', side: this.fieldSide(), pid: e }); }
    for (const ev of r.extra || []) this.log.push(Object.assign({ side: this.batSide(), pit: this.fld.pitcher, inn: this.inning, half: this.half }, ev));
    this.endPA(r.res, { rbi: r.rbi, outs: r.outs, bb: r.bb, desc: r.desc, fielder: r.fielder });
  }

  // ----- headless helpers -----
  simPitch() {
    this.beginPA();
    if (this.over) return;
    const pre = this.cpuPrePitch();
    if (pre.pickoff) { this.pickoff(pre.pickoff, false); if (this.needPA || this.over) return; }
    if (this.paPitches === 0 && this.cpuWantsIBB()) { this.intentionalWalk(); return; }
    const ch = this.cpuPitchChoice();
    const pitch = this.makePitch(ch, null);
    const steals = pre.steal;
    this.resolvePitch(pitch, Object.assign(this.cpuSwing(pitch), { steals }), steals);
  }
  // Shared resolution of a thrown pitch with a swing decision (CPU or human).
  // sw: {swing, type, tErr, dx, dz, guess, steals}; returns a descriptor the live layer can animate.
  preTake(pitch) { return { hbp: this.hbpCheck(pitch), call: this.umpCall(pitch) }; }
  // Shared resolution of a thrown pitch with a swing decision (CPU or human).
  // sw: {swing, type, tErr, dx, dz, guess}. pre: optional {hbp, call} decided earlier (ABS review).
  // In liveMode plays are returned unstepped: step them, then call finishLive(play).
  resolvePitch(pitch, sw, steals, pre) {
    steals = (steals || []).filter(b => this.bases[b - 1]);
    const live = this.liveMode;
    const runSteal = (base) => {
      const st = steals.filter(b => this.bases[b - 1]);
      if (!st.length || this.over || this.outs >= 3 || this.needPA && this.outs >= 3) return Object.assign(base, {});
      const pl = this.stealPlay(st, pitch);
      if (live) { base.stealPlay = pl; return base; }
      while (!pl.done) pl.step(); this.commitPlay(pl); base.steal = pl; return base;
    };
    if (this.o.clock && !this.human[0] && !this.human[1] && this.rng.next() < 0.002) {
      const pv = this.rng.next() < 0.6;
      this.applyCount(pv ? 'B' : 'C', pitch); return { kind: 'clock', who: pv ? 'pitcher' : 'batter' };
    }
    if (!sw.swing) {
      pre = pre || this.preTake(pitch);
      if (pre.hbp) { this.applyCount('H', pitch); return { kind: 'hbp' }; }
      const call = pre.call, dirt = pitch.z < 5;
      const wp = this.wildPitch(pitch);
      const end = this.applyCount(call === 'S' ? 'C' : 'B', pitch, { dirt }).end;
      const out = { kind: 'take', call, end, wp };
      if (!wp && (!end || end === 'K') && this.outs < 3) return runSteal(out);
      return out;
    }
    const c = this.contact(pitch, sw);
    if (c.kind === 'whiff') {
      const dirt = pitch.z < 5, wp = this.wildPitch(pitch);
      const end = this.applyCount('S', pitch, { dirt }).end;
      const out = { kind: 'whiff', end, res: c.res, wp };
      if (!wp && (!end || end === 'K') && this.outs < 3) return runSteal(out);
      return out;
    }
    if (c.kind === 'foul') { this.applyCount('F', pitch, { bunt: sw.type === 'bunt' }); return { kind: 'foul', res: c.res, fl: c.fl }; }
    this.log.push({ k: 'pitch', side: this.fieldSide(), pit: this.fld.pitcher, bat: this.batter().id, type: pitch.type, velo: Math.round(pitch.velo),
      x: +pitch.x.toFixed(1), z: +pitch.z.toFixed(1), call: 'X', inn: this.inning, half: this.half, b: this.balls, s: this.strikes });
    const pl = c.play;
    if (live) return { kind: 'play', play: pl, res: c.res };
    while (!pl.done) pl.step();
    return Object.assign({ play: pl, res: c.res }, this.finishLive(pl));
  }
  // Commit a play that was stepped to completion. Returns {kind:'foul'|'play'|'steal'}
  finishLive(pl) {
    if (pl.kind === 'steal') { this.commitPlay(pl); return { kind: 'steal' }; }
    if (pl.result.deadFoul) {
      const last = this.log[this.log.length - 1];
      if (last && last.k === 'pitch' && last.call === 'X') last.call = 'F';
      if (this.strikes < 2) this.strikes++;
      else if (pl.o.bunt) { this.strikes++; this.strikeout('S'); }
      return { kind: 'foul' };
    }
    this.commitPlay(pl);
    return { kind: 'play' };
  }
  cpuWantsIBB() {
    if (this.human[this.fieldSide()]) return false;
    const B = this.batter(), lead = this.score[this.fieldSide()] - this.score[this.batSide()];
    if (this.bases[0] || !(this.bases[1] || this.bases[2])) return false;
    if (this.inning < this.innings || Math.abs(lead) > 1 || this.outs === 2 && false) return false;
    const next = PLAYERS[this.bat.lineup[(this.bat.bi + 1) % 9].pid];
    return B.bat - next.bat > 14 && this.rng.next() < 0.5;
  }
}

// ---------------- Play (ball in play / steal) ----------------
// A fixed-step (60 Hz) simulation of fielders, runners and the ball. The live layer
// renders it as-is; the user's only input is userThrow(base, quality).
const DT = 1 / 60;
class Play {
  constructor(g, o) {
    this.g = g; this.o = o; this.kind = o.kind; this.t = 0; this.done = false; this.rng = g.rng;
    this.outsBefore = g.outs; this.outsMade = 0; this.runs = []; this.errList = []; this.events = []; this.extra = [];
    this.third = null; this.userSide = g.human[g.fieldSide()] && g.o.manualThrows;
    this.awaitUser = false; this.cutoff = false;
    const D = g.fld, B = g.batter(), P = g.pitcher();
    this.batterId = B.id;
    const hand = g.batHand(B, P);
    const spots = fieldSpots(g);
    const reactF = g.cpuFactor(g.fieldSide(), 'cpuReaction');
    this.F = POSN.map((pos, i) => {
      const pl = PLAYERS[D.def[pos]] || P;
      const sp = spots[pos];
      const of = i >= 6;
      return { i, pos, pl, x: sp[0], y: sp[1], tx: sp[0], ty: sp[1], home: sp.slice(),
        speed: 25 + (pl.spd - 50) * 0.05 + (pl.def - 50) * 0.04 + (of ? 1 : 0) - (pos === 'C' ? 2 : 0) - (pos === 'P' ? 1 : 0),
        react: ((of ? 0.6 : 0.4) - (pl.def - 50) * 0.002) * reactF, route: of ? 1.1 : 1.0, readyT: 0, down: 0, task: 'idle', anim: 'ready',
        transfer: of ? 1.0 : pos === 'C' ? 0.7 : pos === 'P' ? 0.62 : 0.52 - (pl.def - 50) * 0.003,
        throwV: (70 + (pl.arm || 60) * 0.25) * 1.4667 * 0.92, def: pl.def, arm: pl.arm || 60 };
    });
    for (const f of this.F) f.readyT = f.react;
    // runners
    this.runners = [];
    const steals = o.steals || [];
    for (let b = 1; b <= 3; b++) {
      const br = g.bases[b - 1]; if (!br) continue;
      const pl = PLAYERS[br.pid];
      const r = { pid: br.pid, pl, base: b, prog: b, target: b, state: 'stop', fps: 23 + pl.spd * 0.08, startT: 0, resp: br.resp, earned: br.earned, ghost: br.ghost, mustTag: false, stealing: steals.includes(b) };
      this.runners.push(r);
    }
    this.runners.forEach(r => {
      if (!r.stealing) return;
      const jump = 0.34 - (r.pl.spd - 50) * 0.003 + this.rng.gauss() * 0.07;
      const runT = Math.max(0, 1.36 + (o.pitch ? o.pitch.flight : 0.42) - jump); // time running when the ball reaches the plate
      r.prog = r.base + 11 / 90 + (runT * r.fps * 0.6) / 90; r.target = r.base + 1; r.state = 'run'; r.startT = -1;
    });
    if (this.kind === 'steal') {
      this.runners = this.runners.filter(r => r.stealing);
      this.ball = { st: 'held', f: this.F[1], x: 0, y: -2, z: 3, readyAt: 0.78 - (this.F[1].arm - 50) * 0.004 };
      this.F[1].hasBall = true;
      this.cover = { 1: this.F[2], 2: this.F[5], 3: this.F[4], 4: this.F[1] };
      for (const b of [2, 3]) { const f = this.cover[b]; const p = baseXY(b); f.tx = p[0]; f.ty = p[1]; f.x = lerp(f.x, p[0], 0.85); f.y = lerp(f.y, p[1], 0.85); f.task = 'cover'; f.readyT = 0; }
      this.stealEvents = [];
      return;
    }
    // ball in play
    this.fl = o.fl; this.fair = o.fair; this.res = o.res;
    this.ball = { st: 'path', path: this.fl, t0: 0, x: 0, y: 1.5, z: 3 };
    this.landSeen = false;
    if (this.fair) {
      const br = { pid: B.id, pl: B, base: 0, prog: 0, target: 1, state: 'run', fps: 23 + B.spd * 0.08 + (o.bunt ? 0.5 : 0), startT: 0.32 + (hand === 'L' ? -0.05 : 0), resp: D.pitcher, earned: true, isBatter: true };
      this.runners.push(br); this.batterR = br;
    }
    if (this.fair) for (const r of this.runners) if (!r.isBatter && !r.stealing) r.prog = r.base + (this.outsBefore === 2 ? 0.2 : 0.12);
    this.planChase(0);
    this.foulCatchable = !this.fair && this.icpt && this.icpt.air && this.icpt.margin > -0.05 && this.icpt.f.i <= 5 + 3;
    if (!this.fair && !this.foulCatchable) { this.result = { deadFoul: true }; this.done = false; this.deadFoul = true; }
    this.setCoverage();
    this.initialRunnerDecisions();
    // HR robbery chance at the wall
    if (this.fl.hr >= 0 && !this.fl.grd) {
      const i = this.fl.hr, z = this.fl.Z[i], ang = Math.atan2(this.fl.X[i], this.fl.Y[i]) / DEG, over = z - wallHeight(g.park, ang);
      let best = null;
      for (const f of this.F.slice(6)) { const tr = this.reachT(f, this.fl.X[i], this.fl.Y[i], 0); const m = i / 60 - tr; if (!best || m > best.m) best = { f, m }; }
      if (best && over < 1.6 && best.m > 0.05 && this.rng.next() < 0.45 * (best.f.def / 70)) {
        this.robbery = { f: best.f, i };
        this.icpt = { f: best.f, i, t: i / 60, margin: best.m, air: true, x: this.fl.X[i], y: this.fl.Y[i], rob: true };
        best.f.task = 'chase'; best.f.tx = this.fl.X[i]; best.f.ty = this.fl.Y[i];
      } else this.hrPlay = true;
    }
    if (this.fl.hr >= 0 && this.fl.grd) this.grdPlay = true;
    // infield fly
    if (this.fair && this.outsBefore < 2 && g.bases[0] && g.bases[1] && this.icpt && this.icpt.air && this.icpt.f.i <= 5 && this.res.la > 30 && this.icpt.margin > 0.6) {
      this.infieldFly = true; this.outBatter('IFF');
      for (const r of this.runners) if (!r.isBatter) { r.target = r.base; r.state = 'stop'; }
    }
  }
  // fielder reach time to a point from its current state
  reachT(f, x, y, now) {
    const d = hyp(x - f.x, y - f.y), start = Math.max(now, f.readyT, f.down);
    if (d < 1.5) return start;
    return start + d * f.route / f.speed + 0.22 * Math.min(1, d / 18);
  }
  planChase(fromT, exclude) {
    const fl = this.ball.st === 'path' ? this.ball.path : null; if (!fl) return;
    const t0 = this.ball.t0, startI = Math.max(0, Math.ceil((fromT - t0) * 60));
    let best = null;
    for (const f of this.F) {
      if (exclude && exclude.includes(f)) continue;
      if (f.pos === 'C' && this.fair && hyp(fl.X[Math.min(fl.n - 1, 40)], fl.Y[Math.min(fl.n - 1, 40)]) > 60 && fl.la < 50) continue;
      let cand = null, dive = null;
      const inf = f.i <= 5;
      for (let i = startI; i < fl.n; i += 1) {
        const z = fl.Z[i], x = fl.X[i], y = fl.Y[i];
        const air = fl.land < 0 || i < fl.land;
        if (z > (f.i >= 6 ? MODEL.catchZ + 0.5 : MODEL.catchZ - 0.6)) continue;
        if (inf && !air && hyp(x, y) > 175) break;
        if (fl.hr >= 0 && i >= fl.hr) break;
        if (fl.out >= 0 && i >= fl.out) break;
        const tb = t0 + i / 60, tr = this.reachT(f, x, y, fromT), m = tb - tr;
        if (m >= 0) { cand = { f, i, t: tb, margin: m, air, x, y }; break; }
        if (!dive && m >= -(inf ? 0.14 : 0.2)) dive = { f, i, t: tb, margin: m, air, x, y };
      }
      if (dive && (!cand || cand.t - dive.t > 0.35)) cand = dive;
      if (!cand && fl.hr < 0 && fl.out < 0) {
        const e = fl.n - 1, tr = this.reachT(f, fl.X[e], fl.Y[e], fromT);
        cand = { f, i: e, t: Math.max(tr, t0 + e / 60), margin: 0.5, air: false, x: fl.X[e], y: fl.Y[e], rest: true };
      }
      if (cand && (!best || cand.t < best.t - 0.02 || (Math.abs(cand.t - best.t) <= 0.02 && cand.margin > best.margin))) best = cand;
    }
    this.icpt = best;
    for (const f of this.F) if (f.task === 'chase') f.task = 'idle';
    if (best) { best.f.task = 'chase'; best.f.tx = best.x; best.f.ty = best.y; }
  }
  setCoverage() {
    const ch = this.icpt ? this.icpt.f : null, F = this.F, bx = this.fl ? this.fl.X[Math.min(this.fl.n - 1, 30)] : 0;
    const c = {};
    c[1] = ch === F[2] ? F[0] : F[2];
    c[2] = bx > 0 ? (ch === F[5] ? F[3] : F[5]) : (ch === F[3] ? F[5] : F[3]);
    if (c[2] === ch) c[2] = ch === F[5] ? F[3] : F[5];
    c[3] = ch === F[4] ? F[5] : F[4];
    if (c[3] === c[2]) c[3] = F[0];
    c[4] = ch === F[1] ? F[0] : F[1];
    this.cover = c;
    for (const b of [1, 2, 3, 4]) { const f = c[b]; if (f === ch) continue; const p = baseXY(b); f.tx = p[0] + (b === 1 ? 2 : 0); f.ty = p[1] + (b === 4 ? -2 : 0); f.task = 'cover'; f.base = b; }
    for (const f of F) if (f.task === 'idle' && f.i >= 6 && this.icpt) { f.tx = lerp(f.x, this.icpt.x, 0.5); f.ty = lerp(f.y, this.icpt.y, 0.5); f.task = 'backup'; }
  }
  forced(r) {
    if (r.state === 'out') return false;
    if (r.isBatter) return true;
    if (this.kind === 'steal') return false;
    const behind = r.base === 1 ? this.batterR : this.runners.find(x => x.base === r.base - 1 && !x.isBatter);
    if (!behind) return false;
    return this.forced(behind) && behind.state !== 'out';
  }
  aheadOf(r) { // nearest runner ahead still active
    let a = null;
    for (const x of this.runners) if (x !== r && x.state !== 'out' && x.state !== 'scored' && x.prog > r.prog && (!a || x.prog < a.prog)) a = x;
    return a;
  }
  initialRunnerDecisions() {
    if (!this.fair) { for (const r of this.runners) if (!r.isBatter && !r.stealing) { r.target = r.base; r.state = 'stop'; } else if (r.stealing) { r.target = r.base; r.state = 'run'; r.mustTag = false; } return; }
    const two = this.outsBefore === 2, ic = this.icpt;
    const airCatch = ic && ic.air && ic.margin >= -0.05;
    const toOF = ic && ic.f.i >= 6;
    const right = ic ? ic.x > 0 : false;
    const ordered = this.runners.filter(r => !r.isBatter).sort((a, b) => b.base - a.base);
    for (const r of ordered) {
      if (two) { r.target = r.base + 1; r.state = 'run'; continue; }
      if (airCatch) {
        if (ic.margin >= 0.3) { if (!r.stealing) { r.target = r.base; r.state = 'stop'; } else { r.target = r.base; r.state = 'run'; } }
        else { r.target = r.base + 0.45; r.state = 'run'; }
        continue;
      }
      if (this.forced(r) || r.stealing) { r.target = r.base + 1; r.state = 'run'; continue; }
      if (toOF || (r.base === 2 && right)) { r.target = r.base + 1; r.state = 'run'; continue; }
      r.target = r.base; r.state = 'stop';
    }
    this.decideAdvances();
  }
  runnerTime(r, base) {
    const d = Math.abs(base - r.prog) * 90;
    const wait = r.state === 'run' ? Math.max(0, r.startT - this.t) : 0.22;
    return wait + d / r.fps;
  }
  defenseTime(base) {
    const p = baseXY(base), b = this.ball;
    if (b.st === 'held') { const f = b.f; return Math.max(0, b.readyAt - this.t) + this.throwT(f, hyp(p[0] - f.x, p[1] - f.y)); }
    if (b.st === 'throw') { const th = b.th; const q = baseXY(th.base); return Math.max(0, th.t1 - this.t) + 0.3 + this.throwT(th.recv, hyp(p[0] - q[0], p[1] - q[1])); }
    if (b.st === 'path' && this.icpt) { const ic = this.icpt; return Math.max(0, ic.t - this.t) + ic.f.transfer + this.throwT(ic.f, hyp(p[0] - ic.x, p[1] - ic.y)); }
    return 9;
  }
  throwT(f, d) { return d < 3 ? 0 : d / f.throwV + 0.05 + (d > 140 ? (d - 140) * 0.0045 : 0) + (d > 210 ? 0.35 : 0); }
  canGo(r, nb) {
    if (nb > 4) return false;
    const a = this.aheadOf(r);
    if (a && nb !== 4 && Math.ceil(a.target) <= nb) return false;
    const tR = this.runnerTime(r, nb), tD = this.defenseTime(nb);
    const two = this.outsBefore + this.outsMade >= 2;
    let m = two ? 0.25 : 0.65;
    if (nb === 4) m = two ? 0.2 : 0.75;
    if (r.isBatter && nb === 2) m -= 0.2;
    if (r.isBatter && nb === 3) m += 0.65;
    if (nb === 3 && r.base === 2 && !two && r.isBatter !== true) m += 0.05;
    m += this.rng.gauss() * 0.06;
    return tR + m < tD;
  }
  decideAdvances(only) {
    const list = (only ? [only] : this.runners.slice().sort((a, b) => b.prog - a.prog)).filter(r => r.state !== 'out' && r.state !== 'scored');
    for (const r of list) {
      if (r.mustTag) continue;
      if (this.ball.st === 'path' && this.icpt && this.icpt.air && this.icpt.margin > -0.05 && !this.landSeen && this.outsBefore + this.outsMade < 2) continue;
      let T = Math.ceil(r.target - 1e-6);
      if (r.target !== T && (this.landSeen || this.ball.st !== 'path')) { r.target = T; r.state = 'run'; }
      if (this.forced(r) && r.target < r.base + 1) { r.target = r.base + 1; r.state = 'run'; }
      let guard = 0;
      while (guard++ < 3 && Math.abs(r.target - Math.round(r.target)) < 1e-6 && this.canGo(r, Math.round(r.target) + 1)) {
        r.target = Math.round(r.target) + 1; r.state = 'run';
      }
    }
  }
  outBatter(how) {
    const br = this.batterR; if (!br || br.state === 'out') return;
    br.state = 'out'; this.addOut(br, how, true);
  }
  addOut(r, how, batterBefore1) {
    this.outsMade++;
    this.events.push({ k: 'out', pid: r.pid, how, t: this.t });
    if (this.outsBefore + this.outsMade >= 3 && !this.third) this.third = { t: this.t, force: how === 'force' || (r.isBatter && r.prog < 1) || batterBefore1 };
  }
  fielderWithBallAt(base) {
    const b = this.ball; if (b.st !== 'held') return null;
    const p = baseXY(base); return hyp(b.f.x - p[0], b.f.y - p[1]) < 4 ? b.f : null;
  }
  checkOutsAt(base, f) {
    for (const r of this.runners) {
      if (r.state === 'out' || r.state === 'scored') continue;
      if (Math.round(r.target) !== base || Math.abs(r.target - base) > 1e-6) continue;
      if (Math.abs(r.prog - base) < 1e-6 && r.state === 'stop') continue;
      const remaining = Math.abs(base - r.prog) * 90 / r.fps + (r.state === 'run' ? Math.max(0, r.startT - this.t) : 0);
      const forced = this.forced(r) || r.mustTag;
      const need = forced ? 0.0 : 0.12 + this.rng.gauss() * 0.05;
      if (remaining > need) {
        const how = forced ? (r.mustTag ? 'doubled' : 'force') : 'tag';
        r.state = 'out';
        this.addOut(r, how, r.isBatter && r.prog < 1);
        if (r.stealing && this.kind === 'steal') this.stealEvents.push({ k: 'cs', pid: r.pid, base });
        this.events.push({ k: 'putout', base, f: f.pl.id });
        if (r.isBatter) for (const x of this.runners) if (x !== r && !x.mustTag && x.state === 'run' && x.target > x.base + 1 - 1e-6) {/* forces lifted */}
        this.decideAdvances();
        return true;
      }
    }
    return false;
  }
  // ---- defense decisions ----
  aiThrow() {
    const b = this.ball, h = b.f;
    let best = null;
    for (const r of this.runners) {
      if (r.state !== 'run') continue;
      const base = Math.round(r.target);
      if (Math.abs(r.target - base) > 1e-6 || base < 1) continue;
      if (base < r.prog && !r.mustTag) continue;
      const p = baseXY(base), d = hyp(p[0] - h.x, p[1] - h.y);
      const self = d < 16;
      const recv = this.cover[base] || this.F[1];
      let tt = self ? d / h.speed : this.throwT(h, d);
      if (!self) tt = Math.max(tt, this.reachT(recv, p[0], p[1], this.t) - this.t);
      const tr = this.runnerTime(r, base);
      const need = this.forced(r) || r.mustTag ? 0.04 : 0.16;
      const m = tr - tt - need;
      const val = base * 10 + (r.isBatter ? 0 : 1);
      if (m > (this.kind === 'steal' ? -0.5 : 0.02)) if (!best || val > best.val && m > 0.1 || (val <= best.val && best.m < 0.1 && m > best.m)) best = { r, base, m, self, val };
    }
    if (best) { if (best.self) this.runWithBall(best.base); else this.throwTo(best.base); return true; }
    // outfield: get it back to the infield (cutoff)
    if (hyp(h.x, h.y) > 150) {
      let lead = null; for (const r of this.runners) if (r.state === 'run' && (!lead || r.target > lead.target)) lead = r;
      const base = lead ? Math.min(4, Math.ceil(lead.target)) : 2;
      this.throwTo(base, true); return true;
    }
    return false;
  }
  runWithBall(base) { const h = this.ball.f, p = baseXY(base); h.tx = p[0]; h.ty = p[1]; h.task = 'carry'; this.ball.carryTo = base; }
  throwTo(base, relay, q) {
    const b = this.ball, h = b.f, p = baseXY(base);
    const recv = base === 4 ? (this.cover[4] || this.F[1]) : (this.cover[base] || this.F[2]);
    const d = hyp(p[0] - h.x, p[1] - h.y);
    let speedMul = q && q.speedMul || 1, err = q ? q.errChance : 0.024 + Math.max(0, 60 - h.arm) * 0.0003 + (d > 150 ? 0.006 : 0);
    if (relay) err *= 0.5;
    const t1 = Math.max(this.t + this.throwT(h, d) / speedMul, this.reachT(recv, p[0], p[1], this.t));
    h.hasBall = false; h.anim = 'throw'; h.animT = this.t;
    const bR = this.batterR;
    if (bR && this.hitBase == null && bR.state !== 'out' && !(bR.isBatter && Math.round(bR.target) === base)) this.hitBase = Math.max(1, Math.floor(bR.target + 1e-6));
    this.ball = { st: 'throw', th: { from: [h.x, h.y], to: [p[0], p[1]], base, t0: this.t, t1, recv, thrower: h, err: this.rng.next() < err, relay }, x: h.x, y: h.y, z: 5 };
    this.events.push({ k: 'throw', base, f: h.pl.id, t: this.t });
    this.decideAdvances();
  }
  userThrow(base, q) {
    if (this.ball.st !== 'held' || !this.userSide) return false;
    const h = this.ball.f, p = baseXY(base);
    if (hyp(p[0] - h.x, p[1] - h.y) < 14 && !(q && q.forceThrow)) this.runWithBall(base);
    else this.throwTo(base, false, q);
    this.awaitUser = false; this.userDecided = true;
    return true;
  }
  // ---- main step ----
  step() {
    if (this.done) return;
    const t = this.t = this.t + DT;
    const b = this.ball;
    if (this.deadFoul) {
      b.x = this.fl.X[Math.min(this.fl.n - 1, Math.round(t * 60))]; b.y = this.fl.Y[Math.min(this.fl.n - 1, Math.round(t * 60))]; b.z = this.fl.Z[Math.min(this.fl.n - 1, Math.round(t * 60))];
      if (t > 1.1) this.finish();
      return;
    }
    // ---- ball ----
    if (b.st === 'path') {
      const fl = b.path, i = Math.min(fl.n - 1, Math.round((t - b.t0) * 60));
      b.x = fl.X[i]; b.y = fl.Y[i]; b.z = fl.Z[i];
      if (!this.landSeen && fl.land >= 0 && i >= fl.land && b.path === this.fl) { this.landSeen = true; this.events.push({ k: 'land', t }); this.decideAdvances(); }
      if (this.hrPlay && i >= fl.hr) { this.homeRun(); }
      else if (this.grdPlay && i >= fl.hr) { this.groundRule(); }
      else if (this.icpt && t >= this.icpt.t - 1e-9) this.resolveCatch();
    } else if (b.st === 'held') {
      const h = b.f; b.x = h.x; b.y = h.y; b.z = 4;
      if (b.carryTo && hyp(h.x - baseXY(b.carryTo)[0], h.y - baseXY(b.carryTo)[1]) < 2.5) {
        const base = b.carryTo; b.carryTo = 0; h.task = 'idle';
        this.checkOutsAt(base, h); b.readyAt = Math.max(b.readyAt, t + 0.25);
      }
      if (!b.carryTo && t >= b.readyAt) {
        const anyRunning = this.runners.some(r => r.state === 'run');
        if (this.userSide && !this.userDecided) {
          this.awaitUser = true;
          if (!anyRunning) { if (t - b.readyAt > 0.4) this.finish(); }
          else if (t - b.readyAt > (this.g.o.autoThrowDelay || 1.4)) { this.awaitUser = false; if (!this.aiThrow()) this.finish(); }
        } else if (!b.decided) {
          b.decided = true;
          if (!this.aiThrow() && !anyRunning) b.idleSince = t;
        } else if (!anyRunning) {
          if (!b.idleSince) b.idleSince = t;
          if (t - b.idleSince > 0.35) this.finish();
        } else { b.idleSince = 0; if (this.aiThrowAgain(t)) {} }
      }
    } else if (b.st === 'throw') {
      const th = b.th, f = clamp((t - th.t0) / Math.max(0.05, th.t1 - th.t0), 0, 1);
      b.x = lerp(th.from[0], th.to[0], f); b.y = lerp(th.from[1], th.to[1], f); b.z = 5 + Math.sin(f * Math.PI) * Math.min(14, hyp(th.to[0] - th.from[0], th.to[1] - th.from[1]) * 0.06);
      if (t >= th.t1) {
        if (th.err) this.throwError(th);
        else {
          const recv = th.recv; recv.x = th.to[0]; recv.y = th.to[1];
          this.ball = { st: 'held', f: recv, readyAt: t + (th.relay ? 0.45 : 0.38), x: recv.x, y: recv.y, z: 4 };
          recv.hasBall = true; recv.anim = 'catch'; recv.animT = t;
          this.checkOutsAt(th.base, recv);
          this.decideAdvances();
        }
      }
    } else if (b.st === 'dead') {
      if (t >= b.until) this.finish();
    }
    // ---- fielders ----
    for (const f of this.F) {
      if (t < f.readyT || t < f.down) continue;
      if (b.st === 'held' && b.f === f && !b.carryTo) continue;
      const dx = f.tx - f.x, dy = f.ty - f.y, d = hyp(dx, dy);
      if (d > 0.3) { const s = Math.min(d, f.speed * DT); f.x += dx / d * s; f.y += dy / d * s; f.moving = true; } else f.moving = false;
    }
    // ---- runners ----
    for (const r of this.runners) {
      if (r.state !== 'run' || t < r.startT) continue;
      const dir = Math.sign(r.target - r.prog);
      if (dir === 0) { r.state = 'stop'; continue; }
      const acc = r.startT >= 0 ? clamp(0.5 + (t - r.startT) * 1.1, 0.5, 1) : 1;
      const step = r.fps / 90 * DT * acc * (this.hrPlay ? 0.75 : 1);
      if (Math.abs(r.target - r.prog) <= step) {
        const base = r.target;
        if (Number.isInteger(base) && base >= 1 && base <= 3 && dir > 0) {
          const f = this.fielderWithBallAt(base);
          if (f && (this.forced(r) || r.mustTag || true)) { r.state = 'out'; this.addOut(r, this.forced(r) ? 'force' : 'tag', r.isBatter && r.prog < 1); if (r.stealing && this.kind === 'steal') this.stealEvents.push({ k: 'cs', pid: r.pid, base }); continue; }
        }
        r.prog = base;
        if (base >= 4) { r.state = 'scored'; this.runs.push({ r, t }); continue; }
        r.state = Number.isInteger(base) ? 'stop' : 'stop';
        if (r.mustTag && Math.abs(r.prog - r.base) < 1e-6) { r.mustTag = false; if (this.outsBefore + this.outsMade < 3 && this.canGo(r, r.base + 1)) { r.target = r.base + 1; r.state = 'run'; r.startT = t + 0.15; } }
        else if (Number.isInteger(base) && !this.hrPlay) this.decideAdvances(r);
      } else r.prog += dir * step;
    }
    if (this.outsBefore + this.outsMade >= 3) { if (!this.endAt) this.endAt = t + 0.6; }
    if (this.endAt && t >= this.endAt) this.finish();
    if (t > 30) this.finish();
  }
  aiThrowAgain() {
    if (this.userSide && !this.awaitUser && this.userDecided) { this.userDecided = false; return false; }
    const b = this.ball;
    if (b.st === 'held' && !b.retry) { b.retry = true; return this.aiThrow(); }
    return false;
  }
  resolveCatch() {
    const ic = this.icpt, f = ic.f, b = this.ball, r = this.rng;
    this.icpt = null;
    f.x = ic.x; f.y = ic.y;
    let p;
    if (ic.rob) p = 0.55;
    else if (ic.air) p = ic.margin >= 0.5 ? 0.99 : ic.margin >= 0 ? 0.95 + 0.08 * ic.margin : 0.42 + 2.8 * ic.margin;
    else p = ic.rest ? 0.998 : ic.margin >= 0.25 ? 0.97 : ic.margin >= 0 ? 0.93 : 0.5 + 2.2 * ic.margin;
    p = clamp(p + (f.def - 50) * 0.0012, 0.02, 0.998);
    const caught = r.next() < p;
    f.anim = ic.margin < 0 ? 'dive' : ic.air ? 'catch_high' : 'field'; f.animT = this.t;
    if (caught) {
      f.hasBall = true;
      if (ic.air && !this.landSeen) {
        this.events.push({ k: 'catch', f: f.pl.id, pos: f.pos, air: true, dive: ic.margin < 0, rob: !!ic.rob, t: this.t });
        if (ic.rob) { this.hrPlay = false; this.robbed = true; }
        if (!this.infieldFly) this.outBatter(this.fair ? 'fly' : 'foulfly');
        // runners: back to base / tag up
        for (const x of this.runners) {
          if (x.isBatter || x.state === 'out' || x.state === 'scored') continue;
          if (x.prog > x.base + 1e-6 || (x.state === 'run' && x.target > x.base)) { x.target = x.base; x.state = 'run'; x.mustTag = true; x.startT = this.t + 0.15; }
          else if (this.outsBefore + this.outsMade < 3 && this.fair) {
            this.ball = { st: 'held', f, readyAt: this.t + f.transfer, x: f.x, y: f.y, z: 4 };
            if (this.canGo(x, x.base + 1)) { x.target = x.base + 1; x.state = 'run'; x.startT = this.t + 0.1; x.tagged = true; }
          }
        }
        this.ball = { st: 'held', f, readyAt: this.t + f.transfer + (ic.margin < 0 ? 0.5 : 0), x: f.x, y: f.y, z: 4 };
        if (!this.fair) { this.ball.readyAt = this.t + 0.4; }
        this.decideAdvances();
      } else {
        this.events.push({ k: 'field', f: f.pl.id, pos: f.pos, dive: ic.margin < 0, t: this.t });
        this.ball = { st: 'held', f, readyAt: this.t + f.transfer + (ic.margin < 0 ? 0.45 : 0), x: f.x, y: f.y, z: 4 };
        this.fieldedBy = f;
        this.decideAdvances();
      }
      return;
    }
    // not caught
    const routine = ic.margin >= 0.25;
    if (routine || (ic.margin >= 0 && ic.air)) {
      this.errList.push(f.pl.id); this.errOnBatter = this.errOnBatter || (this.batterR && this.batterR.prog < 1); this.events.push({ k: 'error', f: f.pl.id, how: 'drop', t: this.t });
      this.ball = { st: 'held', f, readyAt: this.t + f.transfer + 0.9, x: f.x, y: f.y, z: 2 };
      this.landSeen = true; this.decideAdvances(); return;
    }
    // dive / reach miss: ball continues, another fielder chases
    f.down = this.t + 0.9;
    this.events.push({ k: 'miss', f: f.pl.id, t: this.t });
    this.planChase(this.t + 1 / 60, [f]);
    if (this.icpt) this.decideAdvances();
  }
  throwError(th) {
    this.errList.push(th.thrower.pl.id); this.events.push({ k: 'error', f: th.thrower.pl.id, how: 'throw', t: this.t });
    if (this.batterR && this.batterR.prog < 1) this.errOnBatter = true;
    const dx = th.to[0] - th.from[0], dy = th.to[1] - th.from[1], d = hyp(dx, dy) || 1;
    const sp = 40 + this.rng.next() * 25, ang = Math.atan2(dx, dy) + this.rng.gauss() * 0.4;
    const fl = rollPath(th.to[0], th.to[1], Math.sin(ang) * sp, Math.cos(ang) * sp, this.g.park);
    th.recv.down = this.t + 0.5;
    this.ball = { st: 'path', path: fl, t0: this.t, x: th.to[0], y: th.to[1], z: 1 };
    this.landSeen = true;
    for (const f of this.F) f.readyT = Math.min(f.readyT, this.t);
    this.planChase(this.t, [th.recv]);
    for (const r of this.runners) if (r.mustTag) r.mustTag = false;
    this.decideAdvances();
  }
  homeRun() {
    this.hrDone = true; this.hrPlay = false;
    this.events.push({ k: 'hr', t: this.t, dist: Math.round(hyp(this.fl.X[this.fl.hr], this.fl.Y[this.fl.hr]) + 18) });
    for (const r of this.runners) { if (r.state === 'out') continue; r.target = 4; r.state = 'run'; r.mustTag = false; }
    this.ball = { st: 'dead', until: this.t + 2.2, x: this.ball.x, y: this.ball.y, z: this.ball.z };
    this.isHR = true;
  }
  groundRule() {
    this.grdPlay = false; this.isGRD = true;
    this.events.push({ k: 'grd', t: this.t });
    for (const r of this.runners) { if (r.state === 'out') continue; r.target = Math.min(4, (r.isBatter ? 0 : r.base) + 2); r.state = 'run'; r.mustTag = false; r.startT = Math.min(r.startT, this.t); }
    this.ball = { st: 'dead', until: this.t + 1.6, x: this.ball.x, y: this.ball.y, z: 0 };
  }
  finish() {
    if (this.done) return;
    this.done = true;
    if (this.deadFoul) { this.result = { deadFoul: true }; return; }
    const g = this.g, R = this.runners;
    if (this.isHR) for (const r of R) if (r.state !== 'out' && r.state !== 'scored') { r.state = 'scored'; r.prog = 4; this.runs.push({ r, t: this.t }); }
    if (this.isGRD) for (const r of R) if (r.state !== 'out' && r.state !== 'scored') { r.prog = r.target; if (r.prog >= 4) { r.state = 'scored'; this.runs.push({ r, t: this.t }); } else r.state = 'stop'; }
    // snap runners still between bases (only if inning continues)
    const bases = [null, null, null];
    if (this.outsBefore + this.outsMade < 3) {
      const act = R.filter(r => r.state !== 'out' && r.state !== 'scored').sort((a, b) => b.prog - a.prog);
      for (const r of act) {
        let base = Number.isInteger(r.prog) ? r.prog : (r.target > r.prog ? Math.floor(r.prog) : Math.floor(r.prog));
        if (r.target > r.prog && !Number.isInteger(r.prog) && r.target - r.prog < 0.15) base = Math.ceil(r.prog);
        if (base >= 4) { r.state = 'scored'; this.runs.push({ r, t: this.t }); continue; }
        if (base < 1) base = 1;
        while (base <= 3 && bases[base - 1]) base--;
        if (base < 1) { base = 1; }
        r.prog = base;
        bases[base - 1] = { pid: r.pid, resp: r.resp, earned: r.earned !== false && !this.errOnBatter || !r.isBatter && r.earned !== false };
        if (r.isBatter && this.errOnBatter) bases[base - 1].earned = false;
      }
    }
    // runs that count
    let runs = this.runs.slice().sort((a, b) => a.t - b.t);
    if (this.third) runs = this.third.force ? [] : runs.filter(x => x.t <= this.third.t);
    const errs = this.errList.length;
    const runObjs = runs.map(x => ({ pid: x.r.pid, resp: x.r.resp || g.fld.pitcher, earned: x.r.earned !== false && !(x.r.isBatter && this.errOnBatter) && !x.r.ghost }));
    if (errs) for (const ro of runObjs) if (this.events.findIndex(e => e.k === 'error') >= 0 && this.events.find(e => e.k === 'error').t < (runs.find(x => x.r.pid === ro.pid) || { t: 0 }).t) ro.earned = false;
    if (this.kind === 'steal') {
      const ev = this.stealEvents.slice();
      for (const r of R) if (r.stealing && r.state !== 'out') ev.push({ k: 'sb', pid: r.pid, base: Math.min(4, r.base + 1) });
      this.result = { outs: this.outsMade, bases, runs: runObjs, stealEvents: ev, errors: errs };
      return;
    }
    // classification
    const br = this.batterR, bb = { ev: Math.round(this.res.ev), la: Math.round(this.res.la), spray: Math.round(this.res.spray),
      dist: Math.round(this.fl.land >= 0 ? hyp(this.fl.X[this.fl.land], this.fl.Y[this.fl.land]) : (this.fl.hr >= 0 ? hyp(this.fl.X[this.fl.hr], this.fl.Y[this.fl.hr]) + 15 : 0)),
      type: this.res.la < 10 ? 'GB' : this.res.la < 25 ? 'LD' : this.res.la < 50 ? 'FB' : 'PU', x: Math.round(this.fl.X[this.fl.land >= 0 ? this.fl.land : this.fl.n - 1]), y: Math.round(this.fl.Y[this.fl.land >= 0 ? this.fl.land : this.fl.n - 1]) };
    const first = this.events.find(e => e.k === 'catch' || e.k === 'field');
    const fielder = first ? first.f : null;
    let res, rbi = runObjs.length;
    const outsOnPlay = this.outsMade;
    const otherOut = this.events.some(e => e.k === 'out' && e.pid !== this.batterId);
    if (this.isHR) res = 'HR';
    else if (!br || br.state === 'out') {
      const how = (this.events.find(e => e.k === 'out' && e.pid === this.batterId) || {}).how;
      if (how === 'IFF') res = 'IFF';
      else if (how === 'fly' || how === 'foulfly') res = bb.type === 'PU' ? 'PO' : bb.type === 'LD' ? 'LO' : 'FO';
      else res = 'GO';
      if (outsOnPlay >= 2) res = (res === 'GO' ? 'GDP' : res === 'IFF' ? 'IFF' : 'DP');
      if ((res === 'FO' || res === 'LO') && runObjs.length && this.outsBefore < 2 && this.fair) res = 'SF';
      if (this.o.bunt && res === 'GO' && runObjs.length + (otherOut ? 0 : 1) && !otherOut && this.runners.some(r => !r.isBatter && r.state !== 'out')) res = 'SH';
      if (res === 'GDP' || res === 'DP') rbi = 0;
    } else {
      let base = br.state === 'scored' ? 4 : Math.round(br.prog);
      if (this.hitBase != null && !this.isHR) base = Math.min(base, this.hitBase);
      if (this.errOnBatter) { res = 'ROE'; rbi = 0; }
      else if (otherOut && (this.events.some(e => e.k === 'out' && e.how === 'force') || (first && first.k === 'field' && ['P', 'C', '1B', '2B', '3B', 'SS'].includes(first.pos)))) res = 'FC';
      else res = base >= 4 ? 'HR' : base === 3 ? '3B' : base === 2 ? (this.isGRD ? '2B' : '2B') : '1B';
      if (res === 'HR' && !this.isHR) res = 'HR';
      if (errs && res !== 'ROE' && res !== 'FC') {
        // extra bases on errors do not count as hits beyond where the batter was when the error happened
        const errT = this.events.find(e => e.k === 'error').t;
        if (br.prog >= 2 && errT < 2.0) res = '1B';
      }
      if (res === 'FC' && outsOnPlay === 0) res = 'FC';
    }
    const extra = [];
    this.result = { res, rbi, outs: outsOnPlay, bases, runs: runObjs, bb, errors: errs, errList: this.errList.slice(), fielder, extra,
      desc: describePlay(res, bb, fielder, this) };
  }
}
function fieldSpots(g) {
  const B = g.batter(), P = g.pitcher(), hand = g.batHand(B, P), shade = hand === 'L' ? 5 : -5, cf = g.park.cf / 400;
  const sp = { P: [0, 57], C: [0, -3], '1B': pol(108, 37 + shade * 0.3), '2B': pol(148, 15 + shade * 0.8), SS: pol(148, -15 + shade * 0.8),
    '3B': pol(110, -36 + shade * 0.3), LF: pol(292 * cf, -29 + shade), CF: pol(318 * cf, shade * 0.8), RF: pol(292 * cf, 29 + shade) };
  if (g.bases[2] && g.outs < 2 && g.inning >= g.innings - 1 && Math.abs(g.score[0] - g.score[1]) <= 1) { // infield in
    for (const k of ['1B', '2B', 'SS', '3B']) { const v = sp[k], d = Math.hypot(v[0], v[1]); sp[k] = [v[0] * 0.82, v[1] * 0.82]; }
  }
  return sp;
}
function pol(d, a) { return [d * Math.sin(a * DEG), d * Math.cos(a * DEG)]; }
function rollPath(x, y, vx, vy, park) {
  const X = [], Y = [], Z = [];
  for (let i = 0; i < 60 * 6; i++) {
    const hs = hyp(vx, vy), dec = 22 / 60;
    if (hs <= dec) { vx = vy = 0; } else { vx -= vx / hs * dec; vy -= vy / hs * dec; }
    x += vx / 60; y += vy / 60;
    if (y < -50) { y = -50; vy = -vy * 0.3; }
    const r = hyp(x, y), ang = Math.atan2(x, y) / DEG;
    if (Math.abs(ang) <= 45 && r > fenceDist(park, ang)) { x *= 0.99; y *= 0.99; vx = -vx * 0.3; vy = -vy * 0.3; }
    X.push(x); Y.push(y); Z.push(0);
    if (vx === 0 && vy === 0) break;
  }
  return { X, Y, Z, n: X.length, land: 0, hr: -1, out: -1 };
}
function sprayWord(s) { return s < -30 ? 'down the left-field line' : s < -15 ? 'to left' : s < -6 ? 'to left-center' : s <= 6 ? 'up the middle' : s <= 15 ? 'to right-center' : s <= 30 ? 'to right' : 'down the right-field line'; }
function describePlay(res, bb, fielderId, pl) {
  const fp = fielderId ? PLAYERS[fielderId] : null, fpos = fp ? (pl.F.find(f => f.pl.id === fielderId) || {}).pos : '';
  const dir = sprayWord(bb.spray);
  switch (res) {
    case 'HR': return `homers ${dir}, ${bb.dist} ft`;
    case '3B': return `triples ${dir}`;
    case '2B': return pl.isGRD ? `ground-rule double ${dir}` : `doubles ${dir}`;
    case '1B': return bb.type === 'GB' ? `singles on a grounder ${dir}` : bb.type === 'LD' ? `lines a single ${dir}` : `bloops a single ${dir}`;
    case 'GO': return `grounds out to ${fpos || 'the infield'}`;
    case 'GDP': return `grounds into a double play`;
    case 'DP': return `lines into a double play`;
    case 'FO': return `flies out to ${fpos || 'the outfield'}${pl.robbed ? ' (robbed at the wall!)' : ''}`;
    case 'LO': return `lines out to ${fpos}`;
    case 'PO': return `pops out to ${fpos}`;
    case 'IFF': return `pops up, infield fly, out`;
    case 'SF': return `hits a sacrifice fly to ${fpos}`;
    case 'SH': return `lays down a sacrifice bunt`;
    case 'FC': return `reaches on a fielder's choice`;
    case 'ROE': return `reaches on an error by the ${fpos || 'defense'}`;
  }
  return res;
}

// ---------------- box score (derived from the log) ----------------
function boxScore(g) {
  const bat = {}, pit = {}, side = [{ order: [], pitchers: [] }, { order: [], pitchers: [] }];
  const B = id => bat[id] || (bat[id] = { id, ab: 0, r: 0, h: 0, rbi: 0, bb: 0, k: 0, d: 0, t: 0, hr: 0, sb: 0, cs: 0, pa: 0 });
  const Pp = id => pit[id] || (pit[id] = { id, outs: 0, h: 0, r: 0, er: 0, bb: 0, k: 0, hr: 0, pc: 0, st: 0, bf: 0 });
  for (const s of [0, 1]) for (const sl of g.teams[s].team.lineup) side[s].order.push([sl]);
  const lineRuns = [[], []], hits = [0, 0], errs = [0, 0], lob = [0, 0];
  let cur = [null, null];
  for (const e of g.log) {
    if (e.k === 'sub') {
      if (e.type === 'SP' || e.type === 'P') { Pp(e.in); side[e.side].pitchers.push(e.in); cur[e.side] = e.in; }
      if (e.type === 'PH') { const s = side[e.side]; s.order[e.slot].push(e.in); }
    } else if (e.k === 'pitch') { const p = Pp(e.pit); p.pc++; if (e.call !== 'B' && e.call !== 'H') p.st++; }
    else if (e.k === 'pa') {
      const b = B(e.bat), p = Pp(e.pit); b.pa++; p.bf++;
      const noAB = ['BB', 'IBB', 'HBP', 'SF', 'SH'].includes(e.res);
      if (!noAB) b.ab++;
      if (['1B', '2B', '3B', 'HR'].includes(e.res)) { b.h++; p.h++; hits[e.side]++; }
      if (e.res === '2B') b.d++; if (e.res === '3B') b.t++; if (e.res === 'HR') { b.hr++; p.hr++; }
      if (e.res === 'BB' || e.res === 'IBB') { b.bb++; p.bb++; }
      if (e.res === 'K') { b.k++; p.k++; }
      b.rbi += e.rbi; p.outs += e.outs;
    } else if (e.k === 'run') { B(e.pid).r++; if (e.pit) { const p = Pp(e.pit); p.r++; if (e.earned) p.er++; } const lr = lineRuns[e.side]; lr[e.inn - 1] = (lr[e.inn - 1] || 0) + 1; }
    else if (e.k === 'sb') B(e.pid).sb++;
    else if (e.k === 'cs') { B(e.pid).cs++; Pp(e.pit).outs++; }
    else if (e.k === 'po') Pp(e.pit).outs++;
    else if (e.k === 'err') errs[e.side]++;
    else if (e.k === 'lob') lob[e.side] += e.n;
  }
  const dec = decisions(g);
  return { bat, pit, side, lineRuns, hits, errs, lob, dec, innings: Math.max(g.inning, g.innings) };
}
function decisions(g) {
  // W/L/S from the run sequence and pitcher changes
  let score = [0, 0], cur = [null, null], lead = 0, wp = null, lp = null, entryLead = {}, outsBy = {}, starter = [null, null];
  let lastLeadTeam = -1;
  for (const e of g.log) {
    if (e.k === 'sub' && (e.type === 'SP' || e.type === 'P')) { cur[e.side] = e.in; entryLead[e.in] = score[e.side] - score[1 - e.side]; if (e.type === 'SP') starter[e.side] = e.in; }
    if (e.k === 'pa') outsBy[e.pit] = (outsBy[e.pit] || 0) + e.outs;
    if (e.k === 'run') {
      score[e.side]++;
      const nl = Math.sign(score[0] - score[1]); const t = nl > 0 ? 0 : nl < 0 ? 1 : -1;
      if (t !== -1 && t !== lastLeadTeam && Math.abs(score[0] - score[1]) === 1 && e.side === t) { wp = cur[t]; lp = e.pit; lastLeadTeam = t; }
      if (t === -1) lastLeadTeam = -1;
    }
  }
  if (!g.over) return null;
  const win = g.score[0] > g.score[1] ? 0 : 1;
  const need = Math.ceil(5 / 9 * g.innings) * 3;
  if (wp === starter[win] && (outsBy[wp] || 0) < need) {
    const rel = Object.keys(outsBy).filter(id => g.teams[win].used.has(id) && id !== wp && PLAYERS[id].team === g.teams[win].code);
    if (rel.length) wp = rel.sort((a, b) => outsBy[b] - outsBy[a])[0];
  }
  let sv = null; const fin = cur[win];
  if (fin && fin !== wp) { const el = entryLead[fin]; if ((el >= 1 && el <= 3) || (outsBy[fin] || 0) >= 9) sv = fin; }
  return { w: wp, l: lp, s: sv };
}
function ip(outs) { return Math.floor(outs / 3) + '.' + (outs % 3); }

// ---------------- headless full game ----------------
function simGame(o) {
  const g = new Game(Object.assign({}, o, { human: [false, false] }));
  let guard = 0;
  while (!g.over && guard++ < 4000) g.simPitch();
  return g;
}

MLB.Engine = { fieldSpots, RNG, MODEL, TUNE, DIFFICULTY, PITCHES, POSN, Game, Play, simFlight, classifyFair, fenceDist, wallHeight, zoneOf, edgeDist,
  boxScore, decisions, ip, simGame, loadData, baseXY, progXY, hashStr, clamp, lerp, sprayWord,
  get PLAYERS() { loadData(); return PLAYERS; }, get TEAMS() { loadData(); return TEAMS; } };
})(typeof window !== 'undefined' ? window : globalThis);
