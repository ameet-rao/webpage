// MiniMLB render: 640x360 internal canvas, simple 3D projection of a pixel ballpark,
// procedural player sprites, bitmap font and HUD. Reads state only; never changes the game.
'use strict';
(function (root) {
const MLB = root.MLB, E = MLB.Engine;
const W = 640, H = 360;
const R = MLB.Render = { W, H };

// ---------------- bitmap font (5x7) ----------------
const G = {
A:'.###.#...##...#######...##...##...#',B:'####.#...##...#####.#...##...#####.',C:'.###.#...##....#....#....#...#.###.',D:'####.#...##...##...##...##...#####.',
E:'######....#....####.#....#....#####',F:'######....#....####.#....#....#....',G:'.###.#...##....#.####...##...#.####',H:'#...##...##...#######...##...##...#',
I:'.###...#....#....#....#....#...###.',J:'..###...#....#....#....##..#..##..',K:'#...##..#.#.#..##...#.#..#..#.#...#',L:'#....#....#....#....#....#....#####',
M:'#...###.###.#.##.#.##...##...##...#',N:'#...##...###..##.#.##..###...##...#',O:'.###.#...##...##...##...##...#.###.',P:'####.#...##...#####.#....#....#....',
Q:'.###.#...##...##...##.#.##..#..##.#',R:'####.#...##...#####.#.#..#..#.#...#',S:'.#####....#.....###.....#....#####.',T:'#####..#....#....#....#....#....#..',
U:'#...##...##...##...##...##...#.###.',V:'#...##...##...##...##...#.#.#...#..',W:'#...##...##...##.#.##.#.##.#.#.#.#.',X:'#...##...#.#.#...#...#.#.#...##...#',
Y:'#...##...#.#.#...#....#....#....#..',Z:'#####....#...#...#...#...#....#####',
'0':'.###.#...##..###.#.###..##...#.###.','1':'..#...##....#....#....#....#...###.','2':'.###.#...#....#...#...#...#...#####','3':'####.....#....#.###.....#....#####.',
'4':'...#...##..#.#.#..#.#####...#....#.','5':'######....####.....#....##...#.###.','6':'..##..#...#....####.#...##...#.###.','7':'#####....#...#...#...#....#....#...',
'8':'.###.#...##...#.###.#...##...#.###.','9':'.###.#...##...#.####....#...#..##..',
'.':'.........................##...##..',',':'....................##....#...#...',':':'......##...##.........##...##......','-':'...............###...............',
'+':'.......#....#..#####..#....#.......','/':'....#....#...#...#...#...#....#....','!':'..#....#....#....#....#.........#..','?':'.###.#...#....#...#...#.........#..',
"'":'..#....#...#.......................','(':'...#...#...#....#....#.....#.....#.',')':'.#.....#.....#....#....#...#...#...','%':'##..###..#...#...#...#...#..###..##',
'#':'.#.#..#.#.#####.#.#.#####.#.#..#.#.','*':'.......#..#.#.#.###.#.#.#..#.......','>':'.#.....#.....#.....#...#...#...#...','<':'...#...#...#...#.....#.....#.....#.',
'=':'..........#####.....#####..........','&':'.##..#..#.#.#...#...#.#.##..#..##.#','\x01':'.......#...###.#####...............','\x02':'...............#####.###...#.......',
'_':'..............................#####',' ':'...................................',
};
const GB = {};
for (const k in G) { const s = G[k], rows = []; for (let y = 0; y < 7; y++) { let m = 0; for (let x = 0; x < 5; x++) if (s[y * 5 + x] === '#') m |= 1 << x; rows.push(m); } GB[k] = rows; }
function clean(s) { return String(s).normalize('NFD').replace(/[̀-ͯ]/g, '').toUpperCase(); }
function textW(s, sc) { sc = sc || 1; return clean(s).length * 6 * sc - sc; }
function text(ctx, s, x, y, col, sc, align, shadow) {
  sc = sc || 1; s = clean(s);
  let w = s.length * 6 * sc - sc;
  if (align === 'center') x -= w / 2; else if (align === 'right') x -= w;
  x = Math.round(x); y = Math.round(y);
  if (shadow) text(ctx, s, x + sc, y + sc, shadow, sc);
  ctx.fillStyle = col || '#fff';
  for (let i = 0; i < s.length; i++) {
    const g = GB[s[i]] || GB['?'];
    for (let r = 0; r < 7; r++) { const m = g[r]; if (!m) continue; for (let c = 0; c < 5; c++) if (m & (1 << c)) ctx.fillRect(x + (i * 6 + c) * sc, y + r * sc, sc, sc); }
  }
  return w;
}
R.text = text; R.textW = textW;

// ---------------- camera ----------------
function norm(v) { const l = Math.hypot(v[0], v[1], v[2]) || 1; return [v[0] / l, v[1] / l, v[2] / l]; }
function cross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
function makeCam(pos, look, F) {
  const f = norm([look[0] - pos[0], look[1] - pos[1], look[2] - pos[2]]), r = norm(cross(f, [0, 0, 1])), u = cross(r, f);
  return { pos, f, r, u, F, near: 2 };
}
function depth(c, x, y, z) { return (x - c.pos[0]) * c.f[0] + (y - c.pos[1]) * c.f[1] + (z - c.pos[2]) * c.f[2]; }
function proj(c, x, y, z) {
  const dx = x - c.pos[0], dy = y - c.pos[1], dz = z - c.pos[2];
  const d = dx * c.f[0] + dy * c.f[1] + dz * c.f[2];
  if (d < c.near) return null;
  const px = dx * c.r[0] + dy * c.r[1] + dz * c.r[2], py = dx * c.u[0] + dy * c.u[1] + dz * c.u[2];
  return { x: W / 2 + px / d * c.F, y: H / 2 - py / d * c.F, d, s: c.F / d };
}
R.proj = proj;
function clipPoly(c, pts) {
  const out = [], n = pts.length;
  for (let i = 0; i < n; i++) {
    const a = pts[i], b = pts[(i + 1) % n];
    const da = depth(c, a[0], a[1], a[2]) - c.near, db = depth(c, b[0], b[1], b[2]) - c.near;
    if (da >= 0) out.push(a);
    if ((da >= 0) !== (db >= 0)) { const t = da / (da - db); out.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]); }
  }
  return out.map(p => { const q = proj(c, p[0], p[1], p[2] + 1e-9) || proj(c, p[0], p[1], p[2]); return q; }).filter(Boolean);
}
function fillPoly(ctx, c, pts, col) {
  const s = clipPoly(c, pts); if (s.length < 3) return;
  ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(s[0].x, s[0].y);
  for (let i = 1; i < s.length; i++) ctx.lineTo(s[i].x, s[i].y);
  ctx.closePath(); ctx.fill();
}
function line3(ctx, c, a, b, col, wFt) {
  // clip segment against near plane
  let da = depth(c, a[0], a[1], a[2]) - c.near, db = depth(c, b[0], b[1], b[2]) - c.near;
  if (da < 0 && db < 0) return;
  if (da < 0) { const t = da / (da - db); a = [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]; }
  if (db < 0) { const t = db / (db - da); b = [b[0] + (a[0] - b[0]) * t, b[1] + (a[1] - b[1]) * t, b[2] + (a[2] - b[2]) * t]; }
  const p = proj(c, a[0], a[1], a[2] + 0.01), q = proj(c, b[0], b[1], b[2] + 0.01); if (!p || !q) return;
  ctx.strokeStyle = col; ctx.lineWidth = Math.max(1, wFt * Math.min(p.s, q.s));
  ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(q.x, q.y); ctx.stroke();
}
function circlePts(cx, cy, r, n, z) { const a = []; for (let i = 0; i < n; i++) { const t = i / n * Math.PI * 2; a.push([cx + Math.cos(t) * r, cy + Math.sin(t) * r, z || 0]); } return a; }

