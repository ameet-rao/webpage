// Headless smoke test: load dist/minimlb.html, check console errors, screenshot menus and play every mode to the end.
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { join, dirname } from 'node:path';
const { chromium } = createRequire(import.meta.url)('playwright');
const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const out = process.argv[2] || join(root, 'shots');
const only = process.argv[3] || '';
const url = 'file://' + join(root, 'dist', 'minimlb.html');
const bot = readFileSync(join(root, 'tools', 'bot.js'), 'utf8');
const b = await chromium.launch();
const pg = await b.newPage({ viewport: { width: 1280, height: 720 } });
const errs = [];
pg.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
pg.on('pageerror', e => errs.push(String(e.stack || e)));
await pg.goto(url);
await pg.waitForTimeout(300);
const shot = n => pg.screenshot({ path: join(out, n + '.png') });
const state = () => pg.evaluate(() => { const l = MLB.live; if (!l) return { menu: document.querySelector('#ui h2, #ui h1') ? document.querySelector('#ui h2, #ui h1').textContent : '' };
  const g = l.g; return { ph: l.ph, inn: g.inning, half: g.half, score: g.score, outs: g.outs, over: g.over, drill: l.drill && { hr: l.drill.hr, outs: l.drill.outs, swings: l.drill.swings } }; });
async function runTo(label, maxMs, shots) {
  const t0 = Date.now(); let k = 0;
  while (Date.now() - t0 < maxMs) {
    await pg.waitForTimeout(500);
    const s = await state();
    if (shots && shots[k] && Date.now() - t0 > shots[k][0]) { await shot(shots[k][1]); k++; }
    if (!('ph' in s)) { console.log(label, 'ended ->', s.menu, `(${((Date.now() - t0) / 1000).toFixed(0)} s)`); await shot(label + '-end'); return true; }
  }
  console.log(label, 'TIMEOUT', JSON.stringify(await state())); await shot(label + '-timeout'); return false;
}
await pg.evaluate(bot);
const modes = [
  ['quick', async () => { await pg.click('[data-go=quick]'); await pg.selectOption('#inn', '1'); await pg.selectOption('#side', '0'); await shot('quick-setup'); await pg.click('#play'); }],
  ['watch', async () => { await pg.click('[data-go=watch]'); await pg.selectOption('#inn', '2'); await pg.selectOption('#speed', '4'); await pg.click('#play'); }],
  ['two', async () => { await pg.click('[data-go=two]'); await pg.selectOption('#inn', '1'); await pg.click('#play'); }],
  ['derby', async () => { await pg.click('[data-go=derby]'); await pg.selectOption('#outs', '5'); await pg.click('#play'); }],
  ['practice', async () => { await pg.click('[data-go=practice]'); await pg.click('#play'); }],
];
for (const [name, start] of modes) {
  if (only && name !== only) continue;
  await pg.evaluate(() => MLB.UI.mainMenu());
  await start();
  await pg.evaluate(() => { if (MLB.live && MLB.live.mode === 'game' && MLB.live.speed === 1) MLB.live.speed = 3; });
  if (name === 'practice') {
    await pg.evaluate(() => { MLB.live.speed = 3; });
    await pg.waitForTimeout(1500); await shot('practice-1'); await pg.waitForTimeout(6000); await shot('practice-2');
    const s = await state(); console.log('practice', JSON.stringify(s.drill));
    continue;
  }
  await runTo(name, 240000, [[1500, name + '-a'], [5000, name + '-b'], [9000, name + '-c'], [14000, name + '-d']]);
}
await pg.evaluate(() => MLB.UI.mainMenu());
await pg.click('[data-go=rosters]'); await shot('rosters');
await pg.evaluate(() => MLB.UI.mainMenu());
await pg.click('[data-go=controls]'); await shot('controls');
console.log('errors', errs.length ? errs.join('\n') : 'none');
await b.close();
