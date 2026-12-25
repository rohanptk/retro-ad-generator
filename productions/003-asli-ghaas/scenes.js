// Ad 003 "Asli Ghaas": grass sold like a miracle household product. Words come from lines.json.
window.SCENES = (K, V) => {
const { W, H, PI, TAU, ph, back, out3, lerp, rnd, sparkle } = K, { shape, oval, box, poly, line, grad, word, title, person, grass } = V, { ACC, PAPER, MAIN, INK, TEAL } = V.c;
const SHOTS = Object.fromEntries(['s1', 's2', 's3', 's4', 's5', 's6', 's7', 's8'].map(s => [s, { pal: 'none' }]));
const by = (ls, id) => ls.find(l => l.id === id);
const HOST = { skin: '#c98552', hair: 'bun', kind: 'sari', cloth: '#1f6f6b', cloth2: MAIN, sleeve: '#1f6f6b', bindi: true, lips: '#9c2024', blush: .35 };
const MAN = { skin: '#c08050', hair: 'messy', kind: 'tee', cloth: '#6f86a8' };

// ---------- the product, front on, about 460 x 600 at s = 1, centre at cx, cy ----------
function pack(x, cx, cy, s, f, name, extra) {
  x.save(); x.translate(cx, cy); x.scale(s, s);
  oval(x, 'rgba(42,20,16,.35)', 24, 306, 290, 36, 0);
  grass(x, -205, 230, -262, 190, 90, 5, f, 20);                                     // the goods burst out of the open top
  poly(x, '#1d5a2c', [[230, -270], [282, -300], [282, 262], [230, 300]]); poly(x, PAPER, [[-230, -270], [230, -270], [230, 300], [-230, 300]]);
  x.save(); x.beginPath(); x.rect(-226, -266, 452, 562); x.clip();
  x.fillStyle = '#2f8a3c'; x.fillRect(-230, -270, 460, 570); x.fillStyle = '#ffd04a'; for (let i = 0; i < 18; i++) { const a = i * TAU / 18; x.beginPath(); x.moveTo(0, 60); x.lineTo(Math.cos(a) * 700, 60 + Math.sin(a) * 700); x.lineTo(Math.cos(a + .17) * 700, 60 + Math.sin(a + .17) * 700); x.fill(); }
  oval(x, PAPER, 0, 110, 176, 150, 8); x.beginPath(); x.ellipse(0, 110, 170, 144, 0, 0, TAU); x.clip(); x.fillStyle = '#9fd4e6'; x.fillRect(-200, -60, 400, 400); oval(x, '#ffe07a', 78, 28, 38, 38, 0); grass(x, -190, 190, 280, 190, 70, 31, f, 20); x.restore();
  poly(x, MAIN, [[-262, -212], [262, -212], [246, -124], [262, -36], [-262, -36], [-246, -124]], 8); word(x, name, 0, -124, 124, 'shout');
  if (extra) { x.save(); x.translate(0, 268); x.rotate(-.03); box(x, '#ffd04a', -262, -62, 524, 116, 12); word(x, extra, 0, -6, 88, 'plain'); x.restore(); }
  x.restore();
}
V.STY.plain = { font: 'title-hi', fill: '#7c1a1b', line: null, shade: null };
function sticker(x, cx, cy, r, t, f, text) {
  const k = back(ph(t, 0, 8), 2.4); if (k < .02) return; x.save(); x.translate(cx, cy); x.scale(k, k); x.rotate(.14 + Math.sin(f * .25) * .04);
  shape(x, MAIN, q => { for (let i = 0; i < 36; i++) { const a = i * TAU / 36, d = i % 2 ? r * .84 : r; q.lineTo(Math.cos(a) * d, Math.sin(a) * d); } q.closePath(); }, 8); line(x, q => q.arc(0, 0, r * .72, 0, TAU), 5, '#ffd04a'); word(x, text, 0, 0, r * .8, 'sunny'); x.restore();
}
// painted studio: scalloped arch, curtains, round stage
function studio(x, f) {
  x.fillStyle = grad(x, 0, 1500, '#e58a17', '#f3b436', '#f7cf6b'); x.fillRect(0, 0, W, H);
  x.fillStyle = 'rgba(184,49,47,.16)'; for (let r = 0; r < 11; r++) for (let c = 0; c < 8; c++) { const a = c * 150 + (r % 2) * 75, b = r * 150 + 50; for (let k = 0; k < 4; k++) { x.beginPath(); x.ellipse(a + Math.cos(k * PI / 2) * 17, b + Math.sin(k * PI / 2) * 17, 15, 9, k * PI / 2, 0, TAU); x.fill(); } }
  const arch = (d, col, lw) => shape(x, col, q => { q.moveTo(150 - d, 1500); q.lineTo(150 - d, 960); q.quadraticCurveTo(130 - d, 850, 230 - d * .7, 820 - d * .5); q.quadraticCurveTo(230 - d * .5, 715 - d * .6, 350 - d * .4, 700 - d * .8); q.quadraticCurveTo(400 - d * .2, 610 - d, 540, 580 - d * 1.2); q.quadraticCurveTo(680 + d * .2, 610 - d, 730 + d * .4, 700 - d * .8); q.quadraticCurveTo(850 + d * .5, 715 - d * .6, 850 + d * .7, 820 - d * .5); q.quadraticCurveTo(950 + d, 850, 930 + d, 960); q.lineTo(930 + d, 1500); q.closePath(); }, lw);
  arch(58, PAPER, 8); arch(30, MAIN, 6); arch(0, grad(x, 600, 1500, '#1c5f5e', '#3f9a93'), 8);
}
function counter(x) {                                 // cloth-covered counter in front of the host
  x.fillStyle = grad(x, 1430, H, '#a63a2c', '#6d1c1b'); x.fillRect(0, 1440, W, H - 1440); line(x, q => { q.moveTo(0, 1440); q.lineTo(W, 1440); }, 8); line(x, q => { q.moveTo(0, 1486); q.lineTo(W, 1486); }, 14, '#f2bd3a');
  for (let i = 0; i < 12; i++) line(x, q => { q.moveTo(50 + i * 92, 1500); q.quadraticCurveTo(38 + i * 92, 1720, 50 + i * 92, H); }, 5, 'rgba(42,10,10,.3)');
}
function lawn(x, f, y) {                              // painted sky and a very inviting field
  x.fillStyle = grad(x, 0, y, '#4aa3d4', '#a9dcea', '#fbeec2'); x.fillRect(0, 0, W, y + 60);
  for (const [a, b, s] of [[250, y - 420, 1], [800, y - 520, .8]]) for (let i = 0; i < 5; i++) oval(x, '#fffaf0', a + f * .4 + (i - 2) * 56 * s, b + Math.sin(i * 2) * 12, 58 * s, (28 + 20 * Math.sin(i * .8)) * s, 0);
  for (const [a, r] of [[60, 120], [220, 90], [890, 100], [1040, 130]]) { box(x, '#7a4a22', a - 14, y - 90, 28, 130, 6, 5); oval(x, '#2f7d3a', a, y - 130, r, r * .8, 6); oval(x, 'rgba(255,240,140,.25)', a - r * .3, y - 160, r * .4, r * .3, 0); }
  x.fillStyle = grad(x, y, H, '#8ccb4e', '#3f9a3c'); x.fillRect(0, y, W, H - y); for (let i = 0; i < 9; i++) grass(x, -20, W + 20, y + 30 + i * i * 9 + i * 14, 34 + i * 13, 90, i * 700, f, 20);
}
const cross = (x, cx, cy, r, t) => { for (const [d, a] of [[1, 0], [-1, 3]]) { const u = out3(ph(t, a, a + 5)); if (u) for (const [w, c] of [[66, INK], [46, '#d8231f']]) line(x, q => { q.moveTo(cx - d * r, cy - r); q.lineTo(cx - d * r + d * 2 * r * u, cy - r + 2 * r * u); }, w, c); } };
const wall = (x, a, b, col) => { x.fillStyle = grad(x, 0, H, a, b); x.fillRect(0, 0, W, H); x.fillStyle = col; for (let i = 0; i < 9; i++) x.fillRect(i * 130 - 20, 0, 60, H); };
const DRAW = {
  s1(x, f, ls) {                                      // late at night, lit only by the screen
    x.fillStyle = grad(x, 0, 1500, '#1b2145', '#33315f', '#4a3a63'); x.fillRect(0, 0, W, H);
    box(x, '#0e1430', 110, 640, 300, 380, 0, 14); line(x, q => { q.moveTo(260, 640); q.lineTo(260, 1020); q.moveTo(110, 830); q.lineTo(410, 830); }, 10); oval(x, '#ffe9a8', 330, 720, 40, 40, 0); oval(x, '#0e1430', 312, 708, 36, 36, 0);
    oval(x, '#e9e0c8', 880, 760, 92, 92, 9); const m = f * .5; line(x, q => { q.moveTo(880, 760); q.lineTo(880 + Math.sin(m) * 62, 760 - Math.cos(m) * 62); q.moveTo(880, 760); q.lineTo(906, 796); }, 9);
    person(x, 540, 960 + Math.sin(f * .15) * 5, 1.2, { ...MAN, skin: '#a3a08c', cloth: '#5d6a8c', eye: 'stare', red: true, bags: true, mouth: 'flat', brow: [[-4, 8], [-4, 8]], tilt: .05, arms: [[[-230, 430], [-120, 520], 0], [[230, 430], [120, 520], 0]] });
    const g = x.createRadialGradient(540, 1420, 40, 540, 1300, 640); g.addColorStop(0, 'rgba(170,255,190,.6)'); g.addColorStop(1, 'rgba(120,230,170,0)'); x.fillStyle = g; x.fillRect(0, 600, W, 1000);
    box(x, '#6b3f22', -20, 1690, W + 40, 260, 0, 9); box(x, '#d9cfb6', 250, 1290, 580, 400, 34, 10); for (let i = 0; i < 7; i++) box(x, '#8f866f', 330 + i * 62, 1330, 30, 90, 8, 0); box(x, '#c4b99c', 400, 1660, 280, 50, 0, 8);
    for (const [a, b] of [[150, 1690], [218, 1690], [912, 1690]]) { poly(x, '#e6ddc6', [[a - 40, b - 90], [a + 40, b - 90], [a + 28, b], [a - 28, b]], 7); oval(x, '#7a4a22', a, b - 90, 40, 11, 6); }
    title(x, by(ls, 'l1').text, f, 290, 245, 240, 'sunny', 5);
  },
  s2(x, f, ls) {                                      // enough: her hand comes down over the screen
    wall(x, '#1f2850', '#4a3a63', 'rgba(255,255,255,.035)'); box(x, '#d9cfb6', 90, 700, 900, 760, 60, 11); box(x, '#0d2417', 160, 770, 760, 560, 50, 10); box(x, '#c4b99c', 330, 1460, 420, 70, 0, 9); box(x, '#6b3f22', -20, 1530, W + 40, 420, 0, 9);
    x.save(); x.beginPath(); x.roundRect(166, 776, 748, 548, 46); x.clip(); const g = x.createRadialGradient(540, 1050, 40, 540, 1050, 520); g.addColorStop(0, 'rgba(110,240,150,.35)'); g.addColorStop(1, 'rgba(110,240,150,0)'); x.fillStyle = g; x.fillRect(160, 770, 760, 560);
    for (let i = 0; i < 7; i++) box(x, '#7df0a0', 210, 830 + i * 66, 180 + rnd(i + 3) * 420, 24, 4, 0); if (f % 16 < 8) box(x, '#d6ffe0', 210, 1276, 26, 34, 0, 0); x.restore();
    const u = back(ph(f, 8, 17), 1.3), px = lerp(1500, 560, u), py = lerp(1500, 1060, u), k = 1.75;
    for (const [w, c] of [[196, INK], [178, HOST.sleeve]]) line(x, q => { q.moveTo(px + 260, py + 230); q.lineTo(px + 900, py + 760); }, w, c); line(x, q => { q.moveTo(px + 205, py + 300); q.lineTo(px + 320, py + 165); }, 34, '#f2bd3a');
    for (const [w, c] of [[132, INK], [114, HOST.skin]]) line(x, q => { q.moveTo(px + 60, py + 60); q.lineTo(px + 225, py + 200); }, w, c); for (let i = 0; i < 3; i++) line(x, q => { q.moveTo(px + 130 + i * 34, py + 205 + i * 28); q.lineTo(px + 235 + i * 34, py + 85 + i * 28); }, 13, ['#d8231f', '#2e8c4a', '#f2bd3a'][i]);
    x.save(); x.translate(px, py); x.rotate(-.55); x.scale(k, k); for (let i = 0; i < 4; i++) { x.save(); x.rotate((i - 1.5) * .17); box(x, HOST.skin, -21 + (i - 1.5) * 30, -196 + Math.abs(i - 1.4) * 16, 42, 170, 21, 6); oval(x, '#b52a34', (i - 1.5) * 30, -178 + Math.abs(i - 1.4) * 16, 13, 17, 3); x.restore(); } x.save(); x.rotate(-1.05); box(x, HOST.skin, -22, -150, 44, 120, 22, 6); x.restore(); oval(x, HOST.skin, 0, 0, 88, 84, 6); box(x, HOST.skin, -62, -66, 124, 60, 20, 0); line(x, q => { q.moveTo(-46, 22); q.quadraticCurveTo(0, -12, 50, 14); }, 5, 'rgba(42,20,16,.45)'); x.restore();
    title(x, by(ls, 'l2').text, f, 290, 245, 235, 'shout', 5);
  },
  s3(x, f, ls) {
    studio(x, f); const u = back(ph(f, 24, 34), 1.4), wink = ph(f, 6, 14);
    person(x, 285, 960, 1.02, { ...HOST, look: .7, tilt: .05, eye: 'open', brow: [[2, 0], [2 + 26 * wink, 12 * wink]], mouth: 'smirk', arms: [[[-255, 380], [-150, 500], 0], [[250, 400], [330, 270], .5, 'palm']] });
    counter(x); shape(x, '#8f2a22', q => { q.ellipse(690, 1478, 320, 66, 0, 0, PI); q.lineTo(370, 1440); q.lineTo(1010, 1440); }, 8); oval(x, '#ffd58a', 690, 1440, 320, 58, 8);
    if (f >= 24) pack(x, 690, lerp(-500, 1150, u), .92, f, 'असली घास');
    sticker(x, 905, 860, 118, f - 40, f, by(ls, 'c1').text); title(x, by(ls, 'l3').text, f, 310, 230, 225, 'shout', 9); if (f > 40) for (const [a, b, r, p] of [[470, 830, 70, 0], [950, 1240, 60, 9]]) sparkle(x, a, b, r, f, p);
  },
  s4(x, f, ls) {                                      // two appliances you will never need again
    wall(x, '#2c7f7b', '#1a5554', 'rgba(255,255,255,.05)'); x.fillStyle = grad(x, 700, H, '#f3b436', '#dd7d14'); x.beginPath(); x.moveTo(0, 1500); x.lineTo(W, 760); x.lineTo(W, H); x.lineTo(0, H); x.fill(); line(x, q => { q.moveTo(-20, 1512); q.lineTo(W + 20, 748); }, 16, PAPER);
    const a = back(ph(f, 0, 8), 1.5), b = back(ph(f, 14, 22), 1.5), wob = f < 14 ? Math.sin(f) * 3 : 0;
    x.save(); x.translate(320, 960 + wob); x.scale(a, a); for (const d of [-1, 1]) { line(x, q => { q.moveTo(d * 130, -40); q.lineTo(d * 170, -230); }, 26); oval(x, '#d8231f', d * 170, -236, 20, 20, 6); } box(x, '#e9e0c8', -220, -60, 440, 140, 24, 10); for (let i = 0; i < 4; i++) oval(x, f % 12 < 6 === i % 2 < 1 ? '#6fe08a' : '#2c6b3c', -140 + i * 62, 12, 15, 15, 5); for (let i = 1; i < 4; i++) line(x, q => q.arc(0, -90, i * 46, -PI * .8, -PI * .2), 14, PAPER); x.restore();
    if (b > .02) { x.save(); x.translate(765, 1300); x.scale(b, b); x.rotate(.12); box(x, '#c9a23a', -42, -238, 84, 40, 8, 9); box(x, '#26303c', -120, -204, 240, 400, 26, 10); box(x, '#d8892a', -120, -204, 240, 120, 26, 10); box(x, PAPER, -16, -20, 32, 110, 4, 0); box(x, PAPER, -55, 19, 110, 32, 4, 0); x.restore(); }
    cross(x, 320, 930, 190, f - 9); cross(x, 765, 1290, 190, f - 26); title(x, by(ls, 'l4').text, f, 280, 215, 205, 'shout', 7);
  },
  s5(x, f, ls) {                                      // the prompt box deflates, the limit meter blows its spring
    wall(x, '#b8312f', '#7a1c1f', 'rgba(255,220,120,.06)'); const d = ph(f, 9, 20);
    x.save(); x.translate(540, 830); x.rotate(-.05 * d); x.scale(1, 1 - .3 * d); box(x, PAPER, -400, -90, 800, 180, 40, 10); line(x, q => { q.moveTo(-330, 0); for (let i = 0; i < 9; i++) q.lineTo(-330 + i * 52 * (1 - .2 * d), Math.sin(i * 1.7) * 16); }, 10, '#a79c86'); if (f % 14 < 7) box(x, INK, 150, -42, 12, 84, 0, 0); oval(x, '#2e7d7a', 310, 0, 58, 58, 9); poly(x, PAPER, [[290, -26], [290, 26], [338, 0]], 0); x.restore(); cross(x, 540, 830, 130, f - 8);
    const t = f - 24, sh = t > 0 ? Math.sin(t * 2.4) * 14 * Math.exp(-t / 7) : 0; x.save(); x.translate(540 + sh, 1370); oval(x, PAPER, 0, 0, 300, 300, 12); x.save(); x.beginPath(); x.rect(-300, -300, 600, 340); x.clip();
    [['#4ba53f', PI, 1.4], ['#eda31c', PI * 1.4, 1.7], ['#d8231f', PI * 1.7, 2]].forEach(([c, a, b]) => line(x, q => q.arc(0, 30, 215, a, b * PI), 58, c)); x.restore(); const n = t > 0 ? .5 + t * .09 : lerp(-1.35, 1.25, out3(ph(f, 12, 24))); x.save(); x.rotate(n); if (t < 10) poly(x, INK, [[-15, 30], [15, 30], [0, -225]], 0); x.restore(); oval(x, '#c9a23a', 0, 30, 34, 34, 8);
    if (t > 0) { const r = out3(ph(t, 0, 9)); for (const [w, c] of [[26, INK], [13, '#ffd04a']]) line(x, q => { q.moveTo(0, 30); for (let i = 0; i <= 90; i++) q.lineTo(i * 2.6 * r + Math.cos(i * .55) * 38, 30 - i * 4.6 * r + Math.sin(i * .55) * 30); }, w, c); } x.restore(); K.burst(x, t, 540, 1360, 41, 2);
    title(x, by(ls, 'l5').text, f, 280, 215, 205, 'sunny', 7);
  },
  s6(x, f, ls) {
    const u = ph(f, 18, 32), mix = (a, b) => { const h = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16)); return '#' + h(a).map((v, i) => Math.round(lerp(v, h(b)[i], u)).toString(16).padStart(2, '0')).join(''); };
    lawn(x, f, 1130); x.fillStyle = `rgba(70,78,96,${.72 * (1 - u)})`; x.fillRect(0, 0, W, H);
    const sway = Math.sin(f * .12) * .06 * u; if (u > 0) { x.save(); x.globalAlpha = u * .9; x.fillStyle = 'rgba(255,240,170,.55)'; for (let i = 0; i < 14; i++) { const a = i * TAU / 14 + f * .01; x.beginPath(); x.moveTo(600, 880); x.lineTo(600 + Math.cos(a) * 2200, 880 + Math.sin(a) * 2200); x.lineTo(600 + Math.cos(a + .2) * 2200, 880 + Math.sin(a + .2) * 2200); x.fill(); } x.restore(); }
    person(x, 600, 870, 1.45, { ...MAN, skin: mix('#9a948f', '#c98552'), cloth: mix('#6f7480', '#d9682c'), tilt: sway, blush: u * .75, eye: u > .5 ? 'half' : 'stare', red: true, bags: u < .5, brow: u > .5 ? [[14, 14], [14, 14]] : [[-4, 8], [-4, 8]], mouth: u > .5 ? 'dreamy' : 'flat', arms: [[[-350, 300], [-262, 395], PI - .15, 'point'], null] });
    for (const [y, h, s] of [[1760, 260, 77], [1860, 280, 1077], [1970, 300, 2077]]) grass(x, -20, W + 20, y, h, 130, s, f, 40);
    if (u > 0) for (const [a, b, r, p] of [[232, 1590, 110, 0], [330, 1500, 60, 7], [890, 640, 70, 12]]) sparkle(x, a, b, r, f, p);
    title(x, by(ls, 'l6').text, f, 290, 235, 230, 'leaf', 5);
  },
  s7(x, f, ls) {                                      // all adults, all suspiciously content
    wall(x, '#f1d08a', '#e0a94a', 'rgba(184,49,47,.10)'); box(x, '#7a4a22', 330, 600, 420, 250, 6, 10); box(x, '#9fd4e6', 356, 626, 368, 198, 0, 6); grass(x, 356, 724, 822, 110, 60, 9, f, 0); x.fillStyle = grad(x, 1500, H, '#2e7d7a', '#164746'); x.fillRect(0, 1500, W, 420);
    const calm = { eye: 'half', red: true, blush: .55, mouth: 'dreamy', brow: [[14, 14], [14, 14]] }, sway = Math.sin(f * .16) * .05;
    const tuft = (cx, cy, s, seed) => { x.save(); x.translate(cx, cy); x.scale(s, s); grass(x, -52, 52, 20, 190, 34, seed, f, 0); box(x, MAIN, -40, 4, 80, 34, 10, 6); x.restore(); };
    const P = [[165, 1010, .8, { skin: '#b97c4e', hair: 'grey', tache: true, specs: true, kind: 'kurta', cloth: '#f3ecdc' }, 1], [915, 1020, .8, { skin: '#c98552', hair: 'bun', kind: 'sari', cloth: '#7a2f5c', cloth2: '#e7c24a', bindi: true, specs: true }, 2], [395, 1060, .92, { ...MAN, skin: '#c98552', cloth: '#d9682c' }, 3], [690, 1060, .92, { ...HOST, mouth: 'smirk' }, 4]];
    for (const [cx, cy, s, o, i] of P) { const k = back(ph(f, i * 2, i * 2 + 9), 1.2), y = lerp(cy + 900, cy, k); person(x, cx, y, s, { ...calm, ...o, ...(i === 4 ? { eye: 'half', red: false } : {}), tilt: sway * (i % 2 ? 1 : -1), arms: [[[-200, 420], [-44, 440], 0], [[200, 420], [44, 440], 0]] }); tuft(cx, y + 425 * s, s * 1.15, i * 300); }
    box(x, '#5b2a1a', -20, 1540, W + 40, 420, 0, 10); title(x, by(ls, 'l7').text, f, 265, 215, 205, 'name', 5);
  },
  s8(x, f, ls) {
    lawn(x, f, 1120); const o = out3(ph(f, 0, 14));     // the front door swings open on it
    x.fillStyle = grad(x, 0, H, '#e58a17', '#f3b436'); x.fillRect(0, 0, 96, H); x.fillRect(W - 96, 0, 96, H); for (const d of [0, 1]) { const w = lerp(444, 34, o), a = d ? W - 96 - w : 96; box(x, '#1f6f6b', a, -20, w, H + 40, 0, 8); if (w > 50) for (let i = 0; i < 5; i++) box(x, '#2e8c86', a + w * .18, 60 + i * 380, w * .64, 310, 4, 5); }
    const k = back(ph(f, 6, 16), 1.3); if (k > .02) pack(x, 540, 1240, .8 * k, f, by(ls, 'p1').text, f > 40 ? by(ls, 'c2').text : null);
    const l = by(ls, 'l8'); title(x, l.text, f, 215, 172, 130, 'shout', 7, 800); if (f > 60) for (const [a, b, r, p] of [[270, 1060, 90, 0], [840, 1110, 80, 8], [800, 1420, 60, 15]]) sparkle(x, a, b, r, f, p);
  },
};
return { SHOTS, DRAW };
};