// ---------------- ballpark model ----------------
const parkCache = {};
function buildPark(park) {
  const key = park.name; if (parkCache[key]) return parkCache[key];
  const fence = [], S2 = Math.SQRT1_2;
  for (let a = -45; a <= 45.01; a += 3) { const d = E.fenceDist(park, a); fence.push([d * Math.sin(a * Math.PI / 180), d * Math.cos(a * Math.PI / 180), E.wallHeight(park, a)]); }
  const lfP = fence[0], rfP = fence[fence.length - 1], off = park.foul;
  const leftOff = [lfP[0] - off * S2, lfP[1] - off * S2], rightOff = [rfP[0] + off * S2, rfP[1] - off * S2];
  const back = []; for (let a = 225; a <= 315.01; a += 15) { const t = a * Math.PI / 180; back.push([Math.cos(t) * 62 * 0.75 + 0, Math.sin(t) * 62 + 4]); }
  // boundary: backstop (left→right), right foul wall, fence (RF→LF), left foul wall
  const bnd = [];
  bnd.push({ p: [-off * S2 - 8, -off * S2 + 2], h: 5 });
  for (const b of back) bnd.push({ p: b, h: 9 });
  bnd.push({ p: [off * S2 + 8, -off * S2 + 2], h: 5 });
  bnd.push({ p: rightOff, h: 5 });
  for (let i = fence.length - 1; i >= 0; i--) bnd.push({ p: [fence[i][0], fence[i][1]], h: fence[i][2], fence: true });
  bnd.push({ p: leftOff, h: 5 });
  const n = bnd.length, walls = [], stands = [];
  for (let i = 0; i < n; i++) {
    const a = bnd[i], b = bnd[(i + 1) % n];
    const h = Math.min(a.h, b.h) === a.h && a.fence && b.fence ? Math.max(a.h, b.h) : (a.fence && b.fence ? a.h : Math.min(a.h, b.h));
    walls.push({ a: a.p, b: b.p, h: (a.fence && b.fence) ? (a.h + b.h) / 2 : 5.5, fence: a.fence && b.fence });
    // outward normal (boundary is counter-clockwise? compute by pointing away from field center)
    const mx = (a.p[0] + b.p[0]) / 2, my = (a.p[1] + b.p[1]) / 2, cx = 0, cy = 150;
    let nx = b.p[1] - a.p[1], ny = -(b.p[0] - a.p[0]); const l = Math.hypot(nx, ny) || 1; nx /= l; ny /= l;
    if (nx * (mx - cx) + ny * (my - cy) < 0) { nx = -nx; ny = -ny; }
    const deep = a.fence && b.fence ? 90 : 75, rise = a.fence && b.fence ? 55 : 48;
    const wh = (a.fence && b.fence) ? (a.h + b.h) / 2 : 5.5;
    stands.push({ pts: [[a.p[0], a.p[1], wh], [b.p[0], b.p[1], wh], [b.p[0] + nx * deep, b.p[1] + ny * deep, wh + rise], [a.p[0] + nx * deep, a.p[1] + ny * deep, wh + rise]], c: [mx + nx * 40, my + ny * 40, 20] });
  }
  const boundary = bnd.map(b => [b.p[0], b.p[1], 0]);
  const track = [];
  for (const f of fence) track.push([f[0], f[1], 0]);
  for (let i = fence.length - 1; i >= 0; i--) { const f = fence[i], d = Math.hypot(f[0], f[1]), k = (d - 15) / d; track.push([f[0] * k, f[1] * k, 0]); }
  // infield dirt: from home along lines to the 95 ft arc around the rubber
  const dirt = [[0, -4, 0]], lineS = 127.6;
  dirt.push([-lineS * S2 - 4, lineS * S2 - 2, 0]);
  const a0 = Math.atan2(lineS * S2 - 60.5, -lineS * S2), a1 = Math.atan2(lineS * S2 - 60.5, lineS * S2);
  for (let k = 0; k <= 24; k++) { const t = a0 + (a1 - a0) * k / 24; dirt.push([Math.cos(t) * 96, 60.5 + Math.sin(t) * 96, 0]); }
  dirt.push([lineS * S2 + 4, lineS * S2 - 2, 0]);
  const ig = [[0, 14, 0], [52, 63.64, 0], [0, 114, 0], [-52, 63.64, 0]];
  const model = { boundary, walls, stands, track, dirt, ig, fence, lfP, rfP };
  parkCache[key] = model; return model;
}
function crowdPattern(ctx, cols) {
  const c = document.createElement('canvas'); c.width = 24; c.height = 12; const x = c.getContext('2d');
  x.fillStyle = '#2a2f3a'; x.fillRect(0, 0, 24, 12);
  const pal = cols.concat(['#e8e8e8', '#d9b48f', '#8a5a3c', '#4a5a7a', '#c0392b', '#f1c40f']);
  let s = 7; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 70; i++) { x.fillStyle = pal[Math.floor(rnd() * pal.length)]; x.fillRect(Math.floor(rnd() * 24), Math.floor(rnd() * 12), 1, 1); }
  return ctx.createPattern(c, 'repeat');
}

