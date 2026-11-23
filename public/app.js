'use strict';
const $ = id => document.getElementById(id);
const q = new URLSearchParams(location.search);
let cfg = { iceServers: [], hostKeyRequired: false };
let ws, pc, localStream, seat = -1, peerPresent = false, phase = 'lobby', myReady = false;
let tick = null, rtt = null, pendingIce = [], iceReady = false, wsPingT = null;

const err = m => { $('err').textContent = m || ''; };
const show = id => { $('home').hidden = id !== 'home'; $('duel').hidden = id !== 'duel'; };

$('code').value = (q.get('code') || '').toUpperCase().slice(0, 6);
fetch('/config').then(r => r.json()).then(c => { cfg = c; $('hostKey').hidden = !c.hostKeyRequired; }).catch(() => {});
$('code').addEventListener('input', e => { e.target.value = e.target.value.toUpperCase().replace(/[^A-Z0-9]/g, ''); });
$('code').addEventListener('keydown', e => { if (e.key === 'Enter') $('join').click(); });

async function getMedia() {
  if (localStream) return true;
  try {
    localStream = await navigator.mediaDevices.getUserMedia({
      video: { width: { ideal: 1280 }, height: { ideal: 720 }, frameRate: { ideal: 30 }, facingMode: 'user' },
      audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true },
    });
    const vt = localStream.getVideoTracks()[0];
    if (vt && 'contentHint' in vt) vt.contentHint = 'motion';
    $('local').srcObject = localStream;
    return true;
  } catch (e) {
    err('Camera/mic permission is required (HTTPS needed).');
    return false;
  }
}

function connect(first) {
  const proto = location.protocol === 'https:' ? 'wss' : 'ws';
  ws = new WebSocket(`${proto}://${location.host}`);
  ws.onopen = () => { ws.send(JSON.stringify(first)); wsPingT = setInterval(() => send({ type: 'ping', t: performance.now() }), 2000); };
  ws.onmessage = e => onMsg(JSON.parse(e.data));
  ws.onclose = () => {
    clearInterval(wsPingT);
    if (!$('duel').hidden) { teardownPeer(); showHome('Disconnected.'); }
  };
}
const send = m => ws && ws.readyState === 1 && ws.send(JSON.stringify(m));

async function start(first) {
  err('');
  $('join').disabled = $('create').disabled = true;
  if (!(await getMedia())) { $('join').disabled = $('create').disabled = false; return; }
  connect(first);
}
$('join').onclick = () => {
  const code = $('code').value;
  if (code.length !== 6) return err('Enter the 6-character code.');
  start({ type: 'join', code });
};
$('create').onclick = () => start({ type: 'create', hostKey: $('hostKey').value });

// ---------- WebRTC ----------
function newPeer() {
  teardownPeer();
  pendingIce = []; iceReady = false;
  pc = new RTCPeerConnection({ iceServers: cfg.iceServers, bundlePolicy: 'max-bundle' });
  localStream.getTracks().forEach(t => pc.addTrack(t, localStream));
  pc.onicecandidate = e => { if (e.candidate) send({ type: 'signal', data: { ice: e.candidate } }); };
  pc.ontrack = e => { if ($('remote').srcObject !== e.streams[0]) $('remote').srcObject = e.streams[0]; };
  pc.onconnectionstatechange = () => { if (pc.connectionState === 'failed') pc.restartIce(); };
  tuneSenders();
  return pc;
}
function tuneSenders() {
  pc.getSenders().forEach(async s => {
    if (!s.track || s.track.kind !== 'video') return;
    try {
      const p = s.getParameters();
      p.degradationPreference = 'maintain-framerate';
      if (!p.encodings || !p.encodings.length) p.encodings = [{}];
      p.encodings[0].maxBitrate = 2500000;
      p.encodings[0].maxFramerate = 30;
      await s.setParameters(p);
    } catch {}
  });
}
async function makeOffer() {
  newPeer();
  const o = await pc.createOffer();
  await pc.setLocalDescription(o);
  send({ type: 'signal', data: { sdp: pc.localDescription } });
}
async function onSignal(d) {
  if (d.sdp) {
    if (d.sdp.type === 'offer') { if (!pc) newPeer(); }
    if (!pc) return;
    await pc.setRemoteDescription(d.sdp);
    iceReady = true;
    for (const c of pendingIce) await pc.addIceCandidate(c).catch(() => {});
    pendingIce = [];
    if (d.sdp.type === 'offer') {
      await pc.setLocalDescription(await pc.createAnswer());
      send({ type: 'signal', data: { sdp: pc.localDescription } });
    }
  } else if (d.ice) {
    if (!pc || !iceReady) pendingIce.push(d.ice);
    else await pc.addIceCandidate(d.ice).catch(() => {});
  }
}
function teardownPeer() {
  if (pc) { pc.close(); pc = null; }
  $('remote').srcObject = null;
  $('badge').textContent = '—';
}
setInterval(async () => {
  if (!pc || pc.connectionState !== 'connected') return;
  try {
    const stats = await pc.getStats();
    let rtt = null, relay = false;
    const byId = {}; stats.forEach(s => byId[s.id] = s);
    stats.forEach(s => {
      if (s.type === 'transport' && s.selectedCandidatePairId) {
        const p = byId[s.selectedCandidatePairId];
        if (p) {
          rtt = p.currentRoundTripTime != null ? Math.round(p.currentRoundTripTime * 1000) : null;
          const l = byId[p.localCandidateId], r = byId[p.remoteCandidateId];
          relay = (l && l.candidateType === 'relay') || (r && r.candidateType === 'relay');
        }
      }
    });
    $('badge').textContent = `${relay ? 'Relay' : 'P2P'}${rtt != null ? ' · ' + rtt + ' ms' : ''}`;
  } catch {}
}, 1500);

