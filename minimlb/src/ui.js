// MiniMLB menus, screens and the main loop.
(function (root) {
'use strict';
const MLB = root.MLB, E = MLB.Engine, R = MLB.Render, Input = MLB.Input, Sound = MLB.Sound;
const $ = s => document.querySelector(s);
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const P = id => E.PLAYERS[id];
const TEAMS = () => E.TEAMS;
const codes = () => Object.keys(TEAMS()).sort((a, b) => TEAMS()[a].full.localeCompare(TEAMS()[b].full));

// ---------------- settings ----------------
const DEF = { innings: 3, diff: 'pro', zone: 'pitching', quick: true, manualThrows: true, sound: 0.6, clock: true, abs: true, ghost: true, night: false, lastAway: 'NYY', lastHome: 'LAD', side: 1 };
let S = Object.assign({}, DEF);
try { Object.assign(S, JSON.parse(localStorage.getItem('minimlb.settings') || '{}')); } catch (e) { /* private mode */ }
function save() { try { localStorage.setItem('minimlb.settings', JSON.stringify(S)); } catch (e) { /* ignore */ } }
// rotation slot rolls forward each game, per club
function nextSP(code) {
  const t = TEAMS()[code]; let k = 0;
  try { k = +(localStorage.getItem('minimlb.rot.' + code) || 0); } catch (e) { /* ignore */ }
  return t.rotation[k % t.rotation.length];
}
function rollRotation(code, used) {
  const t = TEAMS()[code], i = t.rotation.indexOf(used);
  try { localStorage.setItem('minimlb.rot.' + code, String((i < 0 ? 0 : i) + 1)); } catch (e) { /* ignore */ }
}

// ---------------- stage ----------------
let cv, ctx, live = null, raf = 0, lastT = 0;
function fit() {
  const st = $('#stage'), w = innerWidth, h = innerHeight;
  const k = Math.max(1, Math.min(w / 640, h / 360));
  st.style.width = Math.floor(640 * k) + 'px'; st.style.height = Math.floor(360 * k) + 'px';
}
function loop(t) {
  raf = requestAnimationFrame(loop);
  const dt = lastT ? (t - lastT) / 1000 : 1 / 60; lastT = t;
  if (live) live.frame(dt);
  else idleDraw(t / 1000);
}
// title-screen background: the pitch cam at a random park
let idleTeam = null;
function idleDraw(t) {
  if (!idleTeam) idleTeam = TEAMS()[codes()[Math.floor(Math.random() * 30)]];
  const c = R.pitchCam();
  R.drawScene(ctx, c, { park: idleTeam.park, night: S.night, homeCols: idleTeam.col, wallCol: '#1d4a2c' });
  ctx.fillStyle = 'rgba(5,8,20,0.35)'; ctx.fillRect(0, 0, 640, 360);
}

// ---------------- screens ----------------
function show(html, cls) {
  const ui = $('#ui'); ui.className = 'on ' + (cls || ''); ui.innerHTML = html;
  Input.capture = false;
  const f = ui.querySelector('button.primary, button'); if (f) f.focus();
}
function hide() { const ui = $('#ui'); ui.className = ''; ui.innerHTML = ''; Input.capture = true; cv.focus(); }
function on(sel, ev, fn) { const el = $(sel); if (el) el.addEventListener(ev, fn); }

function mainMenu() {
  stopLive();
  show(`<div class="menu main">
    <h1>Mini<span>MLB</span></h1>
    <div class="sub">pixel baseball - offline build</div>
    <button class="primary" data-go="quick">Quick Game</button>
    <button data-go="watch">Watch CPU vs CPU</button>
    <button data-go="two">Two Players</button>
    <button data-go="derby">Home Run Derby</button>
    <button data-go="practice">Practice</button>
    <button data-go="rosters">Rosters</button>
    <button data-go="settings">Settings</button>
    <button data-go="controls">Controls</button>
    <div class="foot">Rosters and ratings: ${esc(MLB.DATA_DATE)}. Not affiliated with MLB.</div>
  </div>`);
  document.querySelectorAll('[data-go]').forEach(b => b.onclick = () => { Sound.ensure(); ({ quick: () => setup('quick'), watch: () => setup('watch'), two: () => setup('two'), derby: () => drillSetup('derby'), practice: () => drillSetup('practice'), rosters: () => rosters(S.lastHome), settings, controls: () => controls(mainMenu) })[b.dataset.go](); });
}

function teamOptions(sel) { return codes().map(c => `<option value="${c}"${c === sel ? ' selected' : ''}>${esc(TEAMS()[c].full)} (${TEAMS()[c].ovr})</option>`).join(''); }
function spOptions(code, sel) { return TEAMS()[code].rotation.map(id => `<option value="${id}"${id === sel ? ' selected' : ''}>${esc(P(id).name)} (${P(id).throws}HP ${P(id).ovr})</option>`).join(''); }
function bars(t) {
  const b = (l, v) => `<div class="bar"><span>${l}</span><i style="width:${Math.max(0, (v - 40) / 59 * 100)}%"></i><b>${v}</b></div>`;
  return `<div class="swatch" style="background:${t.col[0]};border-color:${t.col[1]}">${t.code}</div>${b('HIT', t.hit)}${b('PIT', t.pitch)}${b('DEF', t.defR)}`;
}
function sel(id, opts, val) { return `<select id="${id}">${opts.map(o => `<option value="${o[0]}"${String(o[0]) === String(val) ? ' selected' : ''}>${esc(o[1])}</option>`).join('')}</select>`; }
const DIFFS = [['superEasy', 'Super Easy'], ['rookie', 'Rookie'], ['pro', 'Pro'], ['allStar', 'All-Star'], ['hof', 'Hall of Fame']];

function setup(kind) {
  const title = { quick: 'Quick Game', watch: 'Watch CPU vs CPU', two: 'Two Players' }[kind];
  show(`<div class="menu setup">
    <h2>${title}</h2>
    <div class="teams">
      <div class="tcol"><label>Away</label><select id="away">${teamOptions(S.lastAway)}</select><div id="awayBars"></div><label>Starting pitcher</label><select id="awaySP"></select></div>
      <div class="at">@</div>
      <div class="tcol"><label>Home</label><select id="home">${teamOptions(S.lastHome)}</select><div id="homeBars"></div><label>Starting pitcher</label><select id="homeSP"></select></div>
    </div>
    <div class="grid">
      ${kind === 'quick' ? `<label>You play</label>${sel('side', [[0, 'Away team'], [1, 'Home team']], S.side)}` : ''}
      ${kind === 'two' ? `<label>Sides</label><div class="note">P1 (WASD, Space) = away, P2 (arrows, Enter) = home</div>` : ''}
      <label>Innings</label>${sel('inn', [1, 2, 3, 5, 7, 9].map(n => [n, n]), S.innings)}
      ${kind !== 'watch' ? `<label>Difficulty</label>${sel('diff', DIFFS, S.diff)}` : ''}
      ${kind === 'watch' ? `<label>Speed</label>${sel('speed', [[1, '1x'], [2, '2x'], [4, '4x'], [0, 'Instant (result only)']], 2)}` : ''}
      <label>Ballpark</label>${sel('park', [['', 'Home club park']].concat(codes().map(c => [c, TEAMS()[c].park.name])), '')}
      <label>Time</label>${sel('night', [[0, 'Day'], [1, 'Night']], S.night ? 1 : 0)}
      <label>Rules</label><div class="checks">
        <label><input type="checkbox" id="clock"${S.clock ? ' checked' : ''}> Pitch clock</label>
        <label><input type="checkbox" id="abs"${S.abs ? ' checked' : ''}> ABS challenges</label>
        <label><input type="checkbox" id="ghost"${S.ghost ? ' checked' : ''}> Extra-inning runner</label></div>
    </div>
    <div class="row"><button id="back">Back</button><button class="primary" id="play">Play Ball</button></div>
  </div>`);
  const refresh = () => {
    for (const s of ['away', 'home']) {
      const code = $('#' + s).value, t = TEAMS()[code];
      $('#' + s + 'Bars').innerHTML = bars(t);
      $('#' + s + 'SP').innerHTML = spOptions(code, nextSP(code));
    }
  };
  refresh();
  on('#away', 'change', refresh); on('#home', 'change', refresh);
  on('#back', 'click', mainMenu);
  on('#play', 'click', () => {
    const away = $('#away').value, home = $('#home').value;
    S.lastAway = away; S.lastHome = home; S.innings = +$('#inn').value; S.night = $('#night').value === '1';
    S.clock = $('#clock').checked; S.abs = $('#abs').checked; S.ghost = $('#ghost').checked;
    if ($('#diff')) S.diff = $('#diff').value;
    if ($('#side')) S.side = +$('#side').value;
    save();
    const game = { away, home, awaySP: $('#awaySP').value, homeSP: $('#homeSP').value, innings: S.innings, diff: kind === 'watch' ? 'pro' : S.diff,
      clock: S.clock, abs: S.abs, ghost: S.ghost, park: $('#park').value || null, seed: (Math.random() * 2 ** 31) | 0 };
    rollRotation(away, game.awaySP); rollRotation(home, game.homeSP);
    let ctrl = [null, null];
    if (kind === 'quick') ctrl[S.side] = 0;
    if (kind === 'two') ctrl = [0, 1];
    Input.twoP = kind === 'two';
    const speed = kind === 'watch' ? +$('#speed').value : 1;
    if (kind === 'watch' && speed === 0) {
      const g = E.simGame(game); finalScreen(g, { kind, game }); return;
    }
    startLive({ mode: 'game', game, ctrl, speed: speed || 1, kind });
  });
}

function drillSetup(kind) {
  const title = kind === 'derby' ? 'Home Run Derby' : 'Practice (batting)';
  const code = S.lastHome;
  show(`<div class="menu setup">
    <h2>${title}</h2>
    <div class="grid">
      <label>Club</label><select id="team">${teamOptions(code)}</select>
      <label>Batter</label><select id="bat"></select>
      ${kind === 'practice' ? `<label>Pitcher club</label><select id="pteam">${teamOptions(S.lastAway)}</select><label>Pitcher</label><select id="pit"></select><label>Difficulty</label>${sel('diff', DIFFS, S.diff)}` : `<label>Outs</label>${sel('outs', [[5, 5], [7, 7], [10, 10]], 10)}`}
      <label>Ballpark</label>${sel('park', [['', 'Club park']].concat(codes().map(c => [c, TEAMS()[c].park.name])), '')}
      <label>Time</label>${sel('night', [[0, 'Day'], [1, 'Night']], S.night ? 1 : 0)}
    </div>
    <div class="note">${kind === 'derby' ? 'Batting-practice fastballs. Any swing that is not a home run is an out.' : 'Real pitches from the chosen pitcher; the count does not matter. Strike zone shown.'}</div>
    <div class="row"><button id="back">Back</button><button class="primary" id="play">Start</button></div>
  </div>`);
  const refresh = () => {
    const t = TEAMS()[$('#team').value];
    $('#bat').innerHTML = t.lineup.map(id => `<option value="${id}">${esc(P(id).name)} (${P(id).pos} POW ${P(id).pow})</option>`).join('');
    if (kind === 'derby') { const best = t.lineup.slice().sort((a, b) => P(b).pow - P(a).pow)[0]; $('#bat').value = best; }
    if ($('#pteam')) { const pt = TEAMS()[$('#pteam').value]; $('#pit').innerHTML = pt.pitchers.map(id => `<option value="${id}">${esc(P(id).name)} (${P(id).role} ${P(id).ovr})</option>`).join(''); }
  };
  refresh();
  on('#team', 'change', refresh); on('#pteam', 'change', refresh);
  on('#back', 'click', mainMenu);
  on('#play', 'click', () => {
    const team = $('#team').value, pteam = kind === 'practice' ? $('#pteam').value : team;
    const pitPid = kind === 'practice' ? $('#pit').value : null;
    S.night = $('#night').value === '1'; if ($('#diff')) S.diff = $('#diff').value; save();
    const home = pteam === team ? (team === 'NYY' ? 'BOS' : 'NYY') : pteam;
    const game = { away: team, home, homeSP: pitPid, innings: 9, diff: S.diff, clock: false, abs: false, ghost: false,
      park: $('#park').value || team, seed: (Math.random() * 2 ** 31) | 0 };
    if (kind === 'derby') { const t = TEAMS()[home]; game.homeSP = t.rotation[0]; }
    Input.twoP = false;
    startLive({ mode: kind, game, ctrl: [0, null], speed: 1, kind, derby: { batter: $('#bat').value, outs: kind === 'derby' ? +$('#outs').value : 0 } });
    if (kind === 'practice') {
      // practice pitcher may be a reliever: put him on the mound
      const g = live.g, pid = pitPid; if (g.teams[1].pitcher !== pid) { g.teams[1].pitcher = pid; g.teams[1].def.P = pid; g.teams[1].used.add(pid); }
    }
  });
}

function startLive(o) {
  Sound.ensure();
  live = new MLB.Live(cv, { mode: o.mode, game: o.game, ctrl: o.ctrl, speed: o.speed, derby: o.derby,
    settings: { zone: S.zone, quick: S.quick, manualThrows: S.manualThrows, night: S.night, sound: S.sound },
    onPause: () => pauseMenu(o), onEnd: l => { const g = l.g; if (o.mode === 'game') finalScreen(g, o); else drillEnd(l, o); } });
  MLB.live = live;
  hide();
}
function stopLive() { live = null; MLB.live = null; }

// ---------------- pause / coach ----------------
function pauseMenu(o) {
  if (!live || live.paused || live.ph === 'done') return;
  live.paused = true;
  const g = live.g, fs = g.fieldSide(), bs = g.batSide();
  const canPit = o.mode === 'game' && live.ctrl[fs] != null && g.canChangePitcher(fs) && ['pre', 'result', 'between', 'intro'].includes(live.ph);
  const canPH = o.mode === 'game' && live.ctrl[bs] != null && g.teams[bs].bench.length && ['pre', 'result', 'between', 'intro'].includes(live.ph) && g.paPitches === 0;
  const resume = () => { live.paused = false; hide(); };
  show(`<div class="menu pause">
    <h2>Paused</h2>
    <button class="primary" id="resume">Resume</button>
    ${canPit ? '<button id="pchange">Pitching change</button>' : ''}
    ${canPH ? '<button id="ph">Pinch hitter</button>' : ''}
    ${o.mode === 'game' ? '<button id="box">Box score</button>' : ''}
    ${o.mode === 'game' && live.speed !== 1 || o.kind === 'watch' ? `<label>Speed</label>${sel('spd', [[1, '1x'], [2, '2x'], [4, '4x']], live.speed)}` : ''}
    <button id="ctl">Controls</button>
    <button id="quit">Quit to menu</button>
  </div>`);
  on('#resume', 'click', resume);
  on('#spd', 'change', () => { live.speed = +$('#spd').value; });
  on('#quit', 'click', mainMenu);
  on('#ctl', 'click', () => controls(() => { live.paused = false; pauseMenu(o); }));
  on('#box', 'click', () => { show(`<div class="menu final">${boxHTML(g)}<div class="row"><button class="primary" id="b">Back</button></div></div>`, 'wide'); on('#b', 'click', () => { live.paused = false; pauseMenu(o); }); });
  on('#pchange', 'click', () => {
    const list = g.availableRelievers(fs).map(id => P(id));
    show(`<div class="menu list"><h2>Pitching change</h2><div class="note">Now: ${esc(g.pitcher().name)} - energy ${Math.round(g.energy(g.fld.pitcher))}%</div>
      ${list.map(p => `<button data-id="${p.id}">${esc(p.name)} <small>${p.throws}HP ${p.role} STF ${p.stuff} CTL ${p.ctrl}</small></button>`).join('')}
      <button id="b">Back</button></div>`);
    document.querySelectorAll('[data-id]').forEach(b => b.onclick = () => { g.changePitcher(fs, b.dataset.id); live.ticker = 'Now pitching: ' + P(b.dataset.id).name + '.'; resume(); });
    on('#b', 'click', () => { live.paused = false; pauseMenu(o); });
  });
  on('#ph', 'click', () => {
    const s = g.teams[bs], list = s.bench.map(id => P(id));
    show(`<div class="menu list"><h2>Pinch hit for ${esc(g.batter().name)}</h2>
      ${list.map(p => `<button data-id="${p.id}">${esc(p.name)} <small>${p.pos} ${p.bats} CON ${p.con} POW ${p.pow}</small></button>`).join('')}
      <button id="b">Back</button></div>`);
    document.querySelectorAll('[data-id]').forEach(b => b.onclick = () => { g.pinchHit(bs, b.dataset.id); live.ticker = 'Pinch hitting: ' + P(b.dataset.id).name + '.'; resume(); });
    on('#b', 'click', () => { live.paused = false; pauseMenu(o); });
  });
}

// ---------------- final / box score ----------------
function lineHTML(g) {
  const bx = E.boxScore(g), inn = Math.max(g.innings, g.inning);
  let h = '<table class="line"><tr><th></th>' + Array.from({ length: inn }, (_, i) => `<th>${i + 1}</th>`).join('') + '<th>R</th><th>H</th><th>E</th></tr>';
  for (const s of [0, 1]) {
    const t = g.teams[s].team;
    h += `<tr><td class="tm" style="background:${t.col[0]}">${t.code}</td>`;
    for (let i = 0; i < inn; i++) {
      const played = i < g.inning - 1 || (i === g.inning - 1 && (s === 0 || g.half === 1));
      let v = played ? (bx.lineRuns[s][i] || 0) : '';
      if (g.over && s === 1 && i === g.inning - 1 && g.lineRuns[1][i] === 'X') v = 'X';
      h += `<td>${v}</td>`;
    }
    h += `<td><b>${g.score[s]}</b></td><td>${bx.hits[s]}</td><td>${g.errs[s]}</td></tr>`;
  }
  return h + '</table>';
}
function boxHTML(g) {
  const bx = E.boxScore(g), d = bx.dec || {};
  let h = lineHTML(g) + '<div class="boxes">';
  for (const s of [0, 1]) {
    const t = g.teams[s].team;
    h += `<div class="bx"><h3 style="border-color:${t.col[0]}">${esc(t.full)}</h3><table><tr><th>Batting</th><th>AB</th><th>R</th><th>H</th><th>RBI</th><th>BB</th><th>K</th></tr>`;
    for (const slot of bx.side[s].order) for (const sl of slot) {
      const id = sl.pid || sl, b = bx.bat[id]; if (!b && slot.indexOf(sl) > 0) continue;
      const x = b || { ab: 0, r: 0, h: 0, rbi: 0, bb: 0, k: 0 };
      const notes = b ? [b.d ? (b.d > 1 ? b.d : '') + '2B' : '', b.t ? '3B' : '', b.hr ? (b.hr > 1 ? b.hr : '') + 'HR' : '', b.sb ? 'SB' : ''].filter(Boolean).join(' ') : '';
      h += `<tr><td>${slot.indexOf(sl) > 0 ? '&nbsp;PH ' : ''}${esc(P(id).name)} <small>${esc(P(id).pos)}</small>${notes ? ' <small class="hl">' + notes + '</small>' : ''}</td><td>${x.ab}</td><td>${x.r}</td><td>${x.h}</td><td>${x.rbi}</td><td>${x.bb}</td><td>${x.k}</td></tr>`;
    }
    h += '</table><table><tr><th>Pitching</th><th>IP</th><th>H</th><th>R</th><th>ER</th><th>BB</th><th>K</th><th>P</th></tr>';
    for (const id of bx.side[s].pitchers) {
      const p = bx.pit[id]; if (!p) continue;
      const tag = id === d.w ? ' (W)' : id === d.l ? ' (L)' : id === d.s ? ' (S)' : '';
      h += `<tr><td>${esc(P(id).name)}${tag}</td><td>${E.ip(p.outs)}</td><td>${p.h}</td><td>${p.r}</td><td>${p.er}</td><td>${p.bb}</td><td>${p.k}</td><td>${p.pc}</td></tr>`;
    }
    h += '</table></div>';
  }
  return h + '</div>';
}
function playerOfGame(g) {
  const bx = E.boxScore(g), win = g.score[0] > g.score[1] ? 0 : 1;
  let best = null;
  for (const id in bx.bat) { const b = bx.bat[id]; if (P(id).team !== g.teams[win].team.code) continue; const v = b.h + b.d + 2 * b.t + 3 * b.hr + b.rbi + b.r * 0.6 + b.bb * 0.4 + b.sb * 0.5; if (!best || v > best.v) best = { id, v, line: `${b.h}-${b.ab}${b.hr ? ', ' + b.hr + ' HR' : ''}${b.rbi ? ', ' + b.rbi + ' RBI' : ''}` }; }
  for (const id in bx.pit) { const p = bx.pit[id]; if (P(id).team !== g.teams[win].team.code) continue; const v = p.outs / 3 * 0.9 + p.k * 0.35 - p.er * 1.2 - (p.h + p.bb) * 0.2; if (!best || v > best.v) best = { id, v, line: `${E.ip(p.outs)} IP, ${p.er} ER, ${p.k} K` }; }
  return best;
}
function finalScreen(g, o) {
  stopLive();
  const w = g.score[0] > g.score[1] ? 0 : 1, pog = playerOfGame(g);
  show(`<div class="menu final">
    <h2>Final: ${esc(g.teams[w].team.full)} win ${g.score[w]}-${g.score[1 - w]}</h2>
    ${pog ? `<div class="pog">Player of the game: <b>${esc(P(pog.id).name)}</b> (${esc(pog.line)})</div>` : ''}
    ${boxHTML(g)}
    <div class="row"><button class="primary" id="again">Play again</button>${o.kind !== 'watch' && o.kind !== 'two' ? '<button id="swap">Swap sides</button>' : ''}<button id="menu">Menu</button></div>
  </div>`, 'wide');
  on('#menu', 'click', mainMenu);
  on('#again', 'click', () => { if (o.kind === 'watch' && o.speed === 0) { finalScreen(E.simGame(Object.assign({}, o.game, { seed: (Math.random() * 2 ** 31) | 0 })), o); return; } startLive(Object.assign({}, o, { game: Object.assign({}, o.game, { seed: (Math.random() * 2 ** 31) | 0 }) })); });
  on('#swap', 'click', () => { const c = o.ctrl.slice().reverse(); S.side = c[1] != null ? 1 : 0; save(); startLive(Object.assign({}, o, { ctrl: c, game: Object.assign({}, o.game, { seed: (Math.random() * 2 ** 31) | 0 }) })); });
}
function drillEnd(l, o) {
  const d = l.drill, g = l.g; stopLive();
  const evs = d.evs, avg = evs.length ? (evs.reduce((a, b) => a + b, 0) / evs.length).toFixed(1) : '-';
  show(`<div class="menu">
    <h2>${o.mode === 'derby' ? 'Derby over' : 'Practice'}</h2>
    <div class="pog"><b>${esc(P(o.derby.batter).name)}</b>: ${d.hr} home run${d.hr === 1 ? '' : 's'}, longest ${d.longest || '-'} ft, average exit velocity ${avg} mph, ${d.swings} swings.</div>
    <div class="row"><button class="primary" id="again">Again</button><button id="menu">Menu</button></div></div>`);
  on('#menu', 'click', mainMenu);
  on('#again', 'click', () => startLive(o));
}

// ---------------- rosters ----------------
function rosters(code) {
  const t = TEAMS()[code];
  const row = (p, cols) => `<tr><td>${esc(p.name)}</td>${cols.map(c => `<td>${c}</td>`).join('')}</tr>`;
  const hit = t.hitters.map(id => P(id)).map((p, i) => row(p, [i < 9 ? i + 1 : 'B', p.pos, p.bats, p.ovr, p.con, p.pow, p.eye, p.spd, p.def, p.arm])).join('');
  const pit = t.pitchers.map(id => P(id)).map(p => row(p, [p.role, p.throws, p.ovr, p.stuff, p.ctrl, p.stam, p.pitches.map(q => q.t + ' ' + q.v).join(', ')])).join('');
  show(`<div class="menu final">
    <h2><select id="team">${teamOptions(code)}</select></h2>
    <div class="note">${esc(t.park.name)}: ${t.park.lf}-${t.park.lcf}-${t.park.cf}-${t.park.rcf}-${t.park.rf} ft${t.park.alt > 3000 ? ', altitude ' + t.park.alt + ' ft' : ''}. Ratings ${esc(MLB.DATA_DATE)}.</div>
    <div class="boxes"><div class="bx"><table><tr><th>Hitters</th><th>#</th><th>Pos</th><th>B</th><th>OVR</th><th>CON</th><th>POW</th><th>EYE</th><th>SPD</th><th>DEF</th><th>ARM</th></tr>${hit}</table></div>
    <div class="bx"><table><tr><th>Pitchers</th><th>Role</th><th>T</th><th>OVR</th><th>STF</th><th>CTL</th><th>STA</th><th>Pitches</th></tr>${pit}</table></div></div>
    <div class="row"><button class="primary" id="menu">Back</button></div></div>`, 'wide');
  on('#team', 'change', () => rosters($('#team').value));
  on('#menu', 'click', mainMenu);
}

// ---------------- settings / controls ----------------
function settings() {
  show(`<div class="menu setup"><h2>Settings</h2><div class="grid">
    <label>Strike zone box</label>${sel('zone', [['off', 'Off'], ['pitching', 'When pitching'], ['always', 'Always']], S.zone)}
    <label>Quick Pitch</label>${sel('quick', [[1, 'On (short beats)'], [0, 'Off']], S.quick ? 1 : 0)}
    <label>Throws</label>${sel('mt', [[1, 'Manual throws (auto fielding)'], [0, 'Full auto']], S.manualThrows ? 1 : 0)}
    <label>Default difficulty</label>${sel('diff', DIFFS, S.diff)}
    <label>Sound</label>${sel('snd', [[0, 'Off'], [0.3, 'Low'], [0.6, 'Normal'], [1, 'Loud']], S.sound)}
    </div><div class="row"><button id="reset">Reset</button><button class="primary" id="ok">Save</button></div></div>`);
  on('#ok', 'click', () => { S.zone = $('#zone').value; S.quick = $('#quick').value === '1'; S.manualThrows = $('#mt').value === '1'; S.diff = $('#diff').value; S.sound = +$('#snd').value; Sound.vol = S.sound; save(); mainMenu(); });
  on('#reset', 'click', () => { S = Object.assign({}, DEF); save(); settings(); });
}
function controls(back) {
  show(`<div class="menu final"><h2>Controls</h2><div class="boxes">
  <div class="bx"><h3>One player (keyboard)</h3><table>
  <tr><th colspan="2">Batting</th></tr>
  <tr><td>WASD / arrows</td><td>Move the contact cursor</td></tr>
  <tr><td>Space</td><td>Normal swing (time it to the ball reaching the plate)</td></tr>
  <tr><td>J / K</td><td>Contact swing / power swing</td></tr>
  <tr><td>B</td><td>Bunt stance on/off, then Space to bunt</td></tr>
  <tr><td>G</td><td>Guess pitch (cycles this pitcher's pitches)</td></tr>
  <tr><td>C</td><td>ABS challenge right after a called strike</td></tr>
  <tr><td>Shift + 1/2/3</td><td>Steal with the runner on that base (before the pitch)</td></tr>
  <tr><th colspan="2">Pitching</th></tr>
  <tr><td>1-5</td><td>Pick a pitch</td></tr>
  <tr><td>WASD / arrows</td><td>Aim</td></tr>
  <tr><td>Space x3</td><td>Start meter, set effort, release on the green line</td></tr>
  <tr><td>E + 1/2/3</td><td>Pickoff throw</td></tr>
  <tr><td>V</td><td>Intentional walk</td></tr>
  <tr><td>C</td><td>ABS challenge right after a called ball</td></tr>
  <tr><th colspan="2">Fielding (auto fielders)</th></tr>
  <tr><td>1 2 3 4 or L I J K</td><td>Throw to 1st / 2nd / 3rd / home. Hold for a harder throw; release in the green. Press early to queue the throw.</td></tr>
  <tr><th colspan="2">Any time</th></tr>
  <tr><td>P / Esc</td><td>Pause and coach menu (pitching change, pinch hitter, box score)</td></tr>
  <tr><td>H / M / N</td><td>Controls / fullscreen / strike zone box</td></tr>
  </table></div>
  <div class="bx"><h3>Two players</h3><table>
  <tr><th></th><th>P1 (away)</th><th>P2 (home)</th></tr>
  <tr><td>Aim / cursor</td><td>WASD</td><td>Arrows</td></tr>
  <tr><td>Swing / meter</td><td>Space</td><td>Enter</td></tr>
  <tr><td>Contact / power</td><td>Q / E</td><td>/ and .</td></tr>
  <tr><td>Bunt</td><td>R</td><td>,</td></tr>
  <tr><td>Guess</td><td>G</td><td>U</td></tr>
  <tr><td>Challenge</td><td>C</td><td>O</td></tr>
  <tr><td>Pitches</td><td>1-5</td><td>6-0</td></tr>
  <tr><td>Throw to base</td><td>1-4</td><td>L I J K (or numpad 1-4)</td></tr>
  <tr><td>Steal / pickoff</td><td>F + base</td><td>; + base</td></tr>
  <tr><td>Intentional walk</td><td>V</td><td>Y</td></tr>
  <tr><td>Pause</td><td>Esc</td><td>Backspace</td></tr>
  </table>
  <h3>Gamepad</h3><table>
  <tr><td>Left stick</td><td>Cursor / aim</td></tr>
  <tr><td>A / X / Y</td><td>Normal / contact / power swing; A = meter</td></tr>
  <tr><td>B</td><td>Bunt</td></tr>
  <tr><td>LB / RB</td><td>Guess / challenge; cycle pitches when pitching</td></tr>
  <tr><td>B Y X A</td><td>Throw to 1st / 2nd / 3rd / home</td></tr>
  <tr><td>LT + base</td><td>Steal / pickoff</td></tr>
  <tr><td>Start</td><td>Pause</td></tr></table></div>
  </div><div class="row"><button class="primary" id="b">Back</button></div></div>`, 'wide');
  on('#b', 'click', back);
}

// ---------------- global keys ----------------
function globalKeys(e) {
  if (e.target && /INPUT|SELECT|TEXTAREA/.test(e.target.tagName)) return;
  if (e.code === 'KeyM') { const st = $('#stage'); if (!document.fullscreenElement) st.requestFullscreen && st.requestFullscreen().catch(() => {}); else document.exitFullscreen(); }
  if (!live || live.paused) return;
  if (e.code === 'KeyN') { const order = ['off', 'pitching', 'always']; S.zone = order[(order.indexOf(S.zone) + 1) % 3]; live.set.zone = S.zone; save(); live.ticker = 'Strike zone box: ' + S.zone + '.'; }
  if (e.code === 'KeyH' && !Input.twoP) { live.paused = true; controls(() => { live.paused = false; hide(); }); }
}

// ---------------- boot ----------------
function boot() {
  cv = $('#cv'); ctx = cv.getContext('2d');
  Input.init();
  addEventListener('resize', fit); fit();
  addEventListener('keydown', globalKeys);
  addEventListener('pointerdown', () => Sound.ensure(), { once: true });
  E.loadData();
  mainMenu();
  raf = requestAnimationFrame(loop);
}
MLB.UI = { boot, mainMenu, setup, startLive, finalScreen, get live() { return live; }, settings: () => S };
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})(window);