// ---------------- sprites ----------------
const SKIN = ['#f1c9a5', '#e0ac7e', '#c68a5a', '#9c6a43', '#6e4a2f'];
const HAIR = ['#1b1512', '#3b2a1e', '#5a3d22', '#111'];
function uniform(team, home) {
  const c = team.col;
  return home ? { jersey: '#f2f1ea', trim: c[0], pants: '#ecebe4', cap: c[0], sock: c[0], num: c[0] }
              : { jersey: '#9da3ab', trim: c[0], pants: '#a9aeb5', cap: c[0], sock: c[0], num: c[0] };
}
R.uniform = uniform;
// joints in units (24 units tall), facing +x
function poseJoints(name, t, extra) {
  const J = { hip: [0, 10], sh: [0, 17], fL: [-1.5, 0], fR: [1.5, 0], kL: null, kR: null, hL: [-3, 10.5], hR: [3, 10.5], eL: null, eR: null, rot: 0, head: 19.8 };
  switch (name) {
    case 'ready': Object.assign(J, { hip: [0, 8.2], sh: [0.6, 14.6], fL: [-3, 0], fR: [3, 0], kL: [-3.4, 4.5], kR: [3.4, 4.5], hL: [-1.5, 7.5], hR: [2, 7.5], head: 17.3 }); break;
    case 'field': Object.assign(J, { hip: [-0.5, 7], sh: [2.2, 11.5], fL: [-3, 0], fR: [3, 0], kL: [-2, 4], kR: [4, 4], hL: [3, 2], hR: [4, 2.5], head: 14 }); break;
    case 'run': { const s = Math.sin(t * Math.PI * 2), c = Math.cos(t * Math.PI * 2);
      Object.assign(J, { hip: [0, 10 + Math.abs(c) * 0.5], sh: [1.4, 16.8], fL: [s * 3.8, Math.max(0, -s) * 2], fR: [-s * 3.8, Math.max(0, s) * 2], kL: [s * 2 + 1, 5.5], kR: [-s * 2 + 1, 5.5], hL: [-s * 3 + 1.5, 12.5], hR: [s * 3 + 1.5, 12.5], head: 19.5 }); break; }
    case 'crouch': Object.assign(J, { hip: [-1, 5], sh: [0.2, 11.5], fL: [-3.5, 0], fR: [3, 0], kL: [-1, 5], kR: [4.5, 4.5], hL: [3.5, 9], hR: [1.5, 7], head: 14.2 }); break;
    case 'ump': Object.assign(J, { hip: [-1, 6.5], sh: [0.5, 13], fL: [-3.5, 0], fR: [3, 0], kL: [-1, 5.5], kR: [4, 5], hL: [1, 10], hR: [2, 10], head: 15.8 }); break;
    case 'bat': Object.assign(J, { hip: [0, 9.5], sh: [0, 16.4], fL: [-3.4, 0], fR: [3.2, 0], kL: [-2.6, 5], kR: [2.8, 5], hL: [-2.2, 15.5], hR: [-1.6, 15], head: 19.2 }); break;
    case 'swing': { const p = Math.min(1, t); const a = -2.2 + p * 3.6;
      Object.assign(J, { hip: [0, 9.3], sh: [0.4, 16], fL: [-3.4, 0], fR: [4.2, 0], kL: [-2.6, 5], kR: [3.4, 5], hL: [Math.cos(a) * 3, 13.5 + Math.sin(a) * 1.5], hR: [Math.cos(a) * 3.3, 13.2 + Math.sin(a) * 1.5], head: 18.9 }); break; }
    case 'bunt': Object.assign(J, { hip: [0, 9], sh: [1, 15.5], fL: [-2.4, 0], fR: [2.6, 0], kL: [-2, 5], kR: [2.6, 4.6], hL: [3, 13], hR: [4.5, 13], head: 18.6 }); break;
    case 'set': Object.assign(J, { hL: [1, 14], hR: [1.5, 14] }); break;
    case 'kick': Object.assign(J, { fR: [2.5, 6], kR: [3.5, 9], hL: [0.5, 15], hR: [1, 15], hip: [0, 10.3], sh: [-0.5, 17.2] }); break;
    case 'stride': Object.assign(J, { hip: [0.5, 8.6], sh: [-0.5, 15.5], fL: [-4.5, 0], fR: [5, 0], kL: [-3, 4.4], kR: [3.6, 5.2], hL: [3.5, 14], hR: [-4.5, 19], head: 18.4 }); break;
    case 'release': Object.assign(J, { hip: [1.5, 8.4], sh: [3, 15], fL: [-4.5, 0.6], fR: [5.5, 0], kL: [-2.5, 4.6], kR: [4.8, 5], hL: [-1, 11], hR: [6.5, 14], head: 17.6 }); break;
    case 'follow': Object.assign(J, { hip: [1.5, 8.2], sh: [3.4, 13.6], fL: [-2, 2], fR: [5, 0], kL: [-0.5, 5], kR: [4.5, 4.8], hL: [-1, 10], hR: [4, 6.5], head: 16.2 }); break;
    case 'throw': { const p = Math.min(1, t * 2.5);
      Object.assign(J, { hip: [0, 9.5], sh: [p * 1.5, 16.5], fL: [-3.5, 0], fR: [3.5, 0], hL: [3, 14], hR: p < 0.5 ? [-4, 18] : [5, 13], head: 19.2 }); break; }
    case 'catchHigh': Object.assign(J, { hL: [1, 23], hR: [2, 22.5] }); break;
    case 'dive': Object.assign(J, { rot: 1.35, hL: [2, 21], hR: [1, 22] }); break;
    case 'slide': Object.assign(J, { rot: -1.2, fL: [3, 0], fR: [4.5, 1], hL: [-2, 17], hR: [-1, 18] }); break;
    case 'cheer': Object.assign(J, { hL: [-2.5, 23], hR: [2.5, 23] }); break;
    case 'trot': { const s = Math.sin(t * Math.PI * 2); Object.assign(J, { fL: [s * 2.2, Math.max(0, -s)], fR: [-s * 2.2, Math.max(0, s)], hL: [-s * 1.5, 11], hR: [s * 1.5, 11] }); break; }
  }
  return J;
}
// draw a player; sx,sy = feet on screen; hpx = height in pixels
function drawPlayer(ctx, sx, sy, hpx, a) {
  if (hpx < 3) return;
  const u = hpx / 24, face = a.face || 1, J = poseJoints(a.pose || 'stand', a.t || 0, a);
  const X = p => sx + p[0] * u * face, Y = p => sy - p[1] * u;
  ctx.save();
  if (J.rot) { ctx.translate(sx, sy - 2 * u); ctx.rotate(J.rot * face); ctx.translate(-sx, -(sy - 2 * u)); }
  const lw = Math.max(1, Math.round(1.9 * u)), aw = Math.max(1, Math.round(1.4 * u));
  ctx.lineCap = 'butt'; ctx.lineJoin = 'miter';
  const limb = (pts, col, w) => { ctx.strokeStyle = col; ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(X(pts[0]), Y(pts[0])); for (let i = 1; i < pts.length; i++) ctx.lineTo(X(pts[i]), Y(pts[i])); ctx.stroke(); };
  const uni = a.uni, skin = SKIN[a.tone || 0];
  const hipL = [J.hip[0] - 1, J.hip[1]], hipR = [J.hip[0] + 1, J.hip[1]];
  const shL = [J.sh[0] - 2.2, J.sh[1] - 0.4], shR = [J.sh[0] + 2.2, J.sh[1] - 0.4];
  // back arm (left), legs
  limb([shL, J.eL || mid(shL, J.hL, -0.6), J.hL], uni.jersey, aw);
  dot(ctx, X(J.hL), Y(J.hL), aw, skin);
  limb(J.kL ? [hipL, J.kL, J.fL] : [hipL, J.fL], uni.pants, lw);
  limb(J.kR ? [hipR, J.kR, J.fR] : [hipR, J.fR], uni.pants, lw);
  // socks / shoes
  dot(ctx, X(J.fL), Y(J.fL) - u * 0.6, lw + 1, '#151515'); dot(ctx, X(J.fR), Y(J.fR) - u * 0.6, lw + 1, '#151515');
  // torso
  ctx.strokeStyle = uni.jersey; ctx.lineWidth = Math.max(2, Math.round(5.2 * u));
  ctx.beginPath(); ctx.moveTo(X(J.hip), Y(J.hip) + u * 0.3); ctx.lineTo(X(J.sh), Y(J.sh)); ctx.stroke();
  if (u > 0.9) { ctx.strokeStyle = uni.trim; ctx.lineWidth = Math.max(1, Math.round(0.6 * u)); ctx.beginPath(); ctx.moveTo(X([J.hip[0] - 2.4, J.hip[1] + 0.4]), Y([0, J.hip[1] + 0.4])); ctx.lineTo(X([J.hip[0] + 2.4, J.hip[1] + 0.4]), Y([0, J.hip[1] + 0.4])); ctx.stroke(); }
  if (a.view === 'back' && u > 1.4 && a.num != null) text(ctx, String(a.num), X(J.sh) - (String(a.num).length * 3) + 0, Y(J.sh) + 2 * u, uni.num, 1);
  // head
  const hx = X([J.sh[0] + 0.2, 0]), hy = sy - J.head * u, hs = Math.max(2, Math.round(3.6 * u));
  ctx.fillStyle = skin; ctx.fillRect(Math.round(hx - hs / 2), Math.round(hy - hs / 2), hs, hs);
  if (a.view !== 'back' && u > 1.1) { ctx.fillStyle = '#111'; const e = Math.max(1, Math.round(u * 0.55)); ctx.fillRect(Math.round(hx + face * hs * 0.12), Math.round(hy - e), e, e); if (a.view === 'front') ctx.fillRect(Math.round(hx - hs * 0.3), Math.round(hy - e), e, e); }
  if (a.beard && a.view !== 'back' && u > 1.1) { ctx.fillStyle = HAIR[a.hair || 0]; ctx.fillRect(Math.round(hx - hs / 2), Math.round(hy + hs * 0.2), hs, Math.max(1, Math.round(hs * 0.3))); }
  // cap / helmet
  ctx.fillStyle = a.helmet ? uni.cap : uni.cap;
  const ch = Math.max(1, Math.round(1.6 * u));
  ctx.fillRect(Math.round(hx - hs / 2 - (a.helmet ? u * 0.3 : 0)), Math.round(hy - hs / 2 - ch * 0.6), hs + (a.helmet ? Math.round(u * 0.6) : 0), ch);
  if (a.view !== 'back') ctx.fillRect(Math.round(face > 0 ? hx + hs / 2 - 1 : hx - hs / 2 - Math.round(1.4 * u) + 1), Math.round(hy - hs / 2 + ch * 0.3), Math.max(1, Math.round(1.4 * u)), Math.max(1, Math.round(0.6 * u)));
  if (a.mask) { ctx.fillStyle = '#222'; ctx.fillRect(Math.round(hx - hs / 2), Math.round(hy - hs * 0.1), hs, Math.max(1, Math.round(hs * 0.5))); }
  // front arm (right)
  limb([shR, J.eR || mid(shR, J.hR, 0.6), J.hR], uni.jersey, aw);
  dot(ctx, X(J.hR), Y(J.hR), aw, skin);
  if (a.glove) { const gh = a.glove === 'L' ? J.hL : J.hR; dot(ctx, X(gh), Y(gh), Math.max(2, Math.round(2.3 * u)), '#6b3f1d'); }
  // bat
  if (a.bat) {
    let ang;
    if (a.pose === 'bat') ang = 2.2; else if (a.pose === 'swing') ang = 2.4 - Math.min(1, a.t) * 3.9; else if (a.pose === 'bunt') ang = 0.05; else ang = 2.2;
    const hx2 = X(J.hR), hy2 = Y(J.hR), L = 10.5 * u;
    ctx.strokeStyle = a.batCol || '#c8a26a'; ctx.lineWidth = Math.max(1, Math.round(0.9 * u));
    ctx.beginPath(); ctx.moveTo(hx2, hy2); ctx.lineTo(hx2 + Math.cos(ang) * L * face * (a.pose === 'swing' ? 1 : -0.35) + (a.pose === 'bat' ? -0.2 * L * face : 0), hy2 - Math.sin(ang) * L * (a.pose === 'bunt' ? 0.1 : 1)); ctx.stroke();
  }
  ctx.restore();
}
function mid(a, b, k) { return [(a[0] + b[0]) / 2 + k, (a[1] + b[1]) / 2 - 0.5]; }
function dot(ctx, x, y, s, col) { ctx.fillStyle = col; const h = Math.max(1, Math.round(s)); ctx.fillRect(Math.round(x - h / 2), Math.round(y - h / 2), h, h); }
R.drawPlayer = drawPlayer;

