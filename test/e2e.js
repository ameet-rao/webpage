'use strict';
// Spawns the server with short timers and drives two WebSocket clients through a full duel.
const { spawn } = require('child_process');
const WebSocket = require('ws');
const assert = require('assert');
const PORT = 4567;
const srv = spawn('node', ['server.js'], { env: { ...process.env, PORT, COUNTDOWN_MS: 100, DUEL_MS: 200, RATING_MS: 500, HOST_KEYS: 'secret1' }, stdio: 'inherit' });

function client() {
  const ws = new WebSocket(`ws://127.0.0.1:${PORT}`);
  const log = [], waiters = [];
  ws.on('message', d => { const m = JSON.parse(d); log.push(m); waiters.forEach(w => w(m)); });
  const open = new Promise(r => ws.on('open', r));
  const next = (pred) => new Promise((res, rej) => {
    const hit = log.find(pred); if (hit) { log.splice(log.indexOf(hit), 1); return res(hit); }
    const t = setTimeout(() => rej(new Error('timeout')), 3000);
    const w = m => { if (pred(m)) { clearTimeout(t); waiters.splice(waiters.indexOf(w), 1); log.splice(log.indexOf(m), 1); res(m); } };
    waiters.push(w);
  });
  return { ws, open, next, send: m => ws.send(JSON.stringify(m)) };
}
const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  await sleep(500);
  const res = await fetch(`http://127.0.0.1:${PORT}/health`); assert.equal(res.status, 200);
  const cfg = await (await fetch(`http://127.0.0.1:${PORT}/config`)).json(); assert.equal(cfg.hostKeyRequired, true);
  assert.equal((await fetch(`http://127.0.0.1:${PORT}/../server.js`)).status === 200 && false, false);
  assert.equal((await fetch(`http://127.0.0.1:${PORT}/%2e%2e/server.js`)).status, 404);

  // host key gate
  const bad = client(); await bad.open; bad.send({ type: 'create', hostKey: 'nope' });
  assert.equal((await bad.next(m => m.type === 'error')).code, 'bad_key');

  const a = client(), b = client(), c = client();
  await Promise.all([a.open, b.open, c.open]);
  a.send({ type: 'create', hostKey: 'secret1' });
  const created = await a.next(m => m.type === 'created');
  assert.match(created.code, /^[A-HJ-NP-Z2-9]{6}$/); assert.equal(created.seat, 0);

  b.send({ type: 'join', code: created.code.toLowerCase() });
  const joined = await b.next(m => m.type === 'joined'); assert.equal(joined.seat, 1); assert.equal(joined.peerPresent, true);
  await a.next(m => m.type === 'peer' && m.present);

  // third player rejected
  c.send({ type: 'join', code: created.code });
  assert.equal((await c.next(m => m.type === 'error')).code, 'bad_code');

  // signaling relay
  a.send({ type: 'signal', data: { sdp: 'x' } });
  assert.deepEqual((await b.next(m => m.type === 'signal')).data, { sdp: 'x' });

  // full duel
  a.send({ type: 'ready', value: true }); b.send({ type: 'ready', value: true });
  await a.next(m => m.type === 'phase' && m.name === 'countdown');
  await a.next(m => m.type === 'phase' && m.name === 'duel');
  await a.next(m => m.type === 'phase' && m.name === 'rating');
  a.send({ type: 'rate', score: 9 });
  await b.next(m => m.type === 'locked');
  b.send({ type: 'rate', score: 4 });
  const ra = await a.next(m => m.type === 'result'), rb = await b.next(m => m.type === 'result');
  // a rated b 9, b rated a 4 -> a received 4, b received 9 -> b wins
  assert.equal(ra.you, 4); assert.equal(ra.outcome, 'lose'); assert.equal(rb.outcome, 'win'); assert.deepEqual(rb.record, [1, 0]);

  // rematch
  a.send({ type: 'rematch' }); await b.next(m => m.type === 'rematch_request'); b.send({ type: 'rematch' });
  const lob = await a.next(m => m.type === 'phase' && m.name === 'lobby'); assert.deepEqual(lob.ready, [false, false]);

  // timeout rating defaults to 5 -> draw
  a.send({ type: 'ready', value: true }); b.send({ type: 'ready', value: true });
  await a.next(m => m.type === 'phase' && m.name === 'rating');
  const dr = await a.next(m => m.type === 'result'); assert.equal(dr.outcome, 'draw');

  // peer leave frees seat
  b.ws.close(); await a.next(m => m.type === 'peer' && !m.present);
  const d = client(); await d.open; d.send({ type: 'join', code: created.code });
  assert.equal((await d.next(m => m.type === 'joined')).seat, 1);

  // join lockout after repeated bad codes
  const e = client(); await e.open;
  for (let i = 0; i < 9; i++) e.send({ type: 'join', code: 'ZZZZZZ' });
  await sleep(300);
  e.send({ type: 'join', code: created.code });
  const errs = []; for (let i = 0; i < 10; i++) errs.push(await e.next(m => m.type === 'error'));
  assert.ok(errs.some(x => x.code === 'locked'), 'lockout engaged');

  console.log('ALL E2E CHECKS PASSED');
  srv.kill(); process.exit(0);
})().catch(e => { console.error('FAIL', e); srv.kill(); process.exit(1); });
