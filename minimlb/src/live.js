// MiniMLB live layer: input, sound, and the real-time game controller.
// Uses the headless engine (Game/Play) in liveMode and draws with MLB.Render.
(function (root) {
'use strict';
const MLB = root.MLB, E = MLB.Engine, R = MLB.Render;
const DT = 1 / 60, W = R.W, H = R.H;
const clamp = E.clamp, lerp = E.lerp, hyp = Math.hypot;

// ---------------- input ----------------
// Actions per controller: act contact power bunt guess challenge ibb mod pause pitch1..5 base1..4 pitchPrev pitchNext
const KEYMAP_1P = {
  Space: ['act'], Enter: ['act'], NumpadEnter: ['act'],
  KeyJ: ['contact', 'base3'], KeyK: ['power', 'base4'], KeyL: ['base1'], KeyI: ['base2'],
  KeyB: ['bunt'], KeyG: ['guess'], KeyC: ['challenge'], KeyV: ['ibb'], KeyE: ['mod'], ShiftLeft: ['mod'], ShiftRight: ['mod'],
  Digit1: ['pitch1', 'base1'], Digit2: ['pitch2', 'base2'], Digit3: ['pitch3', 'base3'], Digit4: ['pitch4', 'base4'], Digit5: ['pitch5'],
  Numpad1: ['pitch1', 'base1'], Numpad2: ['pitch2', 'base2'], Numpad3: ['pitch3', 'base3'], Numpad4: ['pitch4', 'base4'], Numpad5: ['pitch5'],
  KeyP: ['pause'], Escape: ['pause'],
};
const AIM_1P = { KeyW: [0, 1], ArrowUp: [0, 1], KeyS: [0, -1], ArrowDown: [0, -1], KeyA: [-1, 0], ArrowLeft: [-1, 0], KeyD: [1, 0], ArrowRight: [1, 0] };
const KEYMAP_2P = [
  { Space: ['act'], KeyQ: ['contact'], KeyE: ['power'], KeyR: ['bunt'], KeyG: ['guess'], KeyC: ['challenge'], KeyV: ['ibb'], KeyF: ['mod'],
    Digit1: ['pitch1', 'base1'], Digit2: ['pitch2', 'base2'], Digit3: ['pitch3', 'base3'], Digit4: ['pitch4', 'base4'], Digit5: ['pitch5'], Escape: ['pause'], KeyP: ['pause'] },
  { Enter: ['act'], NumpadEnter: ['act'], Slash: ['contact'], Period: ['power'], Comma: ['bunt'], KeyU: ['guess'], KeyO: ['challenge'], KeyY: ['ibb'], Semicolon: ['mod'],
    Digit6: ['pitch1'], Digit7: ['pitch2'], Digit8: ['pitch3'], Digit9: ['pitch4'], Digit0: ['pitch5'],
    KeyL: ['base1'], KeyI: ['base2'], KeyJ: ['base3'], KeyK: ['base4'], Numpad1: ['base1'], Numpad2: ['base2'], Numpad3: ['base3'], Numpad4: ['base4'], Backspace: ['pause'] },
];
const AIM_2P = [{ KeyW: [0, 1], KeyS: [0, -1], KeyA: [-1, 0], KeyD: [1, 0] }, { ArrowUp: [0, 1], ArrowDown: [0, -1], ArrowLeft: [-1, 0], ArrowRight: [1, 0] }];
// gamepad (standard mapping): A0 B1 X2 Y3 LB4 RB5 LT6 RT7 Back8 Start9 dpad 12-15
const PAD = { 0: ['act', 'base4'], 1: ['bunt', 'base1'], 2: ['contact', 'base3'], 3: ['power', 'base2'], 4: ['guess', 'pitchPrev'], 5: ['challenge', 'pitchNext'], 6: ['mod'], 8: ['ibb'], 9: ['pause'] };

const Input = MLB.Input = {
  down: new Set(), queue: [], twoP: false, padPrev: [{}, {}],
  init() {
    if (this._init) return; this._init = true;
    addEventListener('keydown', e => {
      if (e.target && /INPUT|SELECT|TEXTAREA/.test(e.target.tagName)) return;
      if (!e.repeat) this.queue.push(e.code);
      this.down.add(e.code);
      if (MLB.Input.capture && (e.code.startsWith('Arrow') || e.code === 'Space' || e.code === 'Tab' || e.code === 'Slash' || e.code === 'Backspace')) e.preventDefault();
    });
    addEventListener('keyup', e => this.down.delete(e.code));
    addEventListener('blur', () => this.down.clear());
  },
  // read one frame of input for controllers 0 and 1
  frame() {
    const out = [0, 1].map(() => ({ ax: 0, ay: 0, p: {}, h: {} }));
    const maps = this.twoP ? KEYMAP_2P : [KEYMAP_1P, {}], aims = this.twoP ? AIM_2P : [AIM_1P, {}];
    for (let c = 0; c < 2; c++) {
      for (const code of this.queue) for (const a of maps[c][code] || []) out[c].p[a] = true;
      for (const code of this.down) {
        for (const a of maps[c][code] || []) out[c].h[a] = true;
        const v = aims[c][code]; if (v) { out[c].ax += v[0]; out[c].ay += v[1]; }
      }
    }
    this.queue.length = 0;
    // gamepads
    const pads = (navigator.getGamepads ? Array.from(navigator.getGamepads()) : []).filter(Boolean);
    pads.slice(0, 2).forEach((gp, i) => {
      const c = this.twoP ? i : 0, o = out[c], prev = this.padPrev[i] || {}, now = {};
      gp.buttons.forEach((b, k) => { now[k] = b.pressed; });
      for (const k in PAD) { if (now[k]) for (const a of PAD[k]) { o.h[a] = true; if (!prev[k]) o.p[a] = true; } }
      const lx = Math.abs(gp.axes[0]) > 0.2 ? gp.axes[0] : 0, ly = Math.abs(gp.axes[1]) > 0.2 ? gp.axes[1] : 0;
      o.ax += lx + (now[15] ? 1 : 0) - (now[14] ? 1 : 0); o.ay += -ly + (now[12] ? 1 : 0) - (now[13] ? 1 : 0);
      this.padPrev[i] = now;
    });
    for (const o of out) { o.ax = clamp(o.ax, -1, 1); o.ay = clamp(o.ay, -1, 1); for (const k in o.p) o.h[k] = true; } // a press within this frame also counts as held
    return out;
  },
  anyPressed(out) { return out.some(o => Object.keys(o.p).length); },
};

// ---------------- sound (tiny WebAudio synth) ----------------
const Sound = MLB.Sound = {
  vol: 0.6, ctx: null,
  ensure() {
    if (this.ctx || !root.AudioContext && !root.webkitAudioContext) return this.ctx;
    try { this.ctx = new (root.AudioContext || root.webkitAudioContext)(); } catch (e) { this.ctx = null; }
    return this.ctx;
  },
  noise(dur, freq, q, gain, type) {
    const c = this.ensure(); if (!c || this.vol <= 0) return;
    const n = Math.floor(c.sampleRate * dur), buf = c.createBuffer(1, n, c.sampleRate), d = buf.getChannelData(0);
    for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / n, type === 'swell' ? 0.6 : 3);
    const s = c.createBufferSource(); s.buffer = buf;
    const f = c.createBiquadFilter(); f.type = 'bandpass'; f.frequency.value = freq; f.Q.value = q;
    const g = c.createGain(); g.gain.value = gain * this.vol;
    if (type === 'swell') { g.gain.setValueAtTime(0.001, c.currentTime); g.gain.linearRampToValueAtTime(gain * this.vol, c.currentTime + dur * 0.3); g.gain.linearRampToValueAtTime(0.001, c.currentTime + dur); }
    s.connect(f); f.connect(g); g.connect(c.destination); s.start();
  },
  tone(freq, dur, gain, type) {
    const c = this.ensure(); if (!c || this.vol <= 0) return;
    const o = c.createOscillator(), g = c.createGain(); o.type = type || 'square'; o.frequency.value = freq;
    g.gain.setValueAtTime(gain * this.vol, c.currentTime); g.gain.exponentialRampToValueAtTime(0.0001, c.currentTime + dur);
    o.connect(g); g.connect(c.destination); o.start(); o.stop(c.currentTime + dur);
  },
  crack(q) { this.noise(0.09, 1800 + q * 1400, 1.2, 0.9); this.tone(220 + q * 120, 0.05, 0.15, 'triangle'); },
  pop() { this.noise(0.06, 700, 2, 0.7); },
  tick() { this.tone(880, 0.04, 0.05); },
  good() { this.tone(660, 0.07, 0.06); setTimeout(() => this.tone(990, 0.09, 0.06), 70); },
  bad() { this.tone(180, 0.15, 0.06, 'sawtooth'); },
  cheer(big) { this.noise(big ? 2.6 : 1.2, 900, 0.4, big ? 0.5 : 0.25, 'swell'); },
  ump() { this.tone(300, 0.12, 0.05, 'sawtooth'); },
};

// ---------------- helpers ----------------
const P = id => E.PLAYERS[id];
const RES_TEXT = { '1B': 'SINGLE', '2B': 'DOUBLE', '3B': 'TRIPLE', HR: 'HOME RUN!', BB: 'WALK', IBB: 'INTENTIONAL WALK', HBP: 'HIT BY PITCH', K: 'STRIKEOUT',
  GO: 'GROUND OUT', FO: 'FLY OUT', LO: 'LINE OUT', PO: 'POP OUT', IFF: 'INFIELD FLY', GDP: 'DOUBLE PLAY', DP: 'DOUBLE PLAY', SF: 'SAC FLY', SH: 'SAC BUNT', FC: "FIELDER'S CHOICE", ROE: 'REACHES ON ERROR' };
const BASE_NAME = ['', '1ST', '2ND', '3RD', 'HOME'];
function last(name) { const p = name.split(' '); return p.length > 1 && /^(Jr\.|Sr\.|II|III)$/.test(p[p.length - 1]) ? p[p.length - 2] : p[p.length - 1]; }

// ---------------- Live controller ----------------
// cfg: { mode:'game'|'derby'|'practice', game:{...Game opts}, ctrl:[c|null, c|null], speed, settings, derby:{batter, outs}, onEnd(live) }
class Live {
  constructor(canvas, cfg) {
    this.cv = canvas; this.ctx = canvas.getContext('2d'); this.cfg = cfg; this.mode = cfg.mode || 'game';
    this.set = Object.assign({ zone: 'pitching', quick: true, manualThrows: true, night: false, sound: 0.6 }, cfg.settings || {});
    Sound.vol = this.set.sound;
    this.ctrl = cfg.ctrl || [null, null];
    const human = this.ctrl.map(c => c != null);
    const go = Object.assign({}, cfg.game, { human, manualThrows: this.set.manualThrows });
    this.g = new E.Game(go);
    this.g.liveMode = true;
    this.speed = cfg.speed || 1;
    this.t = 0; this.acc = 0; this.paused = false;
    this.ph = 'intro'; this.pt = 0; this.dur = this.set.quick ? 1.6 : 2.6;
    this.cursor = { x: 0, z: 30 }; this.aim = { x: 0, z: 30 }; this.sel = [0, 0];
    this.banner = { text: this.mode === 'derby' ? 'HOME RUN DERBY' : this.mode === 'practice' ? 'BATTING PRACTICE' : 'PLAY BALL!', sub: this.introSub(), big: true };
    this.ticker = ''; this.hint = '';
    this.steals = new Set(); this.guess = null; this.buntStance = false;
    this.halfKey = this.g.inning + ':' + this.g.half;
    this.night = !!this.set.night;
    if (this.mode !== 'game') this.setupDrill();
    this.inputs = [{ ax: 0, ay: 0, p: {}, h: {} }, { ax: 0, ay: 0, p: {}, h: {} }];
  }
  introSub() {
    const T = this.g.teams;
    if (this.mode !== 'game') return this.g.park.name;
    return T[0].team.full + ' AT ' + T[1].team.full + ' - ' + this.g.park.name;
  }
  setupDrill() {
    const g = this.g, d = this.cfg.derby || {};
    const s = g.teams[0], idx = s.lineup.findIndex(sl => sl.pid === d.batter);
    if (idx >= 0) s.bi = idx;
    this.drill = { hr: 0, outs: 0, maxOuts: d.outs || 10, swings: 0, longest: 0, log: [], last: null, evs: [] };
    if (this.mode === 'derby') this.ctrl[1] = null;
  }
  // which controller (or null) runs a side
  sideCtrl(side) { return this.ctrl[side]; }
  get batHuman() { return this.ctrl[this.g.batSide()] != null; }
  get pitHuman() { return this.mode === 'game' && this.ctrl[this.g.fieldSide()] != null; }
  inp(side) { const c = this.ctrl[side]; return c == null ? null : this.inputs[c]; }

  // ---- main frame (called by UI with real elapsed seconds) ----
  frame(dt) {
    this.inputs = Input.frame();
    for (const o of this.inputs) if (o.p.pause) { this.cfg.onPause && this.cfg.onPause(); }
    if (this.paused) { this.draw(); return; }
    dt = Math.min(0.1, dt);
    this.acc += dt * this.speed;
    let first = true, n = 0;
    while (this.acc >= DT && n++ < 600) {
      this.acc -= DT;
      this.step(first); first = false;
      if (this.ph === 'done') break;
    }
    this.draw();
  }
  step(fresh) {
    if (!fresh) this.inputs = this.inputs.map(o => ({ ax: o.ax, ay: o.ay, p: {}, h: o.h })); // presses only count once
    this.t += DT; this.pt += DT;
    if (this.banner && this.banner.until && this.t > this.banner.until) this.banner = null;
    const fn = this['ph_' + this.ph]; if (fn) fn.call(this);
  }
  go(ph, dur) { this.ph = ph; this.pt = 0; this.dur = dur || 0; }
  say(text, sub, opts) { this.banner = Object.assign({ text, sub, until: this.t + (opts && opts.time || 1.4) }, opts || {}); }

  // ---- phases ----
  ph_intro() { if (this.pt > this.dur || this.anyPress()) { this.banner = null; this.enterPre(); } }
  anyPress() { return this.inputs.some(o => o.p.act); }
  enterPre() {
    const g = this.g;
    if (g.over) return this.toFinal();
    if (this.mode !== 'game') return this.drillPre();
    const before = g.fld.pitcher, newPA = g.needPA;
    g.beginPA();
    if (g.fld.pitcher !== before) { this.say('PITCHING CHANGE', P(g.fld.pitcher).name, { time: 1.6 }); this.ticker = 'Now pitching for ' + g.fld.team.name + ': ' + P(g.fld.pitcher).name + '.'; }
    if (newPA) {
      this.steals.clear(); this.guess = null; this.buntStance = false; this.challengeUsedPA = false;
      const B = g.batter(), zn = g.zone();
      this.cursor = { x: 0, z: (zn.bot + zn.top) / 2 };
      this.aim = { x: 0, z: (zn.bot + zn.top) / 2 };
      if (!this.banner) this.ticker = 'Now batting: ' + B.name + ' (' + B.pos + ').';
      if (g.paPitches === 0 && g.cpuWantsIBB()) {
        g.intentionalWalk(); Sound.ump();
        this.say('INTENTIONAL WALK', g.lastPA ? P(g.lastPA.bat).name : ''); this.ticker = 'The ' + g.fld.team.name + ' intentionally walk ' + B.name + '.';
        return this.go('result', 1.4);
      }
    }
    const pre = g.cpuPrePitch();
    this.cpuSteals = pre.steal || [];
    if (pre.pickoff) {
      const r = g.pickoff(pre.pickoff, false);
      this.pickoffBanner(pre.pickoff, r);
      if (g.needPA || g.over || r === 'out' || r === 'balk' || r === 'error') return this.go('result', 1.4);
    }
    this.clock = g.pitchClockSeconds();
    this.go('pre', this.set.quick ? 0.9 : 1.6);
    if (this.pitHuman) this.hint = 'AIM, 1-5 PITCH, SPACE: METER';
    else if (this.batHuman) this.hint = 'AIM CURSOR - SPACE SWING  J CONTACT  K POWER  B BUNT';
    else this.hint = '';
  }
  pickoffBanner(base, r) {
    const txt = { out: 'PICKED OFF!', safe: 'SAFE', balk: 'BALK! RUNNERS ADVANCE', error: 'THROWING ERROR!' }[r] || '';
    this.say('PICKOFF ' + BASE_NAME[base], txt, { time: 1.3 });
    this.ticker = 'Pickoff throw to ' + BASE_NAME[base].toLowerCase() + ': ' + txt.toLowerCase();
    Sound.pop();
  }
  ph_pre() {
    const g = this.g, bs = g.batSide(), fs = g.fieldSide();
    // batter controls (human)
    const bi = this.inp(bs);
    if (bi) {
      this.moveCursor(bi);
      if (bi.p.guess) this.cycleGuess();
      if (bi.p.bunt) this.buntStance = !this.buntStance;
      if (bi.h.mod) for (let b = 1; b <= 3; b++) if (bi.p['base' + b] && g.bases[b - 1]) { this.steals.has(b) ? this.steals.delete(b) : this.steals.add(b); Sound.tick(); }
    }
    const pi = this.inp(fs);
    if (pi) {
      this.movePitchInputs(pi);
      if (pi.h.mod) {
        for (let b = 1; b <= 3; b++) if (pi.p['base' + b] && g.bases[b - 1]) {
          const r = g.pickoff(b, this.steals.size > 0); this.pickoffBanner(b, r);
          if (g.needPA || g.over || r !== 'safe') return this.go('result', 1.3);
          this.clock = g.pitchClockSeconds();
        }
      } else if (pi.p.ibb) {
        const B = g.batter(); g.intentionalWalk(); this.say('INTENTIONAL WALK', B.name); this.ticker = B.name + ' is intentionally walked.';
        return this.go('result', 1.2);
      } else if (pi.p.act) { this.meter = { stage: 1, v: 0, effort: 0 }; this.hint = 'SPACE: SET EFFORT'; return this.go('meter'); }
      // pitch clock (only when a human is pitching)
      if (g.o.clock) {
        this.clock -= DT;
        if (this.clock <= 0) {
          const r = g.applyCount('B', null); this.say('PITCH CLOCK VIOLATION', 'AUTOMATIC BALL'); Sound.bad();
          this.ticker = 'Pitch clock violation on ' + g.pitcher().name + '. Automatic ball.';
          return this.go('result', 1.2);
        }
      }
      return;
    }
    if (this.pt >= this.dur) {
      const ch = g.cpuPitchChoice();
      this.startWindup(ch, null);
    }
  }
  moveCursor(i) {
    const zn = this.g.zone(), sp = 34 * DT;
    this.cursor.x = clamp(this.cursor.x + i.ax * sp * (this.flipX() ? -1 : 1), -16, 16);
    this.cursor.z = clamp(this.cursor.z + i.ay * sp, zn.bot - 9, zn.top + 9);
  }
  // pitch cam looks from CF: +x (1B side) is screen-left. Flip so "right" on the stick is screen-right.
  flipX() { return true; }
  movePitchInputs(i) {
    const g = this.g, n = g.pitcher().pitches.length, s = g.fieldSide();
    for (let k = 1; k <= 5; k++) if (i.p['pitch' + k] && k <= n) { this.sel[s] = k - 1; Sound.tick(); }
    if (i.p.pitchNext) this.sel[s] = (this.sel[s] + 1) % n;
    if (i.p.pitchPrev) this.sel[s] = (this.sel[s] + n - 1) % n;
    this.sel[s] = Math.min(this.sel[s], n - 1);
    const zn = g.zone(), sp = 30 * DT;
    this.aim.x = clamp(this.aim.x + i.ax * sp * (this.flipX() ? -1 : 1), -18, 18);
    this.aim.z = clamp(this.aim.z + i.ay * sp, zn.bot - 12, zn.top + 12);
  }
  cycleGuess() {
    const n = this.g.pitcher().pitches.length;
    this.guess = this.guess == null ? 0 : this.guess + 1 >= n ? null : this.guess + 1;
    Sound.tick();
  }
  ph_meter() {
    const g = this.g, i = this.inp(g.fieldSide()), m = this.meter;
    if (!i) return;
    this.movePitchInputs(i);
    if (g.o.clock) this.clock -= DT;
    const P0 = g.pitcher(), fat = g.fatigue();
    m.line = 0.16;
    if (m.stage === 1) {
      m.v += DT / 0.85;
      if (i.p.act || m.v >= 1) { m.effort = clamp(m.v, 0.35, 1); m.stage = 2; this.hint = 'SPACE: RELEASE ON THE GREEN'; }
    } else {
      const gw = 0.05 * g.diff.greenScale * (0.65 + P0.ctrl / 140) * (m.effort > 0.85 ? 0.7 : 1) * (1 - fat * 0.35) * (g.runnersOn() ? 0.92 : 1);
      m.gw = gw;
      m.v -= DT * (0.45 + m.effort * 0.75);
      let grade = null;
      if (i.p.act) {
        const d = Math.abs(m.v - m.line);
        grade = d < gw * 0.3 ? 'perfect' : d < gw ? 'good' : d < gw * 1.8 ? 'okay' : d < gw * 2.8 ? 'poor' : 'miss';
      } else if (m.v < m.line - gw * 3) grade = 'miss';
      if (grade) {
        this.lastGrade = grade;
        this.say(grade.toUpperCase(), null, { time: 0.6, y: 40, col: { perfect: '#7dff7d', good: '#56d364', okay: '#ffd84a', poor: '#ff9a40', miss: '#ff5a4a' }[grade] });
        this.startWindup({ pi: this.sel[g.fieldSide()], tx: this.aim.x, tz: this.aim.z, effort: m.effort }, grade);
      }
    }
    if (m.gw == null) m.gw = 0.05;
  }
  startWindup(ch, grade) {
    const g = this.g;
    this.pitch = g.makePitch(ch, grade);
    this.cpuSw = this.batHuman ? null : g.cpuSwing(this.pitch);
    this.swing = null; this.hint = this.batHuman ? (this.buntStance ? 'SPACE: BUNT' : 'SPACE / J / K: SWING') : '';
    this.relX = this.pitch.throws === 'R' ? -1.7 : 1.7;
    this.go('windup', this.set.quick ? 0.75 : 1.0);
  }
  ph_windup() {
    if (this.batHuman) this.batterPreInputs();
    if (this.pt >= this.dur) { this.go('flight'); if (this.pitch.velo > 99) this.say(Math.round(this.pitch.velo) + ' MPH', null, { time: 0.8, y: 40 }); }
  }
  batterPreInputs() {
    const i = this.inp(this.g.batSide()); if (!i) return;
    this.moveCursor(i);
    if (i.p.bunt) this.buntStance = !this.buntStance;
  }
  // ball position during the pitch (feet). f = 0 release .. 1 plate
  pitchPos(f) {
    const p = this.pitch, x1 = p.x / 12, z1 = p.z / 12, x0 = this.relX, z0 = 5.7;
    const ff = clamp(f, 0, 1.4), arc = ff * (1 - ff);
    const drop = 2.4 * Math.pow(p.flight / 0.42, 2) - p.brk.v / 12 * 1.2;
    return [lerp(x0, x1, ff) - (p.brk.h / 12) * arc * 1.1, lerp(54, 0, ff), lerp(z0, z1, ff) + drop * arc * 0.5];
  }
  ph_flight() {
    const g = this.g, p = this.pitch, i = this.inp(g.batSide());
    if (i && !this.swing) {
      this.moveCursor(i);
      const type = i.p.act ? (this.buntStance ? 'bunt' : 'normal') : i.p.contact ? 'contact' : i.p.power ? 'power' : null;
      if (type) this.swing = { t: this.pt, type, aimX: i.ax * 18 };
    }
    if (!i && this.cpuSw && this.cpuSw.swing && !this.swing) {
      const at = p.flight + this.cpuSw.tErr / 1000 - 0.02;
      if (this.pt >= at) this.swing = { t: this.pt, type: this.cpuSw.type, cpu: true };
    }
    const end = this.swing ? Math.max(this.swing.t + 0.04, p.flight) : p.flight + 0.14;
    if (this.pt >= end) this.resolve();
  }
  resolve() {
    const g = this.g, p = this.pitch, bs = g.batSide(), fs = g.fieldSide();
    const steals = [...new Set([...this.steals].concat(this.cpuSteals || []))].filter(b => g.bases[b - 1]);
    this.steals.clear();
    let sw;
    if (this.swing && !this.swing.cpu) {
      const guess = this.guess == null ? 0 : (this.guess === p.pi ? 1 : -1);
      sw = { swing: true, type: this.swing.type, tErr: (this.swing.t - p.flight) * 1000, dx: p.x - this.cursor.x, dz: p.z - this.cursor.z, guess, aimX: this.swing.type === 'bunt' ? this.swing.aimX : 0 };
      this.lastSwing = sw;
    } else if (this.swing) sw = this.cpuSw; else sw = { swing: false };
    if (!sw.swing) {
      const pre = g.preTake(p);
      if (!pre.hbp && g.o.abs) {
        const side = pre.call === 'S' ? bs : fs;
        if (this.ctrl[side] != null && g.challenges[side] > 0) {
          this.pending = { pitch: p, steals, pre, side };
          this.say(pre.call === 'S' ? 'STRIKE' : 'BALL', 'C: ABS CHALLENGE (' + g.challenges[side] + ' LEFT)', { time: 1.6, y: 60, col: pre.call === 'S' ? '#ff7a6a' : '#9fe0a0' });
          Sound.ump(); return this.go('challenge', 1.6);
        }
        if (this.ctrl[side] == null && g.cpuWantsChallenge(side, pre.call, p)) {
          this.pending = { pitch: p, steals, pre, side };
          return this.doChallenge();
        }
      }
      return this.finishPitch(g.resolvePitch(p, sw, steals, pre), sw);
    }
    return this.finishPitch(g.resolvePitch(p, sw, steals), sw);
  }
  ph_challenge() {
    const i = this.inp(this.pending.side);
    if (i && i.p.challenge) return this.doChallenge();
    if (this.pt >= this.dur) { const q = this.pending; this.pending = null; this.finishPitch(this.g.resolvePitch(q.pitch, { swing: false }, q.steals, q.pre), { swing: false }); }
  }
  doChallenge() {
    const g = this.g, q = this.pending, who = g.teams[q.side].team.name;
    const ok = g.challenge(q.side, q.pre.call, q.pitch);
    if (ok) q.pre.call = q.pre.call === 'S' ? 'B' : 'S';
    this.showLoc = { pitch: q.pitch, until: this.t + 2.2 };
    this.say('ABS CHALLENGE: ' + (ok ? 'OVERTURNED' : 'CALL STANDS'), who + ' - NOW ' + (q.pre.call === 'S' ? 'STRIKE' : 'BALL'), { time: 2.0, col: ok ? '#7dff7d' : '#ff9a40' });
    this.ticker = who + ' challenge' + (ok ? ': overturned.' : ': the call stands.');
    this.pending = null;
    this.chalWait = { out: () => g.resolvePitch(q.pitch, { swing: false }, q.steals, q.pre) };
    this.go('chalshow', 1.6);
  }
  ph_chalshow() { if (this.pt >= this.dur) { const w = this.chalWait; this.chalWait = null; this.finishPitch(w.out(), { swing: false }); } }
  finishPitch(out, sw) {
    const g = this.g, p = this.pitch;
    this.lastPitchInfo = Math.round(p.velo) + ' ' + p.type;
    if (sw.swing && this.batHuman && sw.tErr != null && out.kind !== 'clock') this.swingFeedback(sw, out);
    const ended = this.paEnded(out);
    switch (out.kind) {
      case 'play':
        this.play = out.play; this.playKind = 'bip';
        Sound.crack(out.res && out.res.sq != null ? out.res.sq : 0.5);
        this.camLook = [0, 30]; this.camZoom = 520; this.thr = null; this.queuedThrow = null;
        this.hint = this.play.userSide ? 'THROW: 1-4 OR L I J K (HOLD = HARDER)' : '';
        return this.go('play');
      case 'take': case 'whiff': {
        if (out.kind === 'whiff') this.say('SWING AND A MISS', null, { time: 0.9, y: 60 });
        else if (!ended) { Sound.ump(); this.say(out.call === 'S' ? 'STRIKE' : 'BALL', null, { time: 0.8, y: 60, col: out.call === 'S' ? '#ff7a6a' : '#9fe0a0' }); }
        else Sound.pop();
        if (out.wp) this.ticker = 'Wild pitch! The runners move up.';
        if (ended) this.paBanner();
        if (out.stealPlay) { this.play = out.stealPlay; this.playKind = 'steal'; this.camLook = [0, 90]; this.camZoom = 560; this.thr = null; this.queuedThrow = null; this.hint = ''; return this.go('play'); }
        return this.go('result', ended ? 1.5 : 0.7);
      }
      case 'foul': Sound.crack(0.2); this.say('FOUL BALL', null, { time: 0.8, y: 60 }); return this.go('result', 0.8);
      case 'hbp': Sound.pop(); this.paBanner(); return this.go('result', 1.4);
      case 'clock': this.say('PITCH CLOCK VIOLATION', out.who === 'pitcher' ? 'AUTOMATIC BALL' : 'AUTOMATIC STRIKE'); return this.go('result', 1.2);
      default: return this.go('result', 0.8);
    }
  }
  paEnded(out) { return !!out.end || out.kind === 'hbp'; }
  swingFeedback(sw, out) {
    const t = sw.tErr, a = Math.abs(t), W0 = out.res ? out.res.W : 60;
    const tg = a < W0 * 0.2 ? 'PERFECT' : a < W0 * 0.55 ? 'GOOD' : (t < 0 ? (a > W0 ? 'VERY EARLY' : 'EARLY') : (a > W0 ? 'VERY LATE' : 'LATE'));
    const rr = out.res ? out.res.rr : 2;
    const cg = rr > 1 ? 'OFF' : rr < 0.3 ? 'SQUARE' : sw.dz > 0 ? 'UNDER' : 'OVER';
    this.swingTag = { text: tg + ' / ' + cg, until: this.t + 1.6, col: tg === 'PERFECT' ? '#7dff7d' : tg === 'GOOD' ? '#56d364' : '#ffd84a' };
  }
  paBanner() {
    const g = this.g, e = g.lastPA; if (!e) return;
    const B = P(e.bat), txt = e.res === 'K' ? (e.looking ? 'STRIKEOUT LOOKING' : 'STRIKEOUT') : RES_TEXT[e.res] || e.res;
    const big = e.res === 'HR';
    this.say(txt, B.name + (e.rbi ? ' - ' + e.rbi + ' RBI' : ''), { time: big ? 2.6 : 1.5, big });
    const d = e.desc || ({ K: e.looking ? 'strikes out looking' : 'strikes out swinging', BB: 'walks', IBB: 'is intentionally walked', HBP: 'is hit by the pitch' }[e.res] || e.res);
    this.ticker = B.name + ' ' + d + '.' + (e.rbi ? ' ' + e.rbi + ' run' + (e.rbi > 1 ? 's' : '') + ' score' + (e.rbi > 1 ? '' : 's') + '.' : '');
    if (big) Sound.cheer(true); else if (['2B', '3B'].includes(e.res) || e.rbi) Sound.cheer(false);
  }
  ph_play() {
    const g = this.g, pl = this.play;
    if (pl.userSide) this.userThrowInput(pl);
    pl.step();
    // camera: follow the ball with a lead
    const b = pl.ball;
    let lx = b.x, ly = b.y;
    if (this.playKind === 'steal') { lx = 0; ly = 95; }
    else if (b.st === 'path' && b.path) { const fl = b.path, k = Math.min(fl.n - 1, Math.round((pl.t + 0.5) * 60)); lx = lerp(b.x, fl.X[k], 0.5); ly = lerp(b.y, fl.Y[k], 0.5); }
    ly = Math.max(ly, 40);
    this.camLook = [lerp(this.camLook[0], lx, 0.08), lerp(this.camLook[1], ly, 0.08)];
    const d = hyp(this.camLook[0], this.camLook[1]);
    this.camZoom = lerp(this.camZoom, clamp(640 - d * 0.75, 330, 600), 0.05);
    if (pl.done) {
      const kind = this.playKind; this.play = null; this.thr = null; this.hint = '';
      const out = g.finishLive(pl);
      this.lastPlay = pl;
      if (kind === 'steal') {
        const ev = pl.result.stealEvents || [];
        const sb = ev.filter(e => e.k === 'sb'), cs = ev.filter(e => e.k === 'cs');
        const txt = cs.length ? 'CAUGHT STEALING' : 'STOLEN BASE';
        const who = (cs[0] || sb[0]) ? P((cs[0] || sb[0]).pid).name : '';
        if (!this.banner || !this.banner.big) this.say(txt, who, { time: 1.3 });
        this.ticker = who + (cs.length ? ' is caught stealing.' : ' steals ' + BASE_NAME[(sb[0] || {}).base || 2].toLowerCase() + '.');
        Sound.pop();
        return this.go('result', 1.2);
      }
      if (out.kind === 'foul') { this.say('FOUL BALL', null, { time: 0.9, y: 60 }); return this.go('result', 0.6); }
      this.paBanner();
      return this.go('result', g.lastPA && g.lastPA.res === 'HR' ? 2.6 : 1.6);
    }
  }
  userThrowInput(pl) {
    const i = this.inp(this.g.fieldSide()); if (!i) return;
    let pressed = 0;
    for (let b = 1; b <= 4; b++) if (i.p['base' + b]) pressed = b;
    const dg = this.g.diff.throwGreen;
    if (pressed && !this.thr) {
      if (pl.awaitUser) this.thr = { base: pressed, t0: this.t };
      else this.queuedThrow = pressed;
    }
    if (pl.awaitUser && !this.thr && this.queuedThrow) { pl.userThrow(this.queuedThrow, null); this.queuedThrow = null; Sound.pop(); return; }
    if (this.thr) {
      const held = i.h['base' + this.thr.base], v = (this.t - this.thr.t0) / 0.7;
      this.thr.v = v;
      const g0 = 0.55, g1 = 0.55 + 0.22 * dg;
      if (!held || v >= 1.3) {
        let q = null;
        if (v < 0.12) q = null; // tap: normal throw
        else if (v < g0) q = { speedMul: 0.85 + v * 0.3, errChance: 0.01 };
        else if (v <= g1) q = { speedMul: 1.18, errChance: 0.008 };
        else q = { speedMul: 1.22, errChance: 0.14 };
        if (!pl.userThrow(this.thr.base, q)) { /* ball not held anymore */ }
        if (q && q.speedMul >= 1.18 && q.errChance < 0.01) Sound.good();
        this.thr = null;
      }
    }
  }
  ph_result() {
    if (this.pt < this.dur) return;
    this.afterPitch();
  }
  afterPitch() {
    const g = this.g;
    if (this.mode !== 'game') return this.drillPre();
    if (g.over) return this.toFinal();
    const k = g.inning + ':' + g.half;
    if (k !== this.halfKey) {
      this.halfKey = k; this.banner = null;
      this.ticker = (g.half === 0 ? 'Top' : 'Bottom') + ' of the ' + ord(g.inning) + '. ' + g.teams[0].team.code + ' ' + g.score[0] + ', ' + g.teams[1].team.code + ' ' + g.score[1] + '.';
      if (g.bases[1] && g.bases[1].ghost) this.ticker += ' Automatic runner on second.';
      return this.go('between', this.set.quick ? 2.0 : 3.2);
    }
    this.enterPre();
  }
  ph_between() { if (this.pt >= this.dur || (this.pt > 0.5 && this.anyPress())) this.enterPre(); }
  toFinal() {
    const g = this.g;
    this.say('FINAL', g.teams[0].team.code + ' ' + g.score[0] + '  ' + g.teams[1].team.code + ' ' + g.score[1], { time: 99, big: true });
    this.go('final', 2.4);
  }
  ph_final() { if (this.pt >= this.dur) { this.go('done'); this.cfg.onEnd && this.cfg.onEnd(this); } }

  // ---- derby / practice ----
  drillPre() {
    const g = this.g, d = this.drill;
    if (this.mode === 'derby' && d.outs >= d.maxOuts) {
      this.say('DERBY OVER', d.hr + ' HOME RUNS - LONGEST ' + d.longest + ' FT', { time: 99, big: true });
      return this.go('final', 2.6);
    }
    g.balls = 0; g.strikes = 0; g.outs = 0; g.bases = [null, null, null];
    g.fld.energy[g.fld.pitcher] = 100;
    const zn = g.zone();
    if (!this.cursorInit) { this.cursor = { x: 0, z: (zn.bot + zn.top) / 2 }; this.cursorInit = true; }
    this.hint = 'AIM CURSOR - SPACE SWING  J CONTACT  K POWER' + (this.mode === 'practice' ? '  G GUESS' : '');
    this.go('dpre', this.mode === 'derby' ? 0.9 : 1.1);
  }
  ph_dpre() {
    const i = this.inp(0);
    if (i) { this.moveCursor(i); if (i.p.guess) this.cycleGuess(); }
    if (this.pt < this.dur) return;
    const g = this.g, zn = g.zone(), r = g.rng;
    let ch;
    if (this.mode === 'derby') ch = { pi: 0, tx: r.range(-5, 5), tz: (zn.bot + zn.top) / 2 + r.range(-4, 3), effort: 0.5 };
    else ch = g.cpuPitchChoice();
    this.pitch = g.makePitch(ch, this.mode === 'derby' ? 'good' : null);
    if (this.mode === 'derby') { const p = this.pitch; p.velo = 70 + r.range(-2, 2); p.flight = 54.5 / (p.velo * 1.4667 * 0.925); p.stuff = 30; p.brk = { h: 2, v: -6 }; }
    this.swing = null; this.cpuSw = null;
    this.relX = this.pitch.throws === 'R' ? -1.7 : 1.7;
    this.go('dwind', 0.75);
  }
  ph_dwind() { const i = this.inp(0); if (i) this.moveCursor(i); if (this.pt >= this.dur) this.go('dflight'); }
  ph_dflight() {
    const p = this.pitch, i = this.inp(0), d = this.drill, g = this.g;
    if (i && !this.swing) {
      this.moveCursor(i);
      const type = i.p.act ? 'normal' : i.p.contact ? 'contact' : i.p.power ? 'power' : null;
      if (type) this.swing = { t: this.pt, type };
    }
    const end = this.swing ? Math.max(this.swing.t + 0.04, p.flight) : p.flight + 0.14;
    if (this.pt < end) return;
    if (!this.swing) {
      const s = p.strike ? 'STRIKE' : 'BALL';
      if (this.mode === 'practice') this.say(s, Math.round(p.velo) + ' MPH ' + p.name.toUpperCase(), { time: 0.9, y: 60 });
      Sound.pop();
      return this.go('dres', 0.7);
    }
    const guess = this.guess == null ? 0 : (this.guess === p.pi ? 1 : -1);
    const sw = { swing: true, type: this.swing.type, tErr: (this.swing.t - p.flight) * 1000, dx: p.x - this.cursor.x, dz: p.z - this.cursor.z, guess };
    g.strikes = 0;
    const c = g.contact(p, sw);
    d.swings++;
    this.swingFeedback(sw, { res: c.res });
    if (c.kind === 'whiff') { this.say('MISS', null, { time: 0.8, y: 60 }); if (this.mode === 'derby') d.outs++; return this.go('dres', 0.8); }
    if (!c.fl) { Sound.crack(0.1); this.say('FOUL', null, { time: 0.8, y: 60 }); if (this.mode === 'derby') d.outs++; return this.go('dres', 0.8); }
    Sound.crack(c.res.sq != null ? c.res.sq : 0.3);
    const fl = c.fl, fair = c.kind === 'play' && classify(fl);
    const isHR = fair && fl.hr >= 0 && !fl.grd;
    const dist = Math.round(isHR ? hyp(fl.X[fl.hr], fl.Y[fl.hr]) + 15 : fl.land >= 0 ? hyp(fl.X[fl.land], fl.Y[fl.land]) : 0);
    const info = Math.round(c.res.ev || 0) + ' MPH  ' + Math.round(c.res.la || 0) + ' DEG' + (dist ? '  ' + dist + ' FT' : '');
    d.last = { isHR, dist, ev: c.res.ev, la: c.res.la, fair: c.kind === 'play' && fair };
    if (c.res.ev) d.evs.push(c.res.ev);
    if (isHR) { d.hr++; d.longest = Math.max(d.longest, dist); Sound.cheer(dist > 430); }
    else if (this.mode === 'derby') d.outs++;
    d.log.push(d.last);
    this.flyFl = fl; this.flyT = 0;
    this.camLook = [0, 60]; this.camZoom = 520;
    this.say(isHR ? (dist >= 450 ? 'MOONSHOT!' : 'HOME RUN!') : (c.kind === 'foul' || !fair) ? 'FOUL' : c.res.la < 10 ? 'GROUNDER' : c.res.la < 25 ? 'LINE DRIVE' : c.res.la < 50 ? 'FLY BALL' : 'POP UP', info, { time: 1.6, big: isHR });
    this.go('dfly', isHR ? 2.4 : 1.6);
  }
  ph_dfly() {
    const fl = this.flyFl; this.flyT += DT;
    const k = Math.min(fl.n - 1, Math.round(this.flyT * 60));
    const k2 = Math.min(fl.n - 1, k + 30);
    this.camLook = [lerp(this.camLook[0], lerp(fl.X[k], fl.X[k2], 0.5), 0.08), lerp(this.camLook[1], Math.max(40, lerp(fl.Y[k], fl.Y[k2], 0.5)), 0.08)];
    this.camZoom = lerp(this.camZoom, clamp(640 - hyp(this.camLook[0], this.camLook[1]) * 0.75, 330, 600), 0.05);
    if (this.pt >= this.dur) this.drillPre();
  }
  ph_dres() { if (this.pt >= this.dur) this.drillPre(); }

  // ---- drawing ----
  actor(pid, side, x, y, pose, extra) {
    const p = P(pid) || {}, team = this.g.teams[side].team;
    return Object.assign({ x, y, pose, t: 0, uni: R.uniform(team, side === 1), tone: p.tone || 0, hair: p.hair, beard: p.beard, hgt: p.hgt || 73, helmet: false }, extra || {});
  }
  draw() {
    const ctx = this.ctx, g = this.g;
    ctx.imageSmoothingEnabled = false;
    const field = this.ph === 'play' || this.ph === 'dfly';
    const S = { park: g.park, night: this.night, homeCols: g.teams[1].team.col, wallCol: '#1d4a2c' };
    if (field) this.drawField(S); else this.drawPitchView(S);
    // HUD
    if (this.mode === 'game') {
      const showClock = g.o.clock && this.pitHuman && (this.ph === 'pre' || this.ph === 'meter');
      R.scoreBug(ctx, g, { clock: showClock ? this.clock : null, speedTag: this.speed > 1 ? this.speed + 'X' : '' });
      if (!field && this.ph !== 'between') { R.batterCard(ctx, g); R.pitcherPanel(ctx, g, this.sel[g.fieldSide()], this.pitHuman && (this.ph === 'pre' || this.ph === 'meter')); }
    } else this.drawDrillHud();
    if (this.ph === 'meter' || (this.ph === 'windup' && this.meter && this.pitHuman && this.pt < 0.4)) {
      const m = this.meter; if (m) R.meterBar(ctx, 430, 180, { v: clamp(m.v, 0, 1), line: m.line || 0.16, gw: m.gw || 0.05, effort: m.stage === 2 ? m.effort : null });
    }
    if (this.ph === 'between') R.lineScoreCard(ctx, g, (g.half === 0 ? 'TOP ' : 'BOTTOM ') + ord(g.inning).toUpperCase());
    if (this.thr) { const v = this.thr.v || 0, dg = g.diff.throwGreen; R.throwMeter(ctx, W / 2, 250, v / 1.3, 0.55 / 1.3, (0.55 + 0.22 * dg) / 1.3); R.text(ctx, 'THROW ' + BASE_NAME[this.thr.base], W / 2, 240, '#fff', 1, 'center', '#000'); }
    else if (this.play && this.play.awaitUser) R.hint(ctx, 'THROW: 1 / 2 / 3 / 4  (L I J K)  HOLD FOR POWER');
    else if (this.hint && (this.ph === 'pre' || this.ph === 'meter' || this.ph === 'dpre' || this.ph === 'play')) R.hint(ctx, this.hint);
    if (this.guess != null && (this.batHuman || this.mode !== 'game') && ['pre', 'windup', 'flight', 'dpre', 'dwind', 'dflight'].includes(this.ph)) {
      const q = g.pitcher().pitches[this.guess]; if (q) R.text(ctx, 'GUESS: ' + (E.PITCHES[q.t] ? E.PITCHES[q.t].name : q.t), 320, 268, '#59c8ff', 1, 'center', '#000');
    }
    if (this.buntStance && this.batHuman && !field) R.text(ctx, 'BUNT STANCE', 320, 278, '#ffd84a', 1, 'center', '#000');
    if (this.steals.size && !field) R.text(ctx, 'STEAL: ' + [...this.steals].map(b => BASE_NAME[b + 1]).join(' '), 320, 258, '#ff9a40', 1, 'center', '#000');
    if (this.swingTag && this.t < this.swingTag.until) R.text(ctx, this.swingTag.text, 320, 50, this.swingTag.col, 1, 'center', '#000');
    if (this.lastPitchInfo && !field && this.ph !== 'between') R.text(ctx, this.lastPitchInfo, 632, 270, '#ffd84a', 1, 'right', '#000');
    R.banner(ctx, this.banner);
    R.ticker(ctx, this.ticker);
    if (this.paused) { ctx.fillStyle = 'rgba(0,0,0,0.45)'; ctx.fillRect(0, 0, W, H); }
  }
  drawDrillHud() {
    const ctx = this.ctx, d = this.drill, g = this.g;
    R.box(ctx, 6, 300, 190, 54);
    const B = g.batter();
    R.text(ctx, B.name, 10, 305, '#fff', 1);
    if (this.mode === 'derby') {
      R.text(ctx, 'HR ' + d.hr, 10, 320, '#ffd84a', 2);
      R.text(ctx, 'OUTS ' + d.outs + '/' + d.maxOuts, 100, 322, '#fff', 1);
      R.text(ctx, 'LONGEST ' + (d.longest || '-') + ' FT', 10, 342, '#9fb2d8', 1);
    } else {
      const avgEV = d.evs.length ? Math.round(d.evs.reduce((a, b) => a + b, 0) / d.evs.length) : '-';
      R.text(ctx, 'SWINGS ' + d.swings + '  HR ' + d.hr, 10, 320, '#fff', 1);
      R.text(ctx, 'AVG EV ' + avgEV + '  P ' + last(g.pitcher().name), 10, 334, '#9fb2d8', 1);
      if (d.last) R.text(ctx, 'LAST ' + Math.round(d.last.ev || 0) + ' MPH ' + Math.round(d.last.la || 0) + ' DEG', 10, 344, '#9fb2d8', 1);
    }
    R.pitcherPanel(ctx, g, 0, false);
  }
  drawPitchView(S) {
    const ctx = this.ctx, g = this.g, c = R.pitchCam();
    R.drawScene(ctx, c, S);
    const bs = g.batSide(), fs = g.fieldSide(), D = g.fld.def, B = g.batter(), Pp = g.pitcher();
    const hand = g.batHand(B, Pp), bx = hand === 'R' ? -2.7 : 2.7;
    const spots = E.fieldSpots(g), A = [];
    for (const pos of E.POSN) {
      if (pos === 'P' || pos === 'C') continue;
      const s = spots[pos]; A.push(this.actor(D[pos], fs, s[0], s[1], 'ready', { faceDir: [-s[0], -s[1]], glove: true }));
    }
    // runners with a lead
    for (let b = 1; b <= 3; b++) { const r = g.bases[b - 1]; if (!r) continue; const p = E.progXY(b + 0.1 + (this.steals.has(b) ? 0.03 : 0)); A.push(this.actor(r.pid, bs, p[0], p[1], 'ready', { faceDir: [0, -1], helmet: true })); }
    // pitcher
    let pp = 'set', pt = 0, py = 60;
    if (this.ph === 'windup' || this.ph === 'dwind') { const f = this.pt / this.dur; pp = f < 0.35 ? 'set' : f < 0.62 ? 'kick' : f < 0.88 ? 'stride' : 'release'; py = 60 - Math.max(0, f - 0.6) * 6; }
    else if (['flight', 'dflight'].includes(this.ph)) { pp = this.pt < 0.15 ? 'release' : 'follow'; py = 57.5; }
    const pitFace = Pp.throws === 'R' ? 1 : -1;
    A.push(this.actor(g.fld.pitcher, fs, 0, py, pp, { face: pitFace, glove: true }));
    // catcher + umpire + batter
    A.push(this.actor(D.C, fs, 0.2, -3.2, 'crouch', { face: 1, mask: true, glove: true }));
    A.push({ x: 0.6, y: -6, pose: 'ump', uni: { jersey: '#1d2433', trim: '#222', pants: '#5d6470', cap: '#111', sock: '#111', num: '#fff' }, tone: 1, hgt: 72, face: 1, mask: true });
    let bp = this.buntStance ? 'bunt' : 'bat', bt = 0;
    if (this.swing) { bp = this.swing.type === 'bunt' ? 'bunt' : 'swing'; bt = clamp((this.pt - this.swing.t + 0.12) / 0.22, 0, 1); }
    const bFace = hand === 'R' ? 1 : -1;
    A.push(this.actor(B.id, bs, bx, 0.4, bp, { t: bt, face: bFace, bat: true, helmet: true }));
    // R.drawActors handles depth sort; face given explicitly (pitch cam: +x is screen-left)
    R.drawActors(ctx, c, A.map(a => (a.faceDir ? a : Object.assign(a, { face: -a.face }))));
    // zone + cursor / aim
    const human = this.mode !== 'game' ? true : (this.batHuman || this.pitHuman);
    const showZone = this.set.zone === 'always' || (this.set.zone === 'pitching' && this.pitHuman) || (this.set.zone !== 'off' && this.batHuman && g.diff.hint) || this.mode === 'practice';
    if (showZone || this.showLoc && this.t < this.showLoc.until) R.zoneOverlay(ctx, c, g.zone());
    if ((this.batHuman || this.mode !== 'game') && ['pre', 'windup', 'flight', 'result', 'dpre', 'dwind', 'dflight', 'dres', 'challenge', 'chalshow'].includes(this.ph)) this.drawCursor(c);
    if (this.pitHuman && ['pre', 'meter'].includes(this.ph)) this.drawAim(c);
    // ball
    if (['flight', 'dflight'].includes(this.ph)) {
      const f = this.pt / this.pitch.flight, pos = this.pitchPos(f);
      if (f <= 1.15) R.drawBall(ctx, c, pos[0], pos[1], pos[2], 1.6);
    }
    if ((this.ph === 'result' || this.ph === 'challenge' || this.ph === 'chalshow' || this.ph === 'dres') && this.pitch && !this.lastPlayHide) {
      const q = R.zonePoint(c, this.pitch.x, this.pitch.z);
      if (q && this.pt < 1.2) { ctx.fillStyle = this.pitch.strike ? '#ff6a5a' : '#7dff7d'; ctx.fillRect(Math.round(q.x) - 2, Math.round(q.y) - 2, 5, 5); ctx.fillStyle = '#fff'; ctx.fillRect(Math.round(q.x) - 1, Math.round(q.y) - 1, 3, 3); }
    }
  }
  drawCursor(c) {
    const ctx = this.ctx, g = this.g, B = g.batter(), Pp = g.pitcher();
    const type = this.swing && !this.swing.cpu ? this.swing.type : this.buntStance ? 'bunt' : 'normal';
    const gs = this.guess == null ? 0 : 1;
    const Rr = g.cursorRadius(B, Pp, type, g.batSide(), gs);
    const ctr = R.zonePoint(c, this.cursor.x, this.cursor.z), edge = R.zonePoint(c, this.cursor.x + Rr, this.cursor.z);
    if (!ctr || !edge) return;
    const rpx = Math.max(3, Math.abs(edge.x - ctr.x));
    ctx.strokeStyle = 'rgba(255,230,80,0.9)'; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.ellipse(Math.round(ctr.x) + 0.5, Math.round(ctr.y) + 0.5, rpx, rpx, 0, 0, Math.PI * 2); ctx.stroke();
    ctx.fillStyle = '#ffe650'; ctx.fillRect(Math.round(ctr.x) - 1, Math.round(ctr.y) - 1, 3, 3);
  }
  drawAim(c) {
    const ctx = this.ctx, q = R.zonePoint(this.ctx && c, this.aim.x, this.aim.z); if (!q) return;
    const g = this.g, P0 = g.pitcher(), sp = R.zonePoint(c, this.aim.x + 4.5 * (1.3 - P0.ctrl / 100) * 1.6, this.aim.z);
    const r = sp ? Math.max(3, Math.abs(sp.x - q.x)) : 6;
    ctx.strokeStyle = 'rgba(255,255,255,0.35)'; ctx.beginPath(); ctx.arc(q.x, q.y, r, 0, Math.PI * 2); ctx.stroke();
    ctx.strokeStyle = '#59c8ff'; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(q.x - 6, q.y); ctx.lineTo(q.x + 6, q.y); ctx.moveTo(q.x, q.y - 6); ctx.lineTo(q.x, q.y + 6); ctx.stroke();
  }
  drawField(S) {
    const ctx = this.ctx, g = this.g, c = R.fieldCam(this.camLook, this.camZoom);
    R.drawScene(ctx, c, S);
    const A = [], bs = g.batSide(), fs = g.fieldSide();
    if (this.ph === 'dfly') {
      const spots = E.fieldSpots(g), D = g.fld.def;
      for (const pos of E.POSN) { const s = pos === 'C' ? [0, -3] : spots[pos]; A.push(this.actor(D[pos], fs, s[0], s[1], 'ready', { faceDir: [-s[0], -s[1]], glove: true })); }
      A.push(this.actor(g.batter().id, bs, g.batHand(g.batter(), g.pitcher()) === 'R' ? -2.7 : 2.7, 0.4, 'swing', { t: 1, faceDir: [0, 1], bat: true, helmet: true }));
      R.drawActors(ctx, c, A);
      const fl = this.flyFl, k = Math.min(fl.n - 1, Math.round(this.flyT * 60));
      R.drawBall(ctx, c, fl.X[k], fl.Y[k], fl.Z[k], 1.3);
      return;
    }
    const pl = this.play; if (!pl) return;
    for (const f of pl.F) {
      let pose = f.moving ? 'run' : 'ready', t = (this.t * 1.6) % 1;
      if (f.anim === 'throw' && pl.t - f.animT < 0.4) { pose = 'throw'; t = (pl.t - f.animT) / 0.4; }
      else if (f.down && pl.t < f.down) pose = 'dive';
      const dir = f.moving ? [f.tx - f.x, f.ty - f.y] : [pl.ball.x - f.x, pl.ball.y - f.y];
      A.push(this.actor(f.pl.id, fs, f.x, f.y, pose, { t, faceDir: dir, glove: true, mask: f.pos === 'C' }));
    }
    for (const r of pl.runners) {
      if (r.state === 'scored' || (r.state === 'out' && !r.outT)) { if (r.state === 'out') r.outT = pl.t; if (r.state === 'scored') continue; }
      if (r.state === 'out' && pl.t - r.outT > 0.8) continue;
      const p = r.prog <= 0 ? [g.batHand(P(r.pid), g.pitcher()) === 'R' ? -2.7 : 2.7, 0.4] : E.progXY(r.prog);
      const nb = E.progXY(Math.min(3.99, Math.floor(r.prog) + 1));
      const pose = r.state === 'run' ? 'run' : r.state === 'out' ? 'stand' : 'ready';
      A.push(this.actor(r.pid, bs, p[0], p[1], pose, { t: (this.t * 1.8) % 1, faceDir: [nb[0] - p[0], nb[1] - p[1]], helmet: true }));
    }
    R.drawActors(ctx, c, A);
    const b = pl.ball;
    R.drawBall(ctx, c, b.x, b.y, b.z, 1.3);
    // base tags for throws
    if (pl.awaitUser || this.thr) {
      for (let k = 1; k <= 4; k++) { const p = E.baseXY(k % 4); const q = R.proj ? R.proj(c, p[0], p[1], 0) : null; if (q) R.text(ctx, String(k), q.x, q.y + 4, '#ffd84a', 1, 'center', '#000'); }
    }
  }
}
function ord(n) { return n + (n % 100 >= 11 && n % 100 <= 13 ? 'th' : ['th', 'st', 'nd', 'rd'][n % 10] || 'th'); }
function classify(fl) { return E.classifyFair(fl); }
MLB.Live = Live;
MLB.ord = ord;
})(typeof window !== 'undefined' ? window : globalThis);