// ---------------- cameras ----------------
R.pitchCam = function () { return makeCam([-30, 445, 50], [0, 0, 0.9], 8600); };
R.fieldCam = function (look, zoom) {
  const lx = look[0], ly = look[1];
  const pos = [lx * 0.25, -48 + Math.max(0, ly - 150) * 0.15, 52 + Math.max(0, ly - 120) * 0.1];
  return makeCam(pos, [lx * 0.85, ly, 0], zoom);
};

// ---------------- scene ----------------
R.drawScene = function (ctx, c, S) {
  const park = buildPark(S.park);
  const night = S.night;
  // sky
  const g = ctx.createLinearGradient(0, 0, 0, H);
  if (night) { g.addColorStop(0, '#05081a'); g.addColorStop(1, '#1d2b4a'); } else { g.addColorStop(0, '#5fa8e8'); g.addColorStop(1, '#bfe2ff'); }
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  if (!R._crowd || R._crowdKey !== S.homeCols.join()) { R._crowd = crowdPattern(ctx, S.homeCols); R._crowdKey = S.homeCols.join(); }
  // stands far → near
  const st = park.stands.map(s => ({ s, d: depth(c, s.c[0], s.c[1], s.c[2]) })).filter(o => o.d > -60).sort((a, b) => b.d - a.d);
  for (const o of st) { fillPoly(ctx, c, o.s.pts, R._crowd); }
  // walls
  const wl = park.walls.map(w => ({ w, d: depth(c, (w.a[0] + w.b[0]) / 2, (w.a[1] + w.b[1]) / 2, 2) })).sort((a, b) => b.d - a.d);
  for (const o of wl) {
    const w = o.w;
    fillPoly(ctx, c, [[w.a[0], w.a[1], 0], [w.b[0], w.b[1], 0], [w.b[0], w.b[1], w.h], [w.a[0], w.a[1], w.h]], w.fence ? S.wallCol : '#24406a');
    if (w.fence) line3(ctx, c, [w.a[0], w.a[1], w.h - 0.3], [w.b[0], w.b[1], w.h - 0.3], '#f3d23a', 0.5);
  }
  // ground
  fillPoly(ctx, c, park.boundary, night ? '#2f7d3a' : '#3f9b44');
  // mowing stripes in the outfield
  ctx.globalAlpha = 0.14;
  for (let r = 160; r < 420; r += 36) { const pts = []; for (let a = -44; a <= 44; a += 4) pts.push([r * Math.sin(a * Math.PI / 180), r * Math.cos(a * Math.PI / 180), 0]); for (let a = 44; a >= -44; a -= 4) pts.push([(r + 18) * Math.sin(a * Math.PI / 180), (r + 18) * Math.cos(a * Math.PI / 180), 0]); fillPoly(ctx, c, pts, '#d8ffb0'); }
  ctx.globalAlpha = 1;
  fillPoly(ctx, c, park.track, '#a9784a');
  fillPoly(ctx, c, park.dirt, '#b98552');
  fillPoly(ctx, c, park.ig, night ? '#327f3d' : '#45a34a');
  fillPoly(ctx, c, circlePts(0, 59.5, 9, 18), '#b98552');
  fillPoly(ctx, c, circlePts(0, 0, 13, 22), '#b98552');
  for (const b of [1, 2, 3]) { const p = E.baseXY(b); fillPoly(ctx, c, circlePts(p[0], p[1], 7, 12), '#b98552'); }
  // lines
  line3(ctx, c, [0, 0, 0], [park.lfP[0], park.lfP[1], 0], '#f5f5f5', 0.35);
  line3(ctx, c, [0, 0, 0], [park.rfP[0], park.rfP[1], 0], '#f5f5f5', 0.35);
  line3(ctx, c, [park.lfP[0], park.lfP[1], 0], [park.lfP[0], park.lfP[1], 40], '#f3d23a', 0.8);
  line3(ctx, c, [park.rfP[0], park.rfP[1], 0], [park.rfP[0], park.rfP[1], 40], '#f3d23a', 0.8);
  for (const sx of [-1, 1]) { const x0 = sx * 1.3, x1 = sx * 5.3; const bx = [[x0, -3, 0], [x1, -3, 0], [x1, 3, 0], [x0, 3, 0]]; for (let i = 0; i < 4; i++) line3(ctx, c, bx[i], bx[(i + 1) % 4], '#eeeeee', 0.25); }
  // bases, plate, rubber
  fillPoly(ctx, c, [[-0.71, 0.7, 0.02], [0.71, 0.7, 0.02], [0.71, 0, 0.02], [0, -0.71, 0.02], [-0.71, 0, 0.02]], '#fafafa');
  for (const b of [1, 2, 3]) { const p = E.baseXY(b); fillPoly(ctx, c, [[p[0] - 0.75, p[1] - 0.75, 0.3], [p[0] + 0.75, p[1] - 0.75, 0.3], [p[0] + 0.75, p[1] + 0.75, 0.3], [p[0] - 0.75, p[1] + 0.75, 0.3]], '#fafafa'); }
  fillPoly(ctx, c, [[-1, 60.3, 0.5], [1, 60.3, 0.5], [1, 60.8, 0.5], [-1, 60.8, 0.5]], '#fafafa');
};
R.shadow = function (ctx, c, x, y, rFt) {
  const p = proj(c, x, y, 0); if (!p) return;
  const rw = Math.max(1, rFt * p.s), rh = Math.max(1, rw * 0.35);
  ctx.fillStyle = 'rgba(0,0,0,0.28)'; ctx.beginPath(); ctx.ellipse(p.x, p.y, rw, rh, 0, 0, Math.PI * 2); ctx.fill();
};
R.drawBall = function (ctx, c, x, y, z, big) {
  R.shadow(ctx, c, x, y, 0.35);
  const p = proj(c, x, y, z); if (!p) return;
  const r = Math.max(1.6, 0.125 * p.s * (big || 1));
  if (r < 3) { ctx.fillStyle = 'rgba(0,0,0,0.6)'; ctx.beginPath(); ctx.arc(p.x, p.y, r + 1, 0, Math.PI * 2); ctx.fill(); }
  ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(p.x, p.y, r, 0, Math.PI * 2); ctx.fill();
  if (r > 2.5) { ctx.fillStyle = '#d33'; ctx.fillRect(Math.round(p.x - r * 0.4), Math.round(p.y - r * 0.2), 1, 1); }
};
// actors: [{x,y, pose, t, uni, tone, face, view, bat, glove, helmet, mask, hgt}]
R.drawActors = function (ctx, c, actors) {
  const list = [];
  for (const a of actors) { const p = proj(c, a.x, a.y, 0); if (!p) continue; list.push({ a, p }); }
  list.sort((m, n) => n.p.d - m.p.d);
  for (const { a, p } of list) {
    R.shadow(ctx, c, a.x, a.y, 1.1);
    let face = a.face;
    if (a.faceDir) { // world direction → screen direction
      const q = proj(c, a.x + a.faceDir[0], a.y + a.faceDir[1], 0);
      face = q && q.x < p.x ? -1 : 1;
    }
    drawPlayer(ctx, p.x, p.y, (a.hgt || 73) / 12 * p.s, Object.assign({}, a, { face }));
  }
};

