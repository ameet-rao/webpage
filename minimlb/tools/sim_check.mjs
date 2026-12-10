// node tools/sim_check.mjs [--games N] [--innings 9]
// Sims CPU vs CPU games headless and compares per-team-per-9 averages with the PRD targets.
import { loadMLB } from './load.mjs';
const MLB = loadMLB(), E = MLB.Engine;
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? +process.argv[i + 1] : d; };
const N = arg('--games', 150), INN = arg('--innings', 9);
const pairs = [['NYY', 'LAD'], ['BOS', 'CHC'], ['SEA', 'HOU'], ['ATL', 'PHI'], ['COL', 'MIA'], ['TOR', 'SD']];
const T = { R: 0, H: 0, HR: 0, BB: 0, K: 0, AB: 0, SF: 0, HBP: 0, TB: 0, PA: 0, BIP: 0, BIPH: 0, PC: 0, SB: 0, CS: 0, E: 0, GDP: 0, SPouts: 0, SPn: 0, d2: 0, d3: 0 };
const ev = { n: 0, ev: 0, hard: 0, gb: 0, ld: 0, fb: 0, pu: 0 };
let teamGames = 0, innSum = 0, t0 = Date.now(), swings = 0, whiffs = 0, stuck = 0;
for (const [a, h] of pairs) for (let i = 0; i < N; i++) {
  const g = E.simGame({ away: a, home: h, innings: INN, seed: 1000 + i * 7 + a.charCodeAt(0) });
  if (!g.over) { stuck++; continue; }
  teamGames += 2; innSum += Math.max(g.inning, INN) * 2;
  const sp = new Set(g.log.filter(e => e.k === 'sub' && e.type === 'SP').map(e => e.in));
  for (const e of g.log) {
    if (e.k === 'pa') {
      T.PA++; const r = e.res;
      if (['1B', '2B', '3B', 'HR'].includes(r)) { T.H++; T.TB += { '1B': 1, '2B': 2, '3B': 3, HR: 4 }[r]; }
      if (r === '2B') T.d2++; if (r === '3B') T.d3++;
      if (r === 'HR') T.HR++; if (r === 'BB' || r === 'IBB') T.BB++; if (r === 'K') T.K++; if (r === 'SF') T.SF++; if (r === 'HBP') T.HBP++;
      if (!['BB', 'IBB', 'HBP', 'SF', 'SH'].includes(r)) T.AB++;
      if (!['BB', 'IBB', 'HBP', 'K', 'HR'].includes(r)) { T.BIP++; if (['1B', '2B', '3B'].includes(r)) T.BIPH++; }
      if (r === 'GDP') T.GDP++;
      if (sp.has(e.pit)) T.SPouts += e.outs;
      if (e.bb) { ev.n++; ev.ev += e.bb.ev; if (e.bb.ev >= 95) ev.hard++; ev[e.bb.type.toLowerCase()]++; }
    } else if (e.k === 'run') T.R++;
    else if (e.k === 'pitch') { T.PC++; if (['S', 'F', 'X', 'FT'].includes(e.call)) swings++; if (e.call === 'S') whiffs++; }
    else if (e.k === 'sb') T.SB++; else if (e.k === 'cs') T.CS++; else if (e.k === 'err') T.E++;
  }
  T.SPn += 2;
}
const per9 = x => x / teamGames * (9 / (innSum / teamGames));
const avg = T.H / T.AB, obp = (T.H + T.BB + T.HBP) / (T.AB + T.BB + T.HBP + T.SF), slg = T.TB / T.AB, babip = T.BIPH / (T.BIP - 0);
const rows = [
  ['Runs', per9(T.R), 4.4, 0.35], ['Hits', per9(T.H), 8.1, 0.6], ['HR', per9(T.HR), 1.15, 0.2], ['BB', per9(T.BB), 3.2, 0.4], ['K', per9(T.K), 8.5, 0.7],
  ['AVG', avg, 0.245, 0.012], ['OBP', obp, 0.315, 0.012], ['SLG', slg, 0.405, 0.02], ['BABIP', babip, 0.29, 0.015], ['Pitches', per9(T.PC), 146, 10],
  ['SB', per9(T.SB), 0.75, 0.2], ['CS', per9(T.CS), 0.2, 0.1], ['Errors', per9(T.E), 0.55, 0.2], ['GIDP', per9(T.GDP), 0.75, 0.2],
];
if (INN === 9) rows.push(['Starter IP', T.SPouts / 3 / T.SPn, 5.3, 0.5]);
let pass = true;
console.log(`${N * pairs.length} games, ${INN} inn, ${((Date.now() - t0) / (N * pairs.length)).toFixed(1)} ms/game, stuck ${stuck}`);
for (const [k, v, tg, tol] of rows) { const ok = Math.abs(v - tg) <= tol; pass = pass && ok; console.log(`${k.padEnd(11)} ${v.toFixed(3).padStart(8)}  target ${tg} ±${tol}  ${ok ? 'ok' : 'OFF'}`); }
console.log(`EV ${(ev.ev / ev.n).toFixed(1)}  hard-hit ${(ev.hard / ev.n * 100).toFixed(0)}%  GB ${(ev.gb / ev.n * 100).toFixed(0)}% LD ${(ev.ld / ev.n * 100).toFixed(0)}% FB ${((ev.fb + ev.pu) / ev.n * 100).toFixed(0)}%  whiff/swing ${(whiffs / swings * 100).toFixed(0)}%  2B ${per9(T.d2).toFixed(2)} 3B ${per9(T.d3).toFixed(2)}`);
console.log(pass ? 'PASS' : 'FAIL');
