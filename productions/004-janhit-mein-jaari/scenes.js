// Ad 004 "Janhit Mein Jaari": a grave printed-poster health notice that breaks into a song. Words come from lines.json.
window.SCENES = (K, V) => {
const { W, H, PI, TAU, ph, back, out3, lerp, rnd } = K, { shape, oval, box, poly, line, grad, word, title, person, grass } = V, { ACC, PAPER, MAIN, INK } = V.c;
const SHOTS = Object.fromEntries(['s1', 's2', 's3', 's4', 's5', 's6'].map(s => [s, { pal: 'none' }]));
const by = (ls, id) => ls.find(l => l.id === id);
const GRAVE = { skin: '#b97c4e', hair: 'short', tache: true, specs: true, kind: 'jacket', cloth: '#3b3a4a', mouth: 'frown', brow: [[2, -12], [2, -12]] };
const SON = { skin: '#c08a60', hair: 'messy', kind: 'tee', cloth: '#8a8f9c', eye: 'stare', bags: true, mouth: 'flat' };
const MUM = { skin: '#b97c4e', hair: 'bun', kind: 'sari', cloth: '#5b4a52', cloth2: '#d8cfc0', bindi: true };
const grey = x => { x.save(); x.globalCompositeOperation = 'saturation'; x.fillStyle = '#808080'; x.fillRect(0, 0, W, H); x.restore(); };
const rays = (x, cx, cy, a, b, n = 22) => { x.fillStyle = a; x.fillRect(0, 0, W, H); x.fillStyle = b; for (let i = 0; i < n; i++) { const t = i * TAU / n; x.beginPath(); x.moveTo(cx, cy); x.lineTo(cx + Math.cos(t) * 2400, cy + Math.sin(t) * 2400); x.lineTo(cx + Math.cos(t + PI / n) * 2400, cy + Math.sin(t + PI / n) * 2400); x.fill(); } };
const dots = (x, y0, y1, up) => { x.fillStyle = 'rgba(20,14,12,.55)'; for (let b = y0, r = 0; b < y1; b += 17, r++) { const u = (b - y0) / (y1 - y0), q = 11 * (up ? 1 - u : u); if (q > 1) for (let a = r % 2 * 10; a < W; a += 20) { x.beginPath(); x.arc(a, b, q, 0, TAU); x.fill(); } } };      // coarse print dots
function computer(x, cx, cy, s, glow) {
  x.save(); x.translate(cx, cy); x.scale(s, s); if (glow) { const g = x.createRadialGradient(0, 0, 60, 0, 0, 420); g.addColorStop(0, 'rgba(255,255,240,.8)'); g.addColorStop(1, 'rgba(255,255,240,0)'); x.fillStyle = g; x.fillRect(-420, -420, 840, 840); }
  box(x, '#d9d0bd', -170, -150, 340, 270, 26, 9); box(x, '#f6f8ec', -132, -116, 264, 186, 20, 7); box(x, '#d9d0bd', -80, 120, 160, 34, 0, 8); box(x, '#c9bfa9', -190, 150, 380, 54, 12, 8); for (let i = 0; i < 3; i++) box(x, INK, -104, -84 + i * 40, [170, 120, 60][i], 14, 4, 0); x.restore();
}
function hunched(x, cx, cy, s) {                      // the case study: a silhouette folded over the keys
  x.save(); x.translate(cx, cy); x.scale(s, s); shape(x, '#17110f', q => { q.moveTo(-150, 250); q.bezierCurveTo(-250, 60, -190, -130, -20, -130); q.bezierCurveTo(20, -130, 30, -90, 30, -40); q.lineTo(150, 60); q.lineTo(140, 100); q.lineTo(0, 50); q.lineTo(20, 250); q.closePath(); }, 0); oval(x, '#17110f', 66, -128, 66, 72, 0, .5); oval(x, '#17110f', 40, -160, 62, 50, 0, -.5); x.restore();
}
function note(x, y0, y1) { box(x, '#efe8d8', 60, y0, W - 120, y1 - y0, 0, 12); box(x, null, 80, y0 + 20, W - 160, y1 - y0 - 40, 0, 4); }
const DRAW = {
  s1(x, f, ls) {
    x.fillStyle = '#26211f'; x.fillRect(0, 0, W, H); dots(x, 1100, H); note(x, 420, 1420); box(x, INK, 100, 460, W - 200, 170, 0, 0); word(x, by(ls, 'c1').text, 540, 545, 112, 'noticeW');
    title(x, by(ls, 'l1').text, f, 850, 270, 270, 'notice', 6, 820, 4); box(x, INK, 300, 1300, 480 * ph(f, 20, 32), 12, 0, 0); grey(x);
  },
  s2(x, f, ls) {
    x.fillStyle = '#8b8378'; x.fillRect(0, 0, W, H); dots(x, 0, 1000, true); note(x, 170, 700); title(x, by(ls, 'l2').text, f, 280, 158, 150, 'notice', 6, 820);
    box(x, '#efe8d8', 510, 770, 500, 500, 0, 12);
    hunched(x, 670, 1045, .82); computer(x, 890, 1060, .5); box(x, INK, 540, 1168, 440, 12, 0, 0); line(x, q => { q.moveTo(610, 810); q.quadraticCurveTo(560, 850, 590, 930); }, 8); poly(x, INK, [[575, 915], [610, 920], [597, 955]], 0); word(x, '!', 640, 832, 80, 'notice');
    person(x, 300, 985, 1.12, { ...GRAVE, look: .5, arms: [[[-240, 420], [-110, 470], 0], [[270, 380], [262, 190], .75, 'point']] });
    box(x, '#5a5048', -20, 1480, W + 40, 460, 0, 10); box(x, '#6d6258', -20, 1466, W + 40, 44, 0, 8); line(x, q => { q.moveTo(470, 1470); q.quadraticCurveTo(470, 1400, 400, 1360); }, 14); box(x, '#26201d', 340, 1312, 92, 64, 28, 7); grey(x);
  },
  s3(x, f, ls) {
    rays(x, 760, 1050, '#b8b0a2', '#a39b8d'); dots(x, 900, 1700); note(x, 170, 520); title(x, by(ls, 'l3').text, f, 268, 160, 170, 'notice', 5, 820);
    person(x, 275, 900, 1.05, { ...MUM, look: .8, mouth: f > 24 ? 'frown' : 'smile', eye: f > 24 ? 'stare' : 'open', brow: f > 24 ? [[16, 20], [16, 20]] : 0, arms: [[[-210, 420], [40, 455], 0], [[230, 400], [150, 455], 0]] });
    oval(x, '#d5d9da', 385, 1358, 190, 46, 9); oval(x, '#f0ece0', 330, 1340, 62, 24, 6); oval(x, '#7d5a34', 440, 1330, 44, 22, 6); oval(x, '#e6d3a8', 385, 1310, 60, 18, 6);
    person(x, 800, 1010, .98, { ...SON, look: .9, tilt: .1, arms: [[[-230, 420], [-60, 520], 0], null] }); box(x, '#5a5048', -20, 1500, W + 40, 460, 0, 10); computer(x, 960, 1350, .68, true);
    const k = back(ph(f, 22, 30), 1.6); if (k > .02) { x.save(); x.translate(740, 700); x.scale(k, k); shape(x, '#fffdf4', q => { q.roundRect(-280, -125, 560, 230, 60); }, 9); poly(x, '#fffdf4', [[20, 98], [96, 98], [70, 172]], 9); box(x, '#fffdf4', 18, 80, 84, 22, 0, 0); by(ls, 'c2').text.split('\n').forEach((t, i) => word(x, t, 0, -60 + i * 98, 92, 'notice')); x.restore(); }
    grey(x);
  },
  s4(x, f, ls) {                                      // one sunbeam, one coward
    x.fillStyle = '#4b4540'; x.fillRect(0, 0, W, H); dots(x, 700, 1800, true); note(x, 170, 400); box(x, '#6d6258', -20, 1560, W + 40, 400, 0, 10);
    box(x, '#fffdf0', 730, 500, 270, 330, 0, 14); line(x, q => { q.moveTo(865, 500); q.lineTo(865, 830); q.moveTo(730, 665); q.lineTo(1000, 665); }, 12); poly(x, 'rgba(255,253,235,.62)', [[730, 505], [1000, 825], [760, 1700], [90, 1700]].map(([a, b], i) => i > 1 ? [a + (1 - ph(f, 0, 12)) * 400, b] : [a, b]), 0);
    const u = back(ph(f, 8, 16), 1.5), sh = f > 12 ? Math.sin(f * 2.3) * 5 : 0; x.save(); x.translate(sh - 34 * u, 24 * u); shape(x, '#7d746a', q => { q.moveTo(40, 1600); q.bezierCurveTo(60, 1000, 170, 760, 400, 760); q.bezierCurveTo(640, 760, 740, 1010, 790, 1600); q.closePath(); }, 10);
    for (let i = 0; i < 5; i++) line(x, q => { q.moveTo(130 + i * 130, 1580); q.quadraticCurveTo(170 + i * 105, 1280, 210 + i * 90, 1000); }, 7, 'rgba(20,14,12,.35)'); oval(x, '#17110f', 420, 1040, 190, 200, 9); x.save(); x.beginPath(); x.rect(0, 0, W, 1500); x.clip(); person(x, 420, 1060, .95, { ...SON, kind: '', cloth: '#17110f', look: 1.1, eye: 'stare', mouth: 'frown', brow: [[6, 24], [6, 24]], tilt: -.08 }); x.restore();
    shape(x, '#7d746a', q => { q.moveTo(140, 1600); q.bezierCurveTo(170, 1330, 300, 1230, 420, 1225); q.bezierCurveTo(560, 1230, 660, 1330, 700, 1600); q.closePath(); }, 9); for (const a of [340, 500]) for (let i = 0; i < 4; i++) box(x, '#c08a60', a + i * 21 - 40, 1212, 24, 52, 11, 6); x.restore();
    title(x, by(ls, 'l4').text, f, 285, 0, 175, 'notice', 4, 820); grey(x);
  },
  s5(x, f, ls) {                                      // the cure is behind this door, and his foot already knows
    x.fillStyle = '#8b8378'; x.fillRect(0, 0, W, H); dots(x, 0, 900, true); note(x, 170, 540); box(x, '#6d6258', -20, 1640, W + 40, 320, 0, 10); title(x, by(ls, 'l5').text, f, 282, 158, 165, 'notice', 7, 820);
    const glow = ph(f, 14, 50); x.fillStyle = `rgba(255,253,235,${.75 * glow})`; poly(x, x.fillStyle, [[640, 1640], [1000, 1640], [1100, 1960], [420, 1960]], 0); box(x, '#fffdf0', 628, 668, 384, 984, 0, 14); box(x, '#5a4a3c', 650, 690, 340, 950, 0, 10); for (let i = 0; i < 2; i++) box(x, '#6b594a', 692, 740 + i * 450, 256, 380, 0, 8); oval(x, '#e9e0c8', 690, 1180, 20, 20, 7);
    const tap = f > 14 ? Math.max(0, Math.sin((f - 14) * .75)) : 0, bob = tap * 10; for (const [d, r] of [[-1, 0], [1, -.4 * tap]]) { x.save(); x.translate(290 + d * 62, 1700); box(x, '#26201d', -34, -190, 68, 190, 0, 9); x.rotate(r); shape(x, '#15100e', q => { q.moveTo(-40, -14); q.lineTo(34, -14); q.quadraticCurveTo(d * 60 + 60, 0, 86, 40); q.lineTo(-40, 40); q.closePath(); }, 8); x.restore(); }
    x.save(); x.beginPath(); x.rect(0, 0, W, 1590); x.clip(); person(x, 290, 850 - bob, 1.08, { ...GRAVE, look: .8, mouth: f > 26 ? 'smirk' : 'frown', brow: f > 26 ? [[4, -8], [26, 14]] : GRAVE.brow, arms: [[[-230, 420], [-120, 520], 0], [[240, 330], [300, 200], 1.35, 'point']] }); x.restore();
    if (tap > .6) for (let i = 0; i < 3; i++) line(x, q => { q.moveTo(450 + i * 24, 1668 - i * 26); q.lineTo(486 + i * 26, 1650 - i * 30); }, 8); grey(x);
  },
  s6(x, f, ls) {
    const r = 1700 * out3(ph(f, 2, 26)), hop = Math.abs(Math.sin(f * .2)), sw = Math.sin(f * .2) * .1;
    rays(x, 540, 900, '#59b6d8', '#8fd3e4', 18); oval(x, '#ffd04a', 540, 900, 330, 330, 0); oval(x, '#ffe68f', 540, 900, 290, 290, 0);
    shape(x, '#6fb84a', q => { q.moveTo(-20, 1330); q.quadraticCurveTo(300, 1220, 560, 1310); q.quadraticCurveTo(820, 1400, 1100, 1260); q.lineTo(1100, H + 20); q.lineTo(-20, H + 20); }, 8); for (let i = 0; i < 7; i++) grass(x, -20, W + 20, 1390 + i * 40, 60 + i * 9, 70, i * 600, f, 24);
    for (let i = 0; i < 46; i++) { const a = rnd(i * 4) * W + Math.sin(f * .07 + i) * 30, b = (rnd(i * 4 + 1) * 1900 + f * (4 + rnd(i * 4 + 2) * 4)) % 1950; oval(x, ['#ff9d1c', '#ffd04a', '#e8386a'][i % 3], a, b, 13, 8, 0, f * .1 + i); }      // marigold petals
    const up = (a, b) => [[[-250, 130], [-225 + a, -90], -.15, 'point'], [[250, 130], [225 + b, -90], .15, 'point']];
    person(x, 205, 1030 - 30 * (1 - hop), .74, { ...MUM, cloth: '#1f6f6b', cloth2: '#d8386a', eye: 'closed', mouth: 'open', blush: .5, lean: -sw, arms: up(0, 20) });
    person(x, 875, 1030 - 30 * (1 - hop), .74, { ...SON, cloth: '#f0802a', skin: '#c98552', bags: false, eye: 'closed', mouth: 'open', blush: .6, lean: -sw, arms: up(-20, 0) });
    person(x, 540, 1040 - 60 * hop, 1.0, { ...GRAVE, kind: 'kurta', cloth: '#ffcf3f', mouth: 'open', eye: 'open', brow: [[20, 20], [20, 20]], blush: .5, lean: sw, arms: up(0, 0) });
    for (let i = 0; i < 8; i++) grass(x, -20, W + 20, 1500 + i * 72, 215, 110, 4500 + i * 900, f, 30);   // rows overlap, so no blade end or body edge shows
    title(x, by(ls, 'l6').text.replace(', ', ',\n').replace('ज़रा ', 'ज़रा\n'), f, 200, 162, 136, 'song', [6, 30, 57, 90, 120, 150, 165, 189, 210]);
    const c = by(ls, 'c3'), t = f + K.T0 - c.start; if (t >= 0) { const k = back(ph(t, 0, 8), 1.4); x.save(); x.translate(540, 1420); x.scale(k, k); box(x, '#efe8d8', -400, -58, 800, 112, 0, 9); word(x, c.text, 0, 0, 88, 'notice'); x.restore(); }
    if (r < 1690) { x.save(); x.beginPath(); x.rect(0, 0, W, H); x.arc(540, 1000, Math.max(1, r), 0, TAU, true); x.clip(); grey(x); x.restore(); }
  },
};
return { SHOTS, DRAW };
};