// ---------------- HUD ----------------
function box(ctx, x, y, w, h, col, edge) {
  ctx.fillStyle = edge || '#0b0f1a'; ctx.fillRect(x - 1, y - 1, w + 2, h + 2);
  ctx.fillStyle = col || 'rgba(16,22,40,0.92)'; ctx.fillRect(x, y, w, h);
}
R.box = box;
R.scoreBug = function (ctx, g, extra) {
  const x = 6, y = 300, T = g.teams;
  box(ctx, x, y, 176, 54);
  for (const s of [0, 1]) {
    const yy = y + 4 + s * 16, t = T[s].team;
    ctx.fillStyle = t.col[0]; ctx.fillRect(x + 3, yy, 44, 13);
    ctx.fillStyle = t.col[1]; ctx.fillRect(x + 3, yy + 11, 44, 2);
    text(ctx, t.code, x + 8, yy + 3, '#fff', 1, 'left', '#000');
    text(ctx, String(g.score[s]), x + 66, yy + 3, '#fff', 1, 'right');
    for (let k = 0; k < 2; k++) { ctx.fillStyle = k < g.challenges[s] ? '#59c8ff' : '#33405a'; ctx.fillRect(x + 72 + k * 4, yy + 5, 2, 3); }
  }
  // inning
  text(ctx, (g.half === 0 ? '\x01' : '\x02') + g.inning, x + 86, y + 6, '#ffd84a', 1);
  // bases diamond
  const bx = x + 126, by = y + 14;
  const bp = [[bx + 9, by], [bx, by - 9], [bx - 9, by]];
  for (let i = 0; i < 3; i++) { const p = bp[i]; ctx.save(); ctx.translate(p[0], p[1]); ctx.rotate(Math.PI / 4); ctx.fillStyle = g.bases[i] ? '#ffd84a' : '#3a4560'; ctx.fillRect(-4, -4, 8, 8); ctx.restore(); }
  // outs
  for (let i = 0; i < 2; i++) { ctx.fillStyle = i < g.outs ? '#ff5a4a' : '#3a4560'; ctx.fillRect(x + 148 + i * 9, y + 8, 6, 6); }
  text(ctx, g.balls + '-' + g.strikes, x + 86, y + 22, '#fff', 1);
  if (extra && extra.clock != null) text(ctx, String(Math.max(0, Math.ceil(extra.clock))).padStart(2, '0'), x + 150, y + 22, extra.clock < 5 ? '#ff5a4a' : '#9fe0a0', 1);
  // pitcher line
  const P = g.pitcher(), pc = g.log.filter(e => e.k === 'pitch' && e.pit === P.id).length;
  text(ctx, 'P ' + pc, x + 86, y + 38, '#c8d0e0', 1);
  const en = g.energy(P.id); ctx.fillStyle = '#26304a'; ctx.fillRect(x + 120, y + 39, 50, 5); ctx.fillStyle = en > 60 ? '#56d364' : en > 25 ? '#f0c040' : '#ff5a4a'; ctx.fillRect(x + 120, y + 39, Math.round(50 * en / 100), 5);
  if (extra && extra.speedTag) text(ctx, extra.speedTag, x + 4, y + 38, '#fff', 1);
};
R.batterCard = function (ctx, g) {
  const B = g.batter(), today = g.log.filter(e => e.k === 'pa' && e.bat === B.id);
  const h = today.filter(e => ['1B', '2B', '3B', 'HR'].includes(e.res)).length, ab = today.filter(e => !['BB', 'IBB', 'HBP', 'SF', 'SH'].includes(e.res)).length;
  const notes = today.filter(e => ['HR', '2B', '3B', 'BB'].includes(e.res)).map(e => e.res).join(' ');
  const x = 190, y = 324;
  box(ctx, x, y, 260, 30);
  const s = g.bat; const slot = s.bi + 1;
  text(ctx, slot + '. ' + B.name, x + 4, y + 4, '#fff', 1);
  text(ctx, B.pos + '  ' + (B.bats === 'S' ? 'S' : B.bats) + '  CON ' + B.con + ' POW ' + B.pow + ' EYE ' + B.eye, x + 4, y + 17, '#9fb2d8', 1);
  text(ctx, today.length ? h + '-' + ab + (notes ? ' ' + notes : '') : 'FIRST AB', x + 256, y + 4, '#ffd84a', 1, 'right');
};
R.pitcherPanel = function (ctx, g, sel, human) {
  const P = g.pitcher(), x = 462, y = 286, n = P.pitches.length;
  const h = human ? 18 + n * 11 : 30;
  box(ctx, x, y + (68 - h), 172, h);
  const y0 = y + (68 - h);
  text(ctx, P.name, x + 4, y0 + 4, '#fff', 1);
  if (!human) { text(ctx, P.throws + 'HP  STF ' + P.stuff + ' CTL ' + P.ctrl, x + 4, y0 + 17, '#9fb2d8', 1); return; }
  P.pitches.forEach((q, i) => {
    const yy = y0 + 16 + i * 11, on = i === sel;
    if (on) { ctx.fillStyle = '#2f5aa8'; ctx.fillRect(x + 2, yy - 2, 168, 10); }
    text(ctx, (i + 1) + ' ' + q.t + ' ' + (E.PITCHES[q.t] ? E.PITCHES[q.t].name : q.t), x + 6, yy, on ? '#fff' : '#c8d0e0', 1);
    text(ctx, String(q.v), x + 150, yy, '#ffd84a', 1, 'right');
    ctx.fillStyle = '#26304a'; ctx.fillRect(x + 154, yy + 1, 12, 5); ctx.fillStyle = '#56d364'; ctx.fillRect(x + 154, yy + 1, Math.round(12 * (q.s - 25) / 74), 5);
  });
};
R.banner = function (ctx, b) {
  if (!b) return;
  const sc = b.big ? 3 : 2, w = textW(b.text, sc) + 24, x = W / 2 - w / 2, y = b.y || 70;
  box(ctx, x, y, w, 7 * sc + 14, b.bg || 'rgba(10,14,30,0.9)', b.edge || '#ffd84a');
  text(ctx, b.text, W / 2, y + 7, b.col || '#ffd84a', sc, 'center', '#000');
  if (b.sub) { const w2 = textW(b.sub, 1) + 12; box(ctx, W / 2 - w2 / 2, y + 7 * sc + 16, w2, 13); text(ctx, b.sub, W / 2, y + 7 * sc + 19, '#fff', 1, 'center'); }
};
R.ticker = function (ctx, s) {
  if (!s) return;
  const w = Math.min(628, textW(s, 1) + 10);
  box(ctx, 6, 6, w, 13, 'rgba(10,14,30,0.8)');
  text(ctx, s.length > 103 ? s.slice(0, 102) + '.' : s, 11, 9, '#e8eefc', 1);
};
R.hint = function (ctx, s) {
  if (!s) return;
  const w = textW(s, 1) + 10;
  ctx.fillStyle = 'rgba(0,0,0,0.55)'; ctx.fillRect(W / 2 - w / 2, 288, w, 11);
  text(ctx, s, W / 2, 290, '#d8e4ff', 1, 'center');
};
R.lineScoreCard = function (ctx, g, title) {
  const inn = Math.max(g.innings, g.inning), cw = 16, w = 90 + inn * cw + 3 * 22, x = Math.round(W / 2 - w / 2), y = 120;
  box(ctx, x, y, w, 66, 'rgba(10,14,30,0.95)', '#ffd84a');
  text(ctx, title || '', W / 2, y + 5, '#ffd84a', 1, 'center');
  for (let i = 0; i < inn; i++) text(ctx, String(i + 1), x + 70 + i * cw, y + 20, '#9fb2d8', 1, 'center');
  ['R', 'H', 'E'].forEach((k, j) => text(ctx, k, x + 70 + inn * cw + j * 22 + 6, y + 20, '#ffd84a', 1, 'center'));
  const box2 = E.boxScore(g);
  for (const s of [0, 1]) {
    const yy = y + 34 + s * 14, t = g.teams[s].team;
    ctx.fillStyle = t.col[0]; ctx.fillRect(x + 6, yy - 2, 40, 11);
    text(ctx, t.code, x + 10, yy, '#fff', 1);
    for (let i = 0; i < inn; i++) {
      const played = i < g.inning - 1 || (i === g.inning - 1 && (s === 0 || g.half === 1 || g.over));
      const v = box2.lineRuns[s][i] || 0;
      let str = played ? String(v) : '';
      if (g.over && s === 1 && i === g.inning - 1 && g.lineRuns[1][i] === 'X') str = 'X';
      text(ctx, str, x + 70 + i * cw, yy, '#fff', 1, 'center');
    }
    [g.score[s], box2.hits[s], box2.errs[1 - s] !== undefined ? g.errs[s] : 0].forEach((v, j) => text(ctx, String(v), x + 70 + inn * cw + j * 22 + 6, yy, '#fff', 1, 'center'));
  }
};
R.zoneOverlay = function (ctx, c, zone, col) {
  const a = proj(c, -8.5 / 12, 0.2, zone.top / 12), b = proj(c, 8.5 / 12, 0.2, zone.bot / 12);
  if (!a || !b) return null;
  const x0 = Math.min(a.x, b.x), x1 = Math.max(a.x, b.x), y0 = Math.min(a.y, b.y), y1 = Math.max(a.y, b.y);
  ctx.strokeStyle = col || 'rgba(255,255,255,0.55)'; ctx.lineWidth = 1;
  ctx.strokeRect(Math.round(x0) + 0.5, Math.round(y0) + 0.5, Math.round(x1 - x0), Math.round(y1 - y0));
  ctx.strokeStyle = 'rgba(255,255,255,0.18)';
  for (let i = 1; i < 3; i++) { const xx = Math.round(x0 + (x1 - x0) * i / 3) + 0.5, yy = Math.round(y0 + (y1 - y0) * i / 3) + 0.5; ctx.beginPath(); ctx.moveTo(xx, y0); ctx.lineTo(xx, y1); ctx.moveTo(x0, yy); ctx.lineTo(x1, yy); ctx.stroke(); }
  return { x0, x1, y0, y1 };
};
R.zonePoint = function (c, xIn, zIn) { return proj(c, xIn / 12, 0.2, zIn / 12); };
R.meterBar = function (ctx, x, y, m) {
  // vertical pitch meter: value 0..1 bottom→top, release line at m.line, green window ±m.gw
  const h = 90, w = 10;
  box(ctx, x, y, w, h, '#101828');
  const Y = v => y + h - v * h;
  ctx.fillStyle = 'rgba(255,60,60,0.35)'; ctx.fillRect(x, Y(1), w, Y(0.85) - Y(1));
  ctx.fillStyle = '#3a8f3a'; ctx.fillRect(x, Y(m.line + m.gw), w, Math.max(2, Y(m.line - m.gw) - Y(m.line + m.gw)));
  ctx.fillStyle = '#7dff7d'; ctx.fillRect(x, Y(m.line + m.gw * 0.3), w, Math.max(1, Y(m.line - m.gw * 0.3) - Y(m.line + m.gw * 0.3)));
  ctx.fillStyle = '#fff'; ctx.fillRect(x - 2, Math.round(Y(m.line)), w + 4, 1);
  if (m.effort != null) { ctx.fillStyle = '#ffd84a'; ctx.fillRect(x - 3, Math.round(Y(m.effort)), w + 6, 2); }
  ctx.fillStyle = '#ffffff'; ctx.fillRect(x - 3, Math.round(Y(m.v)) - 1, w + 6, 3);
};
R.throwMeter = function (ctx, x, y, v, g0, g1) {
  const w = 44, h = 7;
  box(ctx, x - w / 2, y, w, h, '#101828');
  ctx.fillStyle = '#3a8f3a'; ctx.fillRect(x - w / 2 + Math.round(g0 * w), y, Math.round((g1 - g0) * w), h);
  ctx.fillStyle = '#ffd84a'; ctx.fillRect(x - w / 2, y + 2, Math.round(Math.min(1, v) * w), 3);
};
})(typeof window !== 'undefined' ? window : globalThis);
