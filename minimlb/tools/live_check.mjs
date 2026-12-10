// Targeted checks of live-layer mechanics in the built HTML: IBB, pitching change, ABS challenge, steal, pickoff.
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
import { join, dirname } from 'node:path';
const { chromium } = createRequire(import.meta.url)('playwright');
const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const b = await chromium.launch();
const pg = await b.newPage({ viewport: { width: 1280, height: 720 } });
const errs = []; pg.on('pageerror', e => errs.push(String(e))); pg.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
await pg.goto('file://' + join(root, 'dist', 'minimlb.html'));
const ev = f => pg.evaluate(f);
const waitPh = async (ph, ms = 20000) => { const t0 = Date.now(); while (Date.now() - t0 < ms) { if (await ev(`MLB.live && MLB.live.ph === '${ph}'`)) return true; await pg.waitForTimeout(30); } return false; };
const results = [];
const until = async (f, ms = 3000) => { const t0 = Date.now(); while (Date.now() - t0 < ms) { if (await ev(f)) return true; await pg.waitForTimeout(25); } return false; };
const check = (name, ok, info) => { results.push([name, ok]); console.log((ok ? 'PASS ' : 'FAIL ') + name + (info ? '  ' + info : '')); };
async function start(side) {
  await ev(() => MLB.UI.mainMenu());
  await pg.click('[data-go=quick]'); await pg.selectOption('#side', String(side)); await pg.selectOption('#inn', '3'); await pg.click('#play');
  await pg.keyboard.press('Space'); await waitPh('pre');
}
// 1. IBB as the pitching side (home pitches first)
await start(1);
await pg.keyboard.press('KeyV');
check('intentional walk (V)', await until(() => MLB.live.g.lastPA && MLB.live.g.lastPA.res === 'IBB' && !!MLB.live.g.bases[0]));
// 2. pitching change from the pause menu
await waitPh('pre');
const before = await ev(() => MLB.live.g.fld.pitcher);
await pg.keyboard.press('Escape'); await pg.waitForTimeout(150);
const blocked = await ev(() => !document.querySelector('#pchange'));
check('three-batter minimum hides pitching change', blocked, await ev(() => 'faced ' + MLB.live.g.fld.faced));
await pg.click('#resume'); await pg.waitForTimeout(100);
await ev(() => { MLB.live.g.fld.faced = 3; });
await pg.keyboard.press('Escape'); await pg.waitForTimeout(150);
const hasBtn = await ev(() => !!document.querySelector('#pchange'));
if (hasBtn) { await pg.click('#pchange'); await pg.click('[data-id]'); } else await pg.click('#resume');
const after = await ev(() => MLB.live.g.fld.pitcher);
check('pitching change (pause menu)', hasBtn && after !== before && !(await ev(() => MLB.live.paused)), `${before} -> ${after}`);
// 3. pickoff (E + 1) with the runner on first
await waitPh('pre');
await ev(() => { const g = MLB.live.g; if (!g.bases[0]) g.bases[0] = { pid: g.bat.lineup[0].pid, resp: g.fld.pitcher, earned: true }; });
await pg.keyboard.down('KeyE'); await pg.keyboard.press('Digit1'); await pg.keyboard.up('KeyE');
check('pickoff throw (E+1)', await until(() => MLB.live.g.disengage >= 1 || MLB.live.g.log.some(e => e.k === 'po' || e.k === 'balk')));
// 4. ABS challenge: throw pitches until a call against us, then press C
let chal = false;
for (let i = 0; i < 40 && !chal; i++) {
  if (!(await waitPh('pre', 15000))) break;
  await ev(() => { MLB.live.aim.x = 12; MLB.live.aim.z = 30; MLB.live.cpuSw = null; MLB.live.g.forceTake = true; }); // edge pitch, batter takes
  await pg.keyboard.press('Space'); await pg.waitForTimeout(500); await pg.keyboard.press('Space');
  await ev(() => new Promise(r => { const t = setInterval(() => { const m = MLB.live.meter; if (MLB.live.ph !== 'meter') { clearInterval(t); r(); } else if (m.stage === 2 && Math.abs(m.v - m.line) < 0.02) { dispatchEvent(new KeyboardEvent('keydown', { code: 'Space' })); dispatchEvent(new KeyboardEvent('keyup', { code: 'Space' })); clearInterval(t); r(); } }, 4); }));
  const t0 = Date.now();
  while (Date.now() - t0 < 4000) { const ph = await ev(() => MLB.live.ph); if (ph === 'challenge') { await pg.keyboard.press('KeyC'); chal = true; break; } if (ph === 'pre' || ph === 'play' || ph === 'between') break; await pg.waitForTimeout(20); }
}
await pg.waitForTimeout(300);
check('ABS challenge (C)', chal && await ev(() => MLB.live.g.log.some(e => e.k === 'abs')), chal ? '' : 'no challenge window reached');
// 5. steal as the batting side: put a runner on first, Shift+1, take the pitch
await start(0);
await ev(() => { const g = MLB.live.g; g.bases[0] = { pid: g.bat.lineup[8].pid, resp: g.fld.pitcher, earned: true }; });
await pg.keyboard.down('ShiftLeft'); await pg.keyboard.press('Digit1'); await pg.keyboard.up('ShiftLeft');
const armed = await until(() => MLB.live.steals.has(1) || MLB.live.ph !== 'pre');
const t1 = Date.now(); let sawSteal = false;
while (Date.now() - t1 < 8000) { if (await ev(() => MLB.live.ph === 'play' && MLB.live.playKind === 'steal')) sawSteal = true; if (await ev(() => MLB.live.g.log.some(e => e.k === 'sb' || e.k === 'cs'))) break; await pg.waitForTimeout(30); }
const stealLog = await ev(() => MLB.live.g.log.filter(e => e.k === 'sb' || e.k === 'cs').map(e => e.k).join(','));
check('steal (Shift+1)', armed && (sawSteal || !!stealLog), stealLog || 'ball in play before the steal resolved');
check('no console errors', errs.length === 0, errs.join(' | '));
await b.close();
process.exit(results.every(r => r[1]) ? 0 : 1);
