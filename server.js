'use strict';
const http = require('http');
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const { WebSocketServer } = require('ws');

const PORT = process.env.PORT || 3000;
const HOST_KEYS = (process.env.HOST_KEYS || '').split(',').map(s => s.trim()).filter(Boolean);
const T = {
  countdown: +process.env.COUNTDOWN_MS || 3000,
  duel: +process.env.DUEL_MS || 30000,
  rating: +process.env.RATING_MS || 15000,
  emptyRoom: 120000,
  maxRoomAge: 30 * 60000,
};
const ALPHABET = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
const PUBLIC = path.join(__dirname, 'public');
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.svg': 'image/svg+xml', '.ico': 'image/x-icon' };

const rooms = new Map();
const failed = new Map(); // ip -> {n, until, windowStart}

const safeEq = (a, b) => {
  const x = Buffer.from(String(a)), y = Buffer.from(String(b));
  return x.length === y.length && crypto.timingSafeEqual(x, y);
};
function newCode() {
  for (;;) {
    let c = '';
    const b = crypto.randomBytes(6);
    for (let i = 0; i < 6; i++) c += ALPHABET[b[i] % ALPHABET.length];
    if (!rooms.has(c)) return c;
  }
}
function iceServers() {
  const s = [{ urls: ['stun:stun.l.google.com:19302', 'stun:stun.cloudflare.com:3478'] }];
  if (process.env.TURN_URLS) {
    s.push({
      urls: process.env.TURN_URLS.split(',').map(x => x.trim()),
      username: process.env.TURN_USERNAME || '',
      credential: process.env.TURN_CREDENTIAL || '',
    });
  }
  return s;
}

