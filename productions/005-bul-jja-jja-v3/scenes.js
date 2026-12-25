// Ad 005 v3, the fake K-drama. 3D toys (blender/shots.py) in a drawn world; every line is lettering that behaves like an object in the scene.
window.SCENES = (K, V) => {
const { W, H, PI, TAU, clamp, ph, back, lerp, rnd } = K, { C, shape, oval, box, poly, line, at, lay, type, slam, puff } = V;
const SHOTS = Object.fromEntries([...Array(10)].map((_, i) => ['s' + (i + 1), { pal: 'none', hero: [1, 0, 0], line: 8 }]));
const by = (ls, id) => ls.find(l => l.id === id), sm = t => t * t * (3 - 2 * t);
const HIT = { l1: [8, 18, 24], l3: [5, 12, 19, 25, 28, 30], l4: [2, 9, 15, 22], l6: [11, 17, 22], l7: [2, 13, 19, 27, 33, 38] };   // syllable frames, matched to the chosen takes
const grad = (x, a, b, c) => { const g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, a); if (c) { g.addColorStop(.6, b); g.addColorStop(1, c); } else g.addColorStop(1, b); x.fillStyle = g; x.fillRect(-90, -90, W + 180, H + 180); };
const shake = (f, t, a = 16) => { const k = f < t ? 0 : a * Math.max(0, 1 - (f - t) / 8); return [Math.sin(f * 2.9) * k, Math.cos(f * 3.7) * k]; };
const glow = (x, cx, cy, r, col) => { const g = x.createRadialGradient(cx, cy, 0, cx, cy, r); g.addColorStop(0, `rgba(${col})`); g.addColorStop(1, `rgba(${col.replace(/[^,]*$/, '0')})`); x.fillStyle = g; x.fillRect(cx - r, cy - r, 2 * r, 2 * r); };
const COOL = { fill: '#f2f8ff', line: '#2d63b8', shade: '#0e1b3d' }, RED = { fill: C.PAPER, line: '#e0253c', shade: '#2a0712' };
const RAIN = ['#ffd93d', '#ff9a3d', '#f26a5a', '#c98bb0', '#8fb3c9', '#7cc4a0', '#c9d36a'];

// ---------- sets ----------
function night(x, f, ground = 1330, lamp = true) {     // a wet street that is always the saddest street in Seoul
  grad(x, '#141b46', '#33407f', '#4d5a9c');
  for (let i = 0; i < 9; i++) { const X = i * 135 - 40, h = 260 + rnd(i) * 420; box(x, i % 2 ? '#1a2250' : '#202a5e', X, ground - h, 150, h + 10); for (let k = 0; k < 14; k++) if (rnd(i * 20 + k) > .55) box(x, '#e9c46a', X + 22 + k % 3 * 40, ground - h + 34 + Math.floor(k / 3) * 64, 20, 28); }
  shape(x, '#1b2350', q => q.rect(-90, ground, W + 180, H)); for (let i = 0; i < 7; i++) oval(x, 'rgba(233,196,106,.16)', 90 + i * 160, ground + 60 + rnd(i) * 330, 90, 10);
  if (lamp) { glow(x, 120, 420, 520, '255,214,120,.5'); line(x, '#0f1534', 22, q => { q.moveTo(20, ground + 60); q.lineTo(20, 380); q.quadraticCurveTo(24, 330, 110, 340); }); oval(x, '#ffe9a8', 122, 356, 46, 20); }
}
function rain(x, f, n = 70, a = .5, ground = 1330) {
  x.save(); x.strokeStyle = `rgba(190,215,255,${a})`; x.lineWidth = 4; x.lineCap = 'round'; x.beginPath();
  for (let i = 0; i < n; i++) { const v = 58 + rnd(i) * 34, y = (rnd(i + 200) * 2300 + f * v) % 2300 - 200, X = (rnd(i + 90) * 1400 - f * v * .16 % 1400 + 1400) % 1400 - 160; x.moveTo(X, y); x.lineTo(X - 13, y + 78); } x.stroke(); x.restore();
  for (let i = 0; i < 12; i++) { const u = (f * .09 + rnd(i)) % 1, s = i + Math.floor(f * .09 + rnd(i)) * 13; line(x, `rgba(200,222,255,${.55 * (1 - u)})`, 4, q => q.ellipse(rnd(s) * W, ground + 70 + rnd(s + 5) * 440, 10 + 50 * u, 3 + 11 * u, 0, 0, TAU)); }
}
const rays = (x, f, cy, a, b, sp = .006) => { x.fillStyle = a; x.fillRect(-90, -90, W + 180, H + 180); for (let i = 0; i < 14; i++) { const q = i * TAU / 14 + f * sp; poly(x, b, [[540, cy], [540 + Math.cos(q) * 2300, cy + Math.sin(q) * 2300], [540 + Math.cos(q + .22) * 2300, cy + Math.sin(q + .22) * 2300]]); } };
const day = (x, f, a = '#ffd93d', b = '#ffc21f') => { rays(x, f, 1100, a, b, .004); };
const fall = (x, f, n, fn) => { for (let i = 0; i < n; i++) { const u = (f * (.006 + rnd(i) * .006) + rnd(i + 30)) % 1; fn(rnd(i + 60) * 1200 - 60 + Math.sin(u * 8 + i) * 70, u * 2100 - 90, u * 9 + i, i); } };