// ---------- Game ----------
function onMsg(m) {
  switch (m.type) {
    case 'created': case 'joined':
      seat = m.seat; peerPresent = m.peerPresent;
      $('codeTag').textContent = m.code;
      $('score').textContent = '0 – 0';
      show('duel');
      if (m.type === 'created') history.replaceState(null, '', '?code=' + m.code);
      if (peerPresent && seat === 0) makeOffer();
      renderLobby();
      break;
    case 'peer':
      peerPresent = m.present;
      if (m.present) { if (seat === 0) makeOffer(); }
      else { teardownPeer(); $('score').textContent = '0 – 0'; }
      renderLobby();
      break;
    case 'signal': onSignal(m.data); break;
    case 'phase': onPhase(m); break;
    case 'locked': if (phase === 'rating') $('center').innerHTML = 'Opponent locked in'; break;
    case 'rematch_request': if (phase === 'result') $('center').insertAdjacentHTML('beforeend', '<small>Opponent wants a rematch</small>'); break;
    case 'result': onResult(m); break;
    case 'pong': rtt = Math.round(performance.now() - m.t); break;
    case 'error':
      if (!$('duel').hidden) showHome(m.message); else { err(m.message); $('join').disabled = $('create').disabled = false; ws.close(); }
      break;
  }
}
function clearTick() { clearInterval(tick); tick = null; }
function countdown(ms, fmt) {
  clearTick();
  const end = performance.now() + ms;
  const run = () => { const left = Math.max(0, end - performance.now()); fmt(Math.ceil(left / 1000)); if (left <= 0) clearTick(); };
  run(); tick = setInterval(run, 100);
}
function setAction(label, disabled, fn) { const b = $('action'); b.textContent = label; b.disabled = !!disabled; b.onclick = fn; b.hidden = false; }
function renderLobby() {
  if (phase !== 'lobby') return;
  $('rate').hidden = true;
  $('center').innerHTML = peerPresent ? '' : 'Waiting for opponent…<small>Share the code above</small>';
  setAction(myReady ? 'Waiting…' : 'Ready', !peerPresent || myReady, () => { myReady = true; send({ type: 'ready', value: true }); renderLobby(); });
}
function onPhase(m) {
  phase = m.name;
  if (m.name === 'lobby') { clearTick(); myReady = !!m.ready[seat]; renderLobby(); return; }
  $('rate').hidden = true;
  $('action').hidden = true;
  if (m.name === 'countdown') countdown(m.ms, n => { $('center').textContent = n || 'GO'; });
  if (m.name === 'duel') countdown(m.ms, n => { $('center').innerHTML = `<small>${n}s</small>`; $('center').style.alignItems = 'flex-start'; });
  if (m.name === 'rating') {
    $('center').style.alignItems = 'center'; $('center').innerHTML = '';
    $('rate').hidden = false;
    const nums = $('nums'); nums.innerHTML = '';
    for (let i = 1; i <= 10; i++) {
      const b = document.createElement('button'); b.textContent = i;
      b.onclick = () => { send({ type: 'rate', score: i }); [...nums.children].forEach(c => { c.disabled = true; }); b.classList.add('sel'); };
      nums.appendChild(b);
    }
    countdown(m.ms, n => { $('center').innerHTML = `<small>${n}s</small>`; });
  }
}
function onResult(m) {
  phase = 'result'; clearTick();
  $('rate').hidden = true;
  $('center').style.alignItems = 'center';
  const word = { win: 'YOU MOG 😎', lose: 'YOU GOT MOGGED 💀', draw: 'DRAW 🤝' }[m.outcome];
  $('center').innerHTML = `${word}<small>They rated you ${m.you} · you rated them ${m.them}</small>`;
  $('score').textContent = `${m.record[0]} – ${m.record[1]}`;
  setAction('Rematch', false, () => { send({ type: 'rematch' }); setAction('Waiting…', true); });
}

$('mic').onclick = () => { const t = localStream.getAudioTracks()[0]; t.enabled = !t.enabled; $('mic').classList.toggle('off', !t.enabled); };
$('cam').onclick = () => { const t = localStream.getVideoTracks()[0]; t.enabled = !t.enabled; $('cam').classList.toggle('off', !t.enabled); };
$('leave').onclick = () => { if (ws) { ws.onclose = null; ws.close(); } teardownPeer(); showHome(''); };

function showHome(msg) {
  clearTick(); teardownPeer(); phase = 'lobby'; myReady = false; peerPresent = false;
  if (ws) { ws.onclose = null; try { ws.close(); } catch {} }
  history.replaceState(null, '', location.pathname);
  $('code').value = ''; $('join').disabled = $('create').disabled = false;
  $('center').innerHTML = '';
  show('home'); err(msg);
}