// ---------- HTTP ----------
const HEADERS = {
  'X-Content-Type-Options': 'nosniff',
  'Referrer-Policy': 'no-referrer',
  'Permissions-Policy': 'camera=(self), microphone=(self)',
  'Content-Security-Policy': "default-src 'self'; connect-src 'self' ws: wss:; media-src 'self' blob:; img-src 'self' data:; style-src 'self'; script-src 'self'",
};
const server = http.createServer((req, res) => {
  const url = new URL(req.url, 'http://x');
  if (url.pathname === '/health') {
    res.writeHead(200, { 'Content-Type': 'text/plain' });
    return res.end('ok');
  }
  if (url.pathname === '/config') {
    res.writeHead(200, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store', ...HEADERS });
    return res.end(JSON.stringify({ iceServers: iceServers(), hostKeyRequired: HOST_KEYS.length > 0 }));
  }
  let p = url.pathname === '/' ? '/index.html' : url.pathname;
  const file = path.normalize(path.join(PUBLIC, p));
  if (!file.startsWith(PUBLIC + path.sep)) { res.writeHead(403); return res.end(); }
  fs.readFile(file, (err, data) => {
    if (err) { res.writeHead(404); return res.end('Not found'); }
    res.writeHead(200, { 'Content-Type': MIME[path.extname(file)] || 'application/octet-stream', 'Cache-Control': 'no-cache', ...HEADERS });
    res.end(data);
  });
});

// ---------- Rooms ----------
function send(ws, msg) { if (ws && ws.readyState === 1) ws.send(JSON.stringify(msg)); }
function broadcast(room, msg) { room.seats.forEach(s => send(s, msg)); }
function clearTimers(room) { clearTimeout(room.timer); room.timer = null; }

function setPhase(room, name, ms) {
  clearTimers(room);
  room.phase = name;
  broadcast(room, { type: 'phase', name, ms: ms || 0, ready: room.ready, record: room.record });
}
function toLobby(room) {
  room.ready = [false, false];
  room.ratings = [null, null];
  setPhase(room, 'lobby');
}
function startCountdown(room) {
  setPhase(room, 'countdown', T.countdown);
  room.timer = setTimeout(() => {
    setPhase(room, 'duel', T.duel);
    room.timer = setTimeout(() => {
      setPhase(room, 'rating', T.rating);
      room.timer = setTimeout(() => finish(room), T.rating);
    }, T.duel);
  }, T.countdown);
}
function finish(room) {
  if (room.phase !== 'rating') return;
  clearTimers(room);
  const r = room.ratings.map(x => (x == null ? 5 : x)); // r[i] = rating given BY seat i
  // seat i is judged by r[1-i]
  const got = [r[1], r[0]];
  const outcome = got[0] === got[1] ? ['draw', 'draw'] : got[0] > got[1] ? ['win', 'lose'] : ['lose', 'win'];
  outcome.forEach((o, i) => { if (o === 'win') room.record[i]++; });
  if (outcome[0] === 'draw') room.draws++;
  room.phase = 'result';
  for (let i = 0; i < 2; i++) {
    send(room.seats[i], {
      type: 'result', you: got[i], them: got[1 - i], outcome: outcome[i],
      record: [room.record[i], room.record[1 - i]], draws: room.draws,
    });
  }
  room.rematch = [false, false];
}
function destroy(room) {
  clearTimers(room);
  clearTimeout(room.reaper);
  clearTimeout(room.ageTimer);
  rooms.delete(room.code);
}
function scheduleReap(room) {
  clearTimeout(room.reaper);
  if (room.seats.every(s => !s)) room.reaper = setTimeout(() => destroy(room), T.emptyRoom);
}
function createRoom() {
  const room = {
    code: newCode(), seats: [null, null], phase: 'lobby', ready: [false, false],
    ratings: [null, null], record: [0, 0], draws: 0, rematch: [false, false], timer: null, reaper: null,
  };
  room.ageTimer = setTimeout(() => { broadcast(room, { type: 'error', code: 'expired', message: 'Duel expired' }); room.seats.forEach(s => s && s.close()); destroy(room); }, T.maxRoomAge);
  rooms.set(room.code, room);
  scheduleReap(room);
  return room;
}
function seatIn(room, ws, seat, kind) {
  room.seats[seat] = ws;
  ws.room = room; ws.seat = seat;
  clearTimeout(room.reaper);
  const peerPresent = !!room.seats[1 - seat];
  send(ws, { type: kind, code: room.code, seat, peerPresent });
  send(ws, { type: 'phase', name: room.phase, ms: 0, ready: room.ready, record: room.record });
  if (peerPresent) send(room.seats[1 - seat], { type: 'peer', present: true });
}
function leave(ws) {
  const room = ws.room;
  if (!room) return;
  const seat = ws.seat;
  if (room.seats[seat] === ws) room.seats[seat] = null;
  ws.room = null;
  const other = room.seats[1 - seat];
  if (other) {
    // void round, reset
    room.record = [0, 0];
    send(other, { type: 'peer', present: false });
    toLobby(room);
  }
  scheduleReap(room);
}

// ---------- Rate limit for join attempts ----------
function ipOf(req) {
  const xf = req.headers['x-forwarded-for'];
  return (xf ? xf.split(',')[0].trim() : req.socket.remoteAddress) || 'unknown';
}
function locked(ip) {
  const f = failed.get(ip);
  return f && f.until > Date.now();
}
function fail(ip) {
  const now = Date.now();
  let f = failed.get(ip);
  if (!f || now - f.start > 60000) f = { n: 0, start: now, until: 0 };
  f.n++;
  if (f.n >= 8) f.until = now + 60000;
  failed.set(ip, f);
}
setInterval(() => {
  const now = Date.now();
  for (const [ip, f] of failed) if (now - f.start > 120000 && f.until < now) failed.delete(ip);
}, 60000).unref();

// ---------- WebSocket ----------
const wss = new WebSocketServer({ server, maxPayload: 16 * 1024, perMessageDeflate: false });

wss.on('connection', (ws, req) => {
  ws.isAlive = true;
  ws.ip = ipOf(req);
  ws.tokens = 60; ws.last = Date.now();
  ws._socket.setNoDelay(true);
  ws.on('pong', () => { ws.isAlive = true; });

  ws.on('message', (raw) => {
    const now = Date.now();
    ws.tokens = Math.min(60, ws.tokens + ((now - ws.last) / 1000) * 60);
    ws.last = now;
    if (--ws.tokens < 0) return;

    let m;
    try { m = JSON.parse(raw); } catch { return; }
    if (!m || typeof m.type !== 'string') return;
    const room = ws.room;

    switch (m.type) {
      case 'ping': return send(ws, { type: 'pong', t: m.t });

      case 'create': {
        if (room) return;
        if (HOST_KEYS.length && !HOST_KEYS.some(k => safeEq(k, m.hostKey || ''))) {
          if (locked(ws.ip)) return send(ws, { type: 'error', code: 'locked', message: 'Too many attempts. Wait a minute.' });
          fail(ws.ip);
          return send(ws, { type: 'error', code: 'bad_key', message: 'Invalid host key' });
        }
        return seatIn(createRoom(), ws, 0, 'created');
      }

      case 'join': {
        if (room) return;
        if (locked(ws.ip)) return send(ws, { type: 'error', code: 'locked', message: 'Too many attempts. Wait a minute.' });
        const code = String(m.code || '').toUpperCase().trim();
        const r = rooms.get(code);
        const seat = r ? r.seats.findIndex(s => !s) : -1;
        if (!r || seat === -1) {
          fail(ws.ip);
          return send(ws, { type: 'error', code: 'bad_code', message: 'Invalid or full duel code' });
        }
        return seatIn(r, ws, seat, 'joined');
      }

      case 'signal': {
        if (!room) return;
        send(room.seats[1 - ws.seat], { type: 'signal', data: m.data });
        return;
      }

      case 'ready': {
        if (!room || room.phase !== 'lobby' || !room.seats[1 - ws.seat]) return;
        room.ready[ws.seat] = !!m.value;
        if (room.ready[0] && room.ready[1]) return startCountdown(room);
        return broadcast(room, { type: 'phase', name: 'lobby', ms: 0, ready: room.ready, record: room.record });
      }

      case 'rate': {
        if (!room || room.phase !== 'rating') return;
        const s = Math.round(+m.score);
        if (!(s >= 1 && s <= 10) || room.ratings[ws.seat] != null) return;
        room.ratings[ws.seat] = s;
        send(room.seats[1 - ws.seat], { type: 'locked' }); // opponent only learns "locked", not the value
        if (room.ratings[0] != null && room.ratings[1] != null) finish(room);
        return;
      }

      case 'rematch': {
        if (!room || room.phase !== 'result') return;
        room.rematch[ws.seat] = true;
        if (room.rematch[0] && room.rematch[1]) return toLobby(room);
        return send(room.seats[1 - ws.seat], { type: 'rematch_request' });
      }
    }
  });

  ws.on('close', () => leave(ws));
  ws.on('error', () => {});
});

const hb = setInterval(() => {
  wss.clients.forEach(ws => {
    if (!ws.isAlive) return ws.terminate();
    ws.isAlive = false;
    ws.ping();
  });
}, 20000);
hb.unref();

server.listen(PORT, '0.0.0.0', () => console.log(`Omoggle listening on :${PORT}${HOST_KEYS.length ? ' (host key required)' : ''}`));
function shutdown() { wss.clients.forEach(c => c.close(1001)); server.close(() => process.exit(0)); setTimeout(() => process.exit(0), 3000).unref(); }
process.on('SIGTERM', shutdown);
process.on('SIGINT', shutdown);