// ---------- lettering ----------
const buf = Object.assign(document.createElement('canvas'), { width: W, height: H });
function noodleType(x, as, f) {                        // letters made of glossy black noodles
  as = as.filter(Boolean); if (!as.length) return; type(x, as, { fill: '#000', line: C.PAPER, shade: '#6d1a10' }); const b = buf.getContext('2d'); b.setTransform(1, 0, 0, 1, 0, 0); b.globalCompositeOperation = 'source-over'; b.clearRect(0, 0, W, H); type(b, as, { fill: '#1c0a06', line: null });
  b.globalCompositeOperation = 'source-atop'; const y = Math.min(...as.map(a => a.y - a.z * .7)), z = Math.max(...as.map(a => a.y + a.z * .7)); V.noodles(b, 0, W, y, z, 3, f * 3, 30); x.drawImage(buf, 0, 0);
}
function tunnel(x, a, f, n = 10) {                     // echo 2, crash tunnel: outlines of the syllable rush at the viewer
  const p = f * .25 % 1; x.save(); x.font = `900 ${a.z}px title-ko`; x.textAlign = 'center'; x.textBaseline = 'alphabetic'; x.lineJoin = 'round';
  for (let e = n; e >= 0; e--) { const s = a.sx * (1 + (e + p) * .24); x.save(); x.globalAlpha = .85 * (1 - (e + p) / (n + 1)); x.strokeStyle = (e - Math.floor(f * .25)) & 1 ? '#ff3d5a' : '#6f8dff'; x.lineWidth = 9 / s + 3; x.translate(a.x, a.y); x.rotate(a.r + (e + p) * .03); x.scale(s, s); x.strokeText(a.c, 0, a.z * .36); x.restore(); } x.restore();
}
const pop = (q, f, t, tilt = -.2) => slam(q, f, t, tilt);

