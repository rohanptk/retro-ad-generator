// Ep 2 "Zero Bugs!": a proud software factory is overrun by insects. Flat cut-outs, all drawn here. Words come from lines.json.
window.SCENES = (K, V) => {
const { W, H, PI, TAU, clamp, ph, out3, back, lerp, rnd, split, sparkle } = K, { typed, hei } = V, { ACC, PAPER, MAIN } = V.c;
const SHOTS = {
  s1: { pal: 'blue' }, s2: { pal: 'none' }, s3: { pal: 'blue' }, s4: { pal: 'deep' }, s5: { pal: 'blue' }, s6: { pal: 'deep' },
  s7: { pal: 'none', frame: false }, s8: { pal: 'none', frame: false },
};
const by = (ls, id) => ls.find(l => l.id === id);
const fillP = (x, col, pts) => { x.fillStyle = col; x.beginPath(); pts.forEach(p => x.lineTo(...p)); x.closePath(); x.fill(); };
const oval = (x, col, cx, cy, rx, ry, r = 0) => { x.fillStyle = col; x.beginPath(); x.ellipse(cx, cy, rx, ry, r, 0, TAU); x.fill(); };
const box = (x, col, a, b, w, h, r = 0) => { x.fillStyle = col; x.beginPath(); x.roundRect(a, b, w, h, r); x.fill(); };
const grad = (x, y0, y1, ...cs) => { const g = x.createLinearGradient(0, y0, 0, y1); cs.forEach((c, i) => g.addColorStop(i / (cs.length - 1), c)); return g; };
// two (or one) typed headline rows
const title = (x, l, f, y0, gap, size, sty, stag = 3, mod) => { let n = 0; return split(l.text, l.lang).flatMap((cs, r) => { const k = n; n += cs.length; return typed(x, cs, y0 + r * gap, size, l.lang, sty, f, k * stag, stag, mod && ((i, s) => mod(i + k, s))); }); };

// ---------- insects, seen from above, head towards -y, about 200 px long at s = 1 ----------
const BUG = { lady: ['#e0241b', '#7a0c08', '#1a1210'], stag: ['#7a3d17', '#341505', '#220d04'], jewel: ['#1fae5a', '#07542a', '#0c2417'], gold: ['#f0a71c', '#8a4c06', '#2c1704'] }, KIND = Object.keys(BUG);
function bug(x, cx, cy, s, rot, f, kind = 'lady') {
  const [hi, lo, dark] = BUG[kind]; x.save(); x.translate(cx, cy); x.rotate(rot); x.scale(s, s);
  const legs = (col, w) => { x.strokeStyle = col; x.lineWidth = w; x.lineCap = x.lineJoin = 'round'; x.beginPath();
    for (const d of [-1, 1]) for (let i = 0; i < 3; i++) { const q = Math.sin(f * 1.1 + i * 2.1 + (d > 0 ? PI : 0)) * 12, y = -28 + i * 36; x.moveTo(d * 45, y); x.lineTo(d * 88, y - 16 + i * 14 + q); x.lineTo(d * 108, y + 8 + i * 20 + q); }
    for (const d of [-1, 1]) if (kind === 'stag') { x.moveTo(d * 14, -92); x.quadraticCurveTo(d * 62, -130, d * 22, -168); x.moveTo(d * 40, -128); x.lineTo(d * 20, -132); } else { x.moveTo(d * 12, -90); x.quadraticCurveTo(d * 24, -122, d * 48, -126); } x.stroke(); };
  legs(PAPER, 24); oval(x, PAPER, 0, 14, 75, 94); oval(x, PAPER, 0, -72, 50, 38);       // pale sticker edge keeps dark bugs readable on blue
  legs(dark, 12); oval(x, dark, 0, -72, 40, 29); oval(x, dark, 0, 14, 66, 85);
  const g = x.createRadialGradient(-22, -18, 6, 0, 14, 92); g.addColorStop(0, hi); g.addColorStop(.55, hi); g.addColorStop(1, lo); oval(x, g, 0, 18, 60, 78);
  x.strokeStyle = dark; x.lineWidth = 6; x.beginPath(); x.moveTo(0, -56); x.lineTo(0, 94); x.stroke();
  if (kind === 'lady') for (const [a, b] of [[30, -14], [34, 32], [18, 66]]) for (const d of [-1, 1]) oval(x, dark, d * a, b, 12, 13);
  oval(x, '#fff', -17, -78, 10, 10); oval(x, '#fff', 17, -78, 10, 10); oval(x, '#000', -15, -81, 5, 5); oval(x, '#000', 19, -81, 5, 5);
  oval(x, 'rgba(255,255,255,.55)', -26, -18, 9, 20, .5); x.restore();
}
const swarm = (i, f) => {                             // wandering path of bug i: [x, y, size, heading, kind]
  const a = rnd(i * 5) * TAU, side = i % 4, sp = 6 + rnd(i * 5 + 1) * 9, k = rnd(i * 5 + 2), t = f - rnd(i * 5 + 4) * 16;
  const p = u => { const m = -140 + sp * u * 1.6, w = Math.sin(u * .12 + a) * 50; return side === 0 ? [m, 300 + k * 1400 + w] : side === 1 ? [W - m, 300 + k * 1400 + w] : side === 2 ? [60 + k * 960 + w, H - m] : [60 + k * 960 + w, 420 + m]; };
  const [px, py] = p(t), [qx, qy] = p(t + 1); return [px, py, .5 + rnd(i * 5 + 3) * .65, Math.atan2(qy - py, qx - px) + PI / 2, KIND[i % 4]];
};

// ---------- props ----------
function certificate(x, cx, cy, s, rot, text) {
  x.save(); x.translate(cx, cy); x.rotate(rot); x.scale(s, s);
  box(x, 'rgba(2,8,40,.45)', -334, -224, 700, 480, 10); box(x, '#8a5a10', -350, -240, 700, 480, 12); box(x, '#f2c53a', -342, -232, 684, 464, 8); box(x, '#fff3cf', -306, -196, 612, 392);
  x.strokeStyle = MAIN; x.lineWidth = 7; x.strokeRect(-286, -176, 572, 352);
  const n = [...text].reduce((a, c) => a + (c < '~' ? .68 : 1), 0); hei(x, text, 0, -40, Math.min(170, 520 / n), MAIN);
  box(x, '#b58a3a', -210, 88, 190, 10); box(x, '#b58a3a', -210, 118, 130, 10);
  x.save(); x.translate(180, 92); fillP(x, '#a50d22', [[-34, 20], [-50, 104], [-22, 88], [0, 110], [0, 20]]); fillP(x, '#a50d22', [[34, 20], [50, 104], [22, 88], [0, 110], [0, 20]]);
  x.fillStyle = MAIN; K.star5(x, 0, 0, 66, 0, 16, .84); oval(x, '#f2c53a', 0, 0, 42, 42); oval(x, MAIN, 0, 0, 33, 33); x.restore(); x.restore();
}
const land = (f, t0) => { const u = ph(f, t0, t0 + 8); return [lerp(2.6, 1, out3(u)), lerp(.9, 0, out3(u)), u > 0]; };       // flies towards the wall and sticks: [scale, turn, visible]
function carton(x, cx, cy, s, text) {                 // the product: a proud plain box
  x.save(); x.translate(cx, cy); x.scale(s, s); oval(x, 'rgba(0,0,0,.35)', 20, 232, 320, 44);
  fillP(x, '#8f0a20', [[170, -190], [270, -250], [270, 160], [170, 230]]); fillP(x, '#f0455c', [[-230, -190], [170, -190], [270, -250], [-120, -250]]); box(x, MAIN, -230, -190, 400, 420);
  box(x, ACC, -230, -120, 400, 200); hei(x, text, -30, -16, 176, MAIN); box(x, PAPER, -190, 120, 320, 16); box(x, PAPER, -190, 154, 220, 16); x.restore();
}
function factory(x, f) {
  x.fillStyle = grad(x, 0, 1300, '#2f7ed0', '#a9d8ee', '#f4ecc8'); x.fillRect(0, 0, W, H);
  for (const [a, h, p] of [[150, 560, 0], [300, 470, 5], [900, 620, 9]]) {
    for (let i = 0; i < 7; i++) { const u = ((f + p) / 40 + i / 7) % 1; oval(x, `rgba(250,250,245,${.85 * (1 - u)})`, a + 40 + u * 170, 1180 - h - u * 210, 34 + u * 70, 28 + u * 52); }
    fillP(x, '#a5472e', [[a, 1200], [a + 14, 1180 - h], [a + 74, 1180 - h], [a + 88, 1200]]); box(x, PAPER, a + 12, 1220 - h, 65, 26); box(x, PAPER, a + 9, 1290 - h, 70, 26);
  }
  for (let i = 0; i < 4; i++) fillP(x, i % 2 ? '#c9694a' : '#b95a3e', [[i * 270, 1230], [i * 270, 960], [i * 270 + 270, 860], [i * 270 + 270, 1230]]);      // saw-tooth roofs
  box(x, '#b95a3e', 0, 1030, W, 330); for (let i = 0; i < 9; i++) { box(x, '#fbe9a8', 34 + i * 118, 1080, 76, 100); box(x, '#8c3f29', 68 + i * 118, 1080, 8, 100); }
  x.fillStyle = grad(x, 1340, H, '#d9c79a', '#a58c5c'); x.fillRect(0, 1340, W, H - 1340); fillP(x, '#efe0b6', [[330, 1340], [750, 1340], [1010, H], [70, H]]);
  for (const a of [96, 884]) { box(x, '#e9dcc0', a, 1010, 100, 400); box(x, '#c5b48e', a + 78, 1010, 22, 400); box(x, MAIN, a - 14, 984, 128, 36); }
}
function director(x, f) {                             // an invented cartoon man: no real person's likeness
  const bob = Math.sin(f * .21) * 5, cx = 520, y = 1075 + bob, look = Math.sin(f * .13);
  fillP(x, '#5b6b7d', [[90, H], [130, 1500], [330, 1370], [710, 1370], [910, 1500], [950, H]]); fillP(x, '#46535f', [[430, 1375], [520, 1560], [610, 1375], [560, H], [480, H]]);
  fillP(x, PAPER, [[430, 1360], [520, 1470], [610, 1360]]); fillP(x, MAIN, [[494, 1440], [546, 1440], [562, 1600], [520, 1640], [478, 1600]]);
  box(x, '#46535f', 660, 1580, 150, 16); box(x, '#dfe6ec', 690, 1530, 14, 60, 4); box(x, MAIN, 722, 1530, 14, 60, 4);
  box(x, '#d99a6c', 440, 1325 + bob, 160, 130, 40); oval(x, '#efb788', cx - 212, y + 40, 38, 62); oval(x, '#efb788', cx + 212, y + 40, 38, 62);
  box(x, '#f4c396', cx - 205, y - 230, 410, 520, 170); oval(x, 'rgba(226,110,80,.45)', cx - 130, y + 120, 48, 34); oval(x, 'rgba(226,110,80,.45)', cx + 130, y + 120, 48, 34);
  x.fillStyle = '#1b1a1f'; x.beginPath(); x.moveTo(cx - 212, y - 20); x.quadraticCurveTo(cx - 240, y - 275, cx, y - 285); x.quadraticCurveTo(cx + 240, y - 275, cx + 212, y - 20); x.quadraticCurveTo(cx + 190, y - 140, cx + 120, y - 165); x.quadraticCurveTo(cx - 60, y - 130, cx - 150, y - 170); x.quadraticCurveTo(cx - 190, y - 120, cx - 212, y - 20); x.fill();
  box(x, '#1b1a1f', cx - 150, y - 66, 110, 22, 11); oval(x, '#fff', cx - 95, y + 14, 44, 40); oval(x, '#1b1a1f', cx - 95 + look * 14, y + 16, 18, 20); x.strokeStyle = '#2a2630'; x.lineWidth = 12; x.strokeRect(cx - 160, y - 34, 130, 96); x.beginPath(); x.moveTo(cx - 30, y); x.lineTo(cx + 24, y); x.stroke();
  oval(x, '#e3a274', cx, y + 100, 36, 26); x.strokeStyle = '#7a3524'; x.lineWidth = 13; x.lineCap = 'round'; x.beginPath(); x.moveTo(cx - 64, y + 196); x.quadraticCurveTo(cx, y + 176, cx + 64, y + 196); x.stroke();
  const mx = cx + 118 + look * 12, my = y + 20;      // magnifier: one proud enormous eye, searching everywhere but up
  x.save(); x.translate(mx, my); x.rotate(-.5); box(x, '#7a4216', -24, 150, 48, 270, 22); x.restore();
  oval(x, '#efb788', mx + 176, my + 330, 82, 72, .5); for (let i = 0; i < 4; i++) box(x, '#efb788', mx + 98, my + 280 + i * 34, 90, 32, 16);
  oval(x, '#e2b13c', mx, my, 168, 168); oval(x, '#e4f4fb', mx, my, 142, 142); oval(x, '#fff', mx, my + 4, 122, 104); oval(x, '#5a3418', mx + look * 26, my + 8, 62, 66); oval(x, '#120c08', mx + look * 26, my + 8, 34, 38); oval(x, '#fff', mx + look * 26 - 22, my - 16, 15, 15);
  fillP(x, 'rgba(255,255,255,.35)', [[mx - 110, my - 70], [mx - 60, my - 118], [mx + 20, my - 136], [mx - 128, my + 6]]);
}
function wallSocket(x, f) {                           // a beetle heaves the plug out
  x.fillStyle = grad(x, 0, H, '#e8dcb8', '#c4b283'); x.fillRect(0, 0, W, H); box(x, '#5f7f6b', 0, 1240, W, H - 1240); box(x, '#3f5a4a', 0, 1228, W, 20);
  box(x, 'rgba(60,40,10,.3)', 352, 712, 300, 340, 26); box(x, '#fdf8e8', 338, 696, 300, 340, 26); for (const d of [-1, 1]) box(x, '#2b241c', 488 + d * 46 - 10, 830, 20, 74, 6);
  const u = ph(f, 3, 9) ** 2, px = 488 + u * 250, py = 868 + Math.sin(u * PI) * -60, tug = f < 4 ? Math.sin(f * 2.6) * 6 : 0;
  x.strokeStyle = '#221d1a'; x.lineWidth = 34; x.lineCap = 'round'; x.beginPath(); x.moveTo(px + 120, py); x.bezierCurveTo(px + 330, py, 700, 1500, 1160, 1420); x.stroke();
  x.save(); x.translate(px + tug, py); x.rotate(u * .35); if (u > 0) for (const d of [-1, 1]) box(x, '#c9a23a', -110, d * 40 - 9, 80, 18, 4); box(x, '#221d1a', -52, -84, 180, 168, 34); box(x, '#4a423c', -30, -58, 40, 116, 12); x.restore();
  if (u > 0 && u < 1) { x.fillStyle = ACC; K.star5(x, 440, 850, 90, f, 8, .4); }
  bug(x, px + 330 + tug, py + 30, 1.25, PI / 2 + u * .2, f * 1.6, 'stag');
}

// ---------- outdoors ----------
const ridge = (x, y, amp, seed, col, step = 60) => { x.fillStyle = col; x.beginPath(); x.moveTo(0, H); for (let i = 0; i <= W / step; i++) x.lineTo(i * step, y - amp * (.5 * rnd(seed + i) + .5 * Math.sin(i * step / 210 + seed) + .3 * Math.sin(i * step / 83 + seed * 2))); x.lineTo(W, H); x.fill(); };
const hill = (x, y, amp, p, len, a, b) => { x.fillStyle = grad(x, y - amp, y + 420, a, b); x.beginPath(); x.moveTo(0, H); for (let i = 0; i <= 54; i++) x.lineTo(i * 20, y - amp * Math.sin(i * 20 / len + p)); x.lineTo(W, H); x.fill(); };
function butterfly(x, cx, cy, s, rot, f) {
  const k = .25 + .75 * Math.abs(Math.sin(f * .42)); x.save(); x.translate(cx, cy); x.rotate(rot); x.scale(s, s);
  for (const d of [-1, 1]) { x.save(); x.scale(d * k, 1); for (const [q, c] of [[1, '#3a1604'], [.8, '#ff8a1c'], [.42, '#ffd45a']]) { oval(x, c, 62, -40, 66 * q, 50 * q, -.6); oval(x, c, 50, 40, 48 * q, 40 * q, .6); } x.restore(); }
  oval(x, '#2a1206', 0, 0, 9, 52); x.strokeStyle = '#2a1206'; x.lineWidth = 4; x.beginPath(); x.moveTo(0, -46); x.quadraticCurveTo(-10, -80, -28, -88); x.moveTo(0, -46); x.quadraticCurveTo(10, -80, 28, -88); x.stroke(); x.restore();
}
function meadow(x, f) {
  x.fillStyle = grad(x, 0, 1250, '#2f8fdc', '#8fd0f0', '#fff0c4'); x.fillRect(0, 0, W, H);
  let g = x.createRadialGradient(800, 640, 20, 800, 640, 560); g.addColorStop(0, 'rgba(255,252,220,1)'); g.addColorStop(.14, 'rgba(255,240,170,.85)'); g.addColorStop(1, 'rgba(255,230,150,0)'); x.fillStyle = g; x.fillRect(0, 0, W, H);
  for (const [a, b, s] of [[180, 760, 1], [690, 180, .8], [980, 820, .7]]) for (let i = 0; i < 6; i++) oval(x, 'rgba(255,255,250,.75)', a + f * .5 + (i - 2.5) * 52 * s, b + Math.sin(i * 2.2) * 14 * s, 62 * s, (30 + 18 * Math.sin(i * .63)) * s);
  ridge(x, 1010, 210, 7, '#8fb4d2', 90); ridge(x, 1090, 150, 21, '#6a9ab0', 72); ridge(x, 1150, 70, 40, '#4b8579', 40);
  hill(x, 1240, 50, .6, 260, '#7fbf4d', '#3f8a35'); hill(x, 1330, 60, 2.9, 330, '#a4d254', '#4a9a38'); x.fillStyle = '#e8cf94'; x.beginPath(); x.moveTo(400, H); x.bezierCurveTo(520, 1660, 860, 1560, 640, 1420); x.quadraticCurveTo(590, 1372, 690, 1330); x.lineTo(716, 1332); x.quadraticCurveTo(650, 1376, 730, 1420); x.bezierCurveTo(980, 1560, 800, 1700, 820, H); x.fill();      // a path that leads out of the picture
  for (let i = 0; i < 190; i++) { const u = rnd(i * 3), y = 1430 + u * 500, a = rnd(i * 3 + 1) * W, h = 40 + u * 130, sw = Math.sin(f * .09 + a * .01) * h * .18; if (Math.abs(a - 640) < 190 * (.4 + u) && i % 4) continue;
    x.strokeStyle = i % 3 ? '#2f7a2c' : '#86c648'; x.lineWidth = 5 + u * 8; x.lineCap = 'round'; x.beginPath(); x.moveTo(a, y); x.quadraticCurveTo(a, y - h * .6, a + sw, y - h); x.stroke();
    if (i % 5 === 0) { const c = ['#fff', '#ffd83d', '#f0526a'][i % 3], r = 9 + u * 13; for (let k = 0; k < 5; k++) oval(x, c, a + sw + Math.cos(k * TAU / 5) * r, y - h + Math.sin(k * TAU / 5) * r, r * .72, r * .72); oval(x, '#d98a12', a + sw, y - h, r * .55, r * .55); } }
}

// ---------- shots ----------
const DRAW = {
  s1(x, f, ls) {
    const l = by(ls, 'l1'), s = title(x, l, f, 660, 400, 400, 'gold', 5), n = [...l.text.replace('\n', '')].length, i = clamp(Math.floor(f / 5) + 1, 0, n - 1);
    if (f < n * 5 && f % 6 < 4) box(x, PAPER, s[i][0] - 70, s[i][1] + 190, 140, 18);
    box(x, ACC, 140, 1330, 800 * ph(f, 26, 34), 10); bug(x, 1010 - f * 12, 1284, .42, -PI / 2, f, 'lady');      // the first bug, easy to miss
  },
  s2(x, f, ls) {
    factory(x, f); title(x, by(ls, 'l2'), f, 400, 280, 300, 'red', 3); const u = back(ph(f, 10, 18), 1.4); carton(x, lerp(1500, 540, u), 1420, .92, '软件');
    if (f > 24) bug(x, 300 + f * 2, 1205 - Math.abs(Math.sin(f * .4)) * 6, .5, PI / 2, f, 'jewel');
  },
  s3(x, f, ls) {
    const [s, r, on] = land(f, 0); if (on) certificate(x, 540, 1070, 1.25 * s, r - .02, by(ls, 'c1').text); title(x, by(ls, 'l3'), f, 340, 250, 260, 'white', 3);
    bug(x, -80 + f * 17, 1395 + Math.sin(f * .5) * 5, .85, PI / 2, f, 'lady'); if (f > 8) sparkle(x, 880, 800, 90, f, 3);
  },
  s4(x, f, ls) {
    [['c2', 330, 900, .82, -.09, 1], ['c3', 740, 1130, .82, .08, 8], ['c1', 400, 1390, .82, -.04, 16]].forEach(([id, a, b, k, r, t]) => { const [s, q, on] = land(f, t); const c = by(ls, id)?.text || '零BUG奖'; if (on) certificate(x, a, b, k * s, r + q, c); });
    title(x, by(ls, 'l4'), f, 340, 250, 260, 'white', 3);
    [[180, 780, 'stag', 6], [560, 960, 'lady', 10], [900, 1020, 'jewel', 15], [640, 1240, 'gold', 18], [230, 1460, 'lady', 24], [610, 1430, 'stag', 28]].forEach(([a, b, k, t], i) => { const u = out3(ph(f, t, t + 10)), d = i % 2 ? 1 : -1; if (f >= t) bug(x, a + d * (1 - u) * 700 + Math.sin(f * .3 + i) * 8, b + (1 - u) * 160, .72, d * (.4 + (1 - u)) + Math.sin(f * .25 + i) * .15, f, k); });
  },
  s5(x, f, ls) {
    for (let r = 0; r < 5; r++) for (let c = 0; c < 3; c++) certificate(x, 190 + c * 350, 720 + r * 240, .47, Math.sin(r * 3 + c * 5) * .09 + Math.sin(f * .8 + r + c) * .012, ['零BUG奖', '优质产品', '质量信得过'][(r + c) % 3]);
    const carry = (i, s) => { const t = Math.max(0, f - 22 - (i * 7 % 6) * 2), d = i % 2 ? 1 : -1; return [s[0] + d * t * t * .5, s[1] + Math.sin(t * .5) * 14 - t * 3, 1, d * t * .025, 1]; };
    const l = by(ls, 'l5'), slots = title(x, l, f, 340, 250, 260, 'gold', 2, carry);
    for (let i = 0; i < 44; i++) { const [a, b, s, r, k] = swarm(i, f + 12); if (b > 720) bug(x, a, b, s, r, f + i, k); }
    slots.forEach((s, i) => { const p = carry(i, s), d = i % 2 ? 1 : -1; if (f > 14 + i) bug(x, p[0] + d * 20, p[1] + 118, .55, d * PI / 2, f * 1.5 + i, KIND[i % 4]); });
  },
  s6(x, f, ls) {
    for (const [a, b, r, t] of [[200, 790, -.06, '优质产品'], [880, 790, .06, '零BUG奖']]) certificate(x, a, b, .42, r, t);
    director(x, f); const u = out3(ph(f, 8, 20)), bob = Math.sin(f * .21) * 5; if (f >= 8) bug(x, lerp(1200, 520, u), lerp(520, 845, u) + bob, 1.3, Math.sin(f * .16) * .1 + (1 - u) * -1.2, f * .7, 'stag');
    title(x, by(ls, 'l6'), f, 270, 215, 225, 'white', 3);
    for (const [i, a, b, k] of [[1, 170, 1560, 'lady'], [2, 850, 1690, 'gold'], [3, 330, 1760, 'jewel']]) if (f > i * 9) bug(x, a, b - (f - i * 9) * 2.4, .62, Math.sin(f * .2 + i) * .25, f + i, k);
  },
  s7(x, f) {                                          // the picture tube collapses to a line, a dot, nothing
    if (f < 10) return wallSocket(x, f); x.fillStyle = '#050507'; x.fillRect(0, 0, W, H); const a = ph(f, 10, 13), b = ph(f, 13, 17), w = lerp(W, 14, b), h = lerp(620, 12, out3(a)), al = 1 - ph(f, 18, 28); x.globalAlpha = al;
    const g = x.createRadialGradient(540, 960, 0, 540, 960, 200); g.addColorStop(0, 'rgba(190,215,255,.5)'); g.addColorStop(1, 'rgba(120,160,255,0)'); x.fillStyle = g; x.fillRect(0, 700, W, 520); box(x, '#e9f1ff', 540 - w / 2, 960 - h / 2, w, h, Math.min(w, h) / 2); x.globalAlpha = 1;
  },
  s8(x, f, ls) {
    meadow(x, f); const e1 = by(ls, 'e1'), e2 = by(ls, 'e2'), t = f + K.T0; title(x, by(ls, 'l7'), f - 3, 370, 235, 235, 'leaf', 4);
    const p = f * .045; butterfly(x, 560 + Math.sin(p * 1.3) * 300, 905 + Math.sin(p * 2.1) * 50, 1.05, Math.cos(p * 1.3) * .5, f); butterfly(x, 260 + f * 1.2, 1390 - Math.sin(p * 2) * 60, .6, .4, f + 5);
    [e1, e2].forEach((l, i) => { if (t < l.start) return; const n = Math.floor((t - l.start) / 2) + 1, y = 1070 + i * 112; box(x, 'rgba(10,31,102,.88)', 170, y - 48, 740, 96); hei(x, [...l.text].slice(0, n).join(''), 206, y + 2, 76, ACC, 900, 'left'); });
    bug(x, 880, 1420 - f * .25, .75, -.2 + Math.sin(f * .1) * .1, f, 'lady');
    if (f < 9) { x.fillStyle = `rgba(5,5,7,${1 - f / 9})`; x.fillRect(0, 0, W, H); }
  },
};
return { SHOTS, DRAW };
};
