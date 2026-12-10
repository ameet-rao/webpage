import { loadMLB } from './load.mjs';
const E = loadMLB().Engine;
const sea = { lf: 330, lcf: 375, cf: 600, rcf: 375, rf: 330, wl: 8, wc: 8, wr: 8, alt: 0, foul: 42 };
const dist = (ev, la, park, env) => { const f = E.simFlight(ev, la, 0, park, env); const i = f.land >= 0 ? f.land : f.n - 1; return Math.hypot(f.X[i], f.Y[i]); };
const cases = [[105, 28, 400], [100, 30, 370], [95, 25, 320], [110, 26, 440], [90, 15, 245], [80, 40, 240]];
let ok = true;
for (const [ev, la, want] of cases) { const d = dist(ev, la, sea); const pass = Math.abs(d - want) / want < (ev === 105 ? 0.03 : 0.12); ok = ok && pass; console.log(`${ev} mph ${la}°: ${d.toFixed(0)} ft (target ~${want}) ${pass ? 'ok' : 'OFF'}`); }
const den = dist(105, 28, Object.assign({}, sea, { alt: 5200 })); console.log(`Denver 105/28: ${den.toFixed(0)} ft (+${(den - dist(105, 28, sea)).toFixed(0)})`);
const out = dist(105, 28, sea, { wind: [0, 15] }), inn = dist(105, 28, sea, { wind: [0, -15] });
console.log(`wind out +${(out - dist(105,28,sea)).toFixed(0)} ft, wind in ${(inn - dist(105,28,sea)).toFixed(0)} ft`);
console.log(ok ? 'PASS' : 'FAIL');