const DRAW = {
  s1(x, f, ls) {                                       // syllables fall like rain and splash on a line
    night(x, f); K.hero(x, 's1', f); rain(x, f); const h = HIT.l1, [a, b] = by(ls, 'l1').text.split(' '), z = 250;
    const A = [...lay(x, a, 330, 420, z, 420).map((q, i) => [q, h[0] + i * 3]), ...lay(x, b, 520, 700, z + 40, 760).map((q, i) => [q, h[Math.min(i + 1, 2)]])];
    type(x, A.map(([q, t]) => { const u = ph(f, t - 6, t); if (f < t - 6) return; const k = f - t; return { ...q, y: lerp(-200, q.y, u * u) + (k > 14 ? 5 * Math.sin(k * .16 + q.x) : 0), sx: k < 0 ? .82 : 1 + .3 * Math.exp(-k / 3) * Math.cos(k * 1.1), sy: k < 0 ? 1.45 : 1 - .32 * Math.exp(-k / 3) * Math.cos(k * 1.1) }; }), COOL);
    for (const [q, t] of A) for (let i = 0; i < 7; i++) { const v = f - t; if (v >= 0 && v < 14) V.drop(x, q.x + (i - 3) * (8 + v * 7), q.y + 95 - v * (9 + i % 3 * 4) + v * v * 1.15, 12 * (1 - v / 14), '#a9d4ff'); }
    for (const [q, t] of A) for (let i = 0; i < 2; i++) { const u = (f - t - 8 - i * 9) / 16; if (u > 0 && u < 1) V.drop(x, q.x + (i - .5) * 80, q.y + 100 + u * u * 200, 13 * (1 - u * .6), '#8fc3f5'); }
  },
  s2(x, f, ls) {                                       // dun, dun, DUN
    const Z = [0, 8, 16], i = Z.findLastIndex(z => f >= z), t = f - Z[i]; grad(x, '#1a1030', '#43123a'); x.translate(...shake(t, 0, 12 + i * 10)); const c = [...by(ls, 'l2').text][i], a = { c, x: 540, y: 470 - 15 * i, z: 460 + 45 * i, sx: [1.9, 1.35, 1.08, .96][t] ?? 1 + t * .006, r: [-.05, .05, -.04][i] }; a.sy = a.sx;
    tunnel(x, a, f); K.hero(x, 's2', f); type(x, [a], RED); if (i === 2) type(x, [{ ...a, c: '!', x: 910, z: 400, r: .12 }], RED);
  },
  s3(x, f, ls) {                                       // one lightning bolt; the word cracks the glass
    const h = HIT.l3, k = f < h[0] ? 0 : Math.exp(-(f - h[0]) / 7); night(x, f, 1330, false); x.fillStyle = `rgba(200,215,255,${.55 * k})`; x.fillRect(0, 0, W, H);
    if (f >= h[0] && f < h[0] + 12) for (const [w, c] of [[26, 'rgba(150,180,255,.6)'], [10, '#fff']]) line(x, c, w, q => { q.moveTo(170, -20); [[250, 220], [150, 380], [270, 620], [170, 800], [240, 1100]].forEach(p => q.lineTo(...p)); });
    x.translate(...shake(f, h[0], 26)); K.hero(x, 's3', f); rain(x, f, 90, .55); const [him, why] = by(ls, 'l3').text.split(' ');
    const g = lay(x, him, 540, 640, 470, 860).map((q, i) => { const s = pop(q, f, h[i], i ? .3 : -.3); return s && { ...s, sx: s.sx * (1 + .003 * f), sy: s.sy * (1 + .003 * f) }; });
    if (f >= h[1]) { const u = ph(f, h[1], h[1] + 5); x.save(); for (let i = 0; i < 13; i++) { const a = i * TAU / 13 + rnd(i) * .3, R = u * (520 + rnd(i + 4) * 700); const P = [...Array(7)].map((_, j) => { const r = 60 + R * j / 6, b = a + (rnd(i * 9 + j) - .5) * .22; return [540 + Math.cos(b) * r, 640 + Math.sin(b) * r]; }); line(x, 'rgba(10,14,40,.55)', 11, q => P.forEach(p => q.lineTo(p[0] + 4, p[1] + 5))); line(x, 'rgba(240,247,255,.95)', 5, q => P.forEach(p => q.lineTo(...p))); } x.restore(); }
    type(x, g, { fill: '#ffe23d', line: '#a80f22', shade: '#23040a' }); type(x, lay(x, why, 540, 965, 200, 800).map((q, i) => pop(q, f, h[Math.min(i + 2, 5)])), RED);
  },
  s4(x, f, ls) {                                       // the bad boy: blinds of red light, petals, a neon sign that takes a moment to wake up
    grad(x, '#1b0614', '#5b0c2c', '#a01c3a'); glow(x, 540, 1100, 900, '255,70,90,.35'); x.save(); x.rotate(-.18); for (let i = 0; i < 9; i++) box(x, 'rgba(255,120,110,.10)', -300, 380 + i * 190 + f * .8, 1800, 76); x.restore();
    for (let i = 0; i < 8; i++) { const u = (f * .012 + i / 8) % 1; puff(x, 540 + (rnd(i) - .5) * 1000 + Math.sin(u * 4 + i) * 60, 1650 - u * 900, 60 + u * 120, .16 * (1 - u), '255,200,210'); }
    const petal = (X, Y, r, i, s) => at(x, X, Y, s, () => { shape(x, i % 2 ? '#e0233f' : '#ff5a72', q => { q.moveTo(0, -26); q.bezierCurveTo(30, -20, 24, 24, 0, 28); q.bezierCurveTo(-24, 24, -30, -20, 0, -26); }); }, r); fall(x, f, 16, (X, Y, r, i) => petal(X, Y, r, i, .9)); K.hero(x, 's4', f); fall(x, f + 300, 7, (X, Y, r, i) => petal(X, Y, r, i, 2));
    const on = f >= 14 || (f >= 5 && f < 8) || f === 10, as = lay(x, by(ls, 'c1').text, 540, 440, 235, 900).map((q, i) => ({ ...q, y: q.y + (i % 2 ? 6 : -6), r: -.035 })); x.save(); if (on) { x.shadowColor = '#ff2a48'; x.shadowBlur = 70; } type(x, as, { fill: on ? '#fff1ee' : '#4a1522', line: on ? '#ff2a48' : '#2c0a14', shade: null }); x.restore();
    line(x, on ? '#ff8a9a' : '#4a1522', 9, q => { q.moveTo(130, 625); q.lineTo(130 + 820 * ph(f, 14, 26), 592); });
    const u = f - 41; if (u >= 0 && u < 16) at(x, 700 + u * 5, 1010 - u * 6, 1 - Math.abs(u - 7) / 14, () => { x.fillStyle = '#fff'; K.sparkle ? K.sparkle(x, 0, 0, 90, 5, 0) : 0; }, u * .1);
  },
  s5(x, f, ls) {                                       // words of noodle, sobbing along
    night(x, f, 1330, false); glow(x, 540, 900, 900, '120,150,255,.35'); K.hero(x, 's5', f); rain(x, f, 100, .6); const h = HIT.l4, [no, verb] = by(ls, 'l4').text.split(' '), s = Math.abs(Math.sin(f * .75));
    noodleType(x, [...lay(x, no, 540, 400, 300).map(q => pop(q, f, h[0])), ...lay(x, verb, 540, 700, 300, 900).map((q, i) => pop(q, f, h[Math.min(i + 1, 3)], .25))].map((q, i) => q && { ...q, y: q.y - 16 * s * (i % 2 ? 1 : .3), r: q.r + .05 * Math.sin(f * .75 + i) }), f);
  },
  s6(x, f, ls) {                                       // silence. The words were noodles, and lunch is lunch
    night(x, 0, 1330, false); K.hero(x, 's6', f); const [no, verb] = by(ls, 'w6').text.split(' '), k = sm(ph(f, 1, 17)), M = [370, 1195], as = [...lay(x, no, 540, 400, 300), ...lay(x, verb, 540, 700, 300, 900)];
    const n = as.length; noodleType(x, as.map((q, i) => { const t = 17 + (n - 1 - i) * 3, u = ph(f, t, t + 8), e = u * u; if (u >= 1) return; const X = lerp(q.x, M[0], e), Y = lerp(q.y, M[1], e), a = Math.atan2(M[1] - q.y, M[0] - q.x) - PI / 2; return { ...q, x: X, y: Y, sx: lerp(1, .10, sm(u)), sy: lerp(1, .55, e) * (1 + 1.1 * Math.sin(PI * u)), r: a * Math.min(1, u * 2.5) }; }), 0);
  },
  s7(x, f) {                                           // the night rips open, then the name with echo 1, the rising stack
    const H7 = [30, 42, 57], last = H7.findLast(t => f >= t) ?? 0; rays(x, f, 1050, '#a80f1e', '#d8261c'); x.save(); const o = back(ph(f, 0, 10), .5);
    if (f < 11) { const w = o * 760, edge = d => [...Array(15)].map((_, i) => [540 + d * (w * (1 + .1 * Math.sin(i * 1.7)) + (i % 2 ? 60 : -20) * ph(f, 0, 3)), i * 145 - 60]); for (const d of [-1, 1]) { x.save(); x.beginPath(); const E = edge(d); x.moveTo(540 + d * 1100, -60); E.forEach(p => x.lineTo(...p)); x.lineTo(540 + d * 1100, 2000); x.closePath(); x.clip(); night(x, 0, 1330, false); x.restore(); line(x, '#fff6e0', 16, q => E.forEach(p => q.lineTo(...p))); } } x.restore();
    x.translate(...shake(f, last, last ? 15 : 20)); const Y = 851, G = [...'불짜짜'];
    G.forEach((c, i) => { const t = f - H7[i]; if (t < 0) return; const gap = lerp(6, 74, back(ph(t, 1, 12), 1)) + 5 * Math.sin(f * .16 + i); for (let e = 9; e >= 1; e--) { x.save(); x.globalAlpha = .82 * (1 - (e - 1) / 9) ** 1.05; type(x, [{ c, x: 540 + (i - 1) * 321, y: Y - e * gap, z: 330, sx: 1, sy: 1, r: 0 }], { fill: RAIN[(e + Math.floor(f / 5)) % 7], line: 'rgba(190,35,20,.55)', shade: null }); x.restore(); } });
    K.hero(x, 's7', f); H7.forEach((t, i) => K.burst(x, f - t, 220 + i * 320, Y, i * 31, 1.4)); if (f > 57) { K.confetti(x, f, Math.round(30 * ph(f, 57, 70)), 5); K.sparkle(x, 250, 730, 90, f, 4); K.sparkle(x, 870, 720, 80, f, 13); }
  },
  s8(x, f, ls) {                                       // a whisper sneaks along behind him
    day(x, f); K.hero(x, 's8', f); const h = HIT.l6; type(x, lay(x, by(ls, 'l6').text, 540, 480, 210, 820).map((q, i) => { const t = h[Math.min(i, 2)] + Math.max(0, i - 2) * 2; if (f < t) return; const u = ph(f, t, t + 5); return { ...q, x: q.x - 60 * (1 - u), y: q.y - 26 * Math.abs(Math.sin((f - t) * .28)) * (1 - ph(f, t, t + 24)), sx: u, sy: u, r: .05 * Math.sin(f * .3 + i) }; }), { fill: C.PAPER, line: '#b23a10', shade: '#5a1405' });
  },
  s9(x, f, ls) {                                       // strawberry: the set blushes with him
    const p = sm(ph(f, 3, 15)), m = (a, b) => `rgb(${[1, 3, 5].map(i => Math.round(lerp(parseInt(a.slice(i, i + 2), 16), parseInt(b.slice(i, i + 2), 16), p)))})`; day(x, f + 45, m('#ffd93d', '#ff9fc0'), m('#ffc21f', '#ff86ae')); x.translate(...shake(f, 11, 14)); K.hero(x, 's9', f);
    const h = HIT.l7, [me, no, verb] = by(ls, 'l7').text.split(' '), s = Math.abs(Math.sin(f * .75)); noodleType(x, [...lay(x, me + ' ' + no, 540, 400, 270, 880).map((q, i) => pop(q, f, h[i])), ...lay(x, verb, 540, 690, 290, 900).map((q, i) => pop(q, f, h[Math.min(i + 3, 5)], .25))].map((q, i) => q && { ...q, y: q.y - 18 * s * (i % 2 ? 1 : .3), r: q.r + .06 * Math.sin(f * .75 + i) }), f);
  },
  s10(x, f) {                                          // it was watching the whole time
    grad(x, '#101742', '#2f3c86', '#6a5fae'); for (let i = 0; i < 46; i++) { const k = .4 + .6 * Math.abs(Math.sin(f * .07 + i)); oval(x, `rgba(255,246,214,${k})`, rnd(i) * W, rnd(i + 70) * 1500, 3 + rnd(i + 9) * 5); } glow(x, 540, 1330, 900, '255,214,60,.55');
    x.translate(...shake(f, f >= 23 ? 23 : f >= 11 ? 11 : 0, 16)); K.hero(x, 's10', f); K.burst(x, f - 11, 540, 500, 7, 1.3); K.burst(x, f - 24, 540, 890, 47, 1.3);
  },
};
return { SHOTS, DRAW };
};
