// Sunny 1980s Korean song commercial: cut-paper colour shapes without ink outlines, and fat Black Han Sans words that act. See guide.md.
window.VIBE = K => {
const { W, H, PI, TAU, clamp, ph, back, lerp, rnd } = K;
const C = { SKY: '#6eb5e8', LEMON: '#ffd93d', TOMATO: '#d93a2b', GREEN: '#3e9b5f', PAPER: '#fff6e0', INK: '#2b1512', DEEP: '#7d1712', NAVY: '#1d3f73', SOY: '#1c0f0c', GOLD: '#e2ab35' };
const STY = {                                       // fill, thick outline, hard shadow
  sun:   { fill: C.LEMON, line: C.TOMATO, shade: C.DEEP },
  paper: { fill: C.PAPER, line: C.TOMATO, shade: C.DEEP },
  hot:   { fill: C.TOMATO, line: C.PAPER, shade: C.DEEP },
  cool:  { fill: C.PAPER, line: C.NAVY, shade: '#0e2447' },
  water: { fill: '#3f9be0', line: C.PAPER, shade: C.NAVY },
  plain: { fill: C.INK, line: null, shade: null },
  ember: { fill: '#ffd9a0', line: null, shade: null },
};
// ---------- shapes ----------
const shape = (x, fill, fn) => { x.beginPath(); fn(x); x.fillStyle = fill; x.fill(); };
const oval = (x, fill, cx, cy, rx, ry = rx, r = 0) => shape(x, fill, q => q.ellipse(cx, cy, rx, ry, r, 0, TAU));
const box = (x, fill, a, b, w, h, r = 0) => shape(x, fill, q => q.roundRect(a, b, w, h, r));
const poly = (x, fill, pts) => shape(x, fill, q => { pts.forEach(p => q.lineTo(...p)); q.closePath(); });
const line = (x, col, lw, fn) => { x.beginPath(); fn(x); x.strokeStyle = col; x.lineWidth = lw; x.lineCap = x.lineJoin = 'round'; x.stroke(); };
const at = (x, cx, cy, s, fn, r = 0) => { x.save(); x.translate(cx, cy); x.rotate(r); Array.isArray(s) ? x.scale(...s) : x.scale(s, s); fn(x); x.restore(); };

// ---------- type: every syllable is its own actor. An actor is { c, x, y, z, sx, sy, r } ----------
const font = (x, z) => { x.lang = 'ko'; x.font = `900 ${z}px title-ko`; x.textAlign = 'center'; x.textBaseline = 'alphabetic'; x.lineJoin = 'round'; };
function lay(x, text, cx, cy, size, maxW = 900) {   // one row of actors at rest
  font(x, 100); const adv = [...text].map(c => c === ' ' ? 28 : x.measureText(c).width + 3), w = adv.reduce((a, b) => a + b, 0); size = Math.min(size, maxW / w * 100); let p = cx - w * size / 200;
  return [...text].map((c, i) => { const a = adv[i] * size / 100; p += a; return { c, x: p - a / 2, y: cy, z: size, sx: 1, sy: 1, r: 0 }; }).filter(a => a.c !== ' ');
}
function type(x, actors, sty, fill) {               // all shadows, then all outlines, then all fills, so no syllable cuts into its neighbour
  const s = STY[sty] || sty, run = fn => { for (const a of actors) { if (!a || a.sx <= .01) continue; x.save(); x.translate(a.x, a.y); x.rotate(a.r); x.scale(a.sx, a.sy); font(x, a.z); fn(a, a.z * .36); x.restore(); } };
  if (s.shade && !fill) run((a, b) => { x.fillStyle = x.strokeStyle = s.shade; x.lineWidth = a.z * .17; for (const d of [.03, .06, .085]) { x.strokeText(a.c, a.z * d * .7, b + a.z * d); } });
  if (s.line && !fill) run((a, b) => { x.strokeStyle = s.line; x.lineWidth = a.z * .17; x.strokeText(a.c, 0, b); });
  run((a, b) => { x.fillStyle = fill || s.fill; x.fillText(a.c, 0, b); });
}
const hit = (f, t) => f < t ? 0 : [1.75, 1.35, 1.1, .95, .98][Math.floor(f - t)] ?? 1;     // lands hard, sinks a little, settles
const slam = (a, f, t, tilt = 0) => { const k = hit(f, t); return k && { ...a, sx: a.sx * k, sy: a.sy * k, r: a.r + tilt * (k - 1) }; };

// ---------- props ----------
const puff = (x, cx, cy, r, a = 1, col = '255,255,255') => { x.fillStyle = `rgba(${col},${a})`; for (const [dx, dy, k] of [[0, 0, 1], [-.8, .25, .7], [.8, .2, .75], [-.3, -.55, .7], [.45, -.5, .6]]) { x.beginPath(); x.arc(cx + dx * r, cy + dy * r, r * k, 0, TAU); x.fill(); } };
const drop = (x, cx, cy, r, col = '#a9e0ff') => { shape(x, col, q => { q.moveTo(cx, cy - r * 1.7); q.bezierCurveTo(cx + r * .4, cy - r * .8, cx + r, cy - r * .3, cx + r, cy + r * .2); q.arc(cx, cy + r * .2, r, 0, PI); q.bezierCurveTo(cx - r, cy - r * .3, cx - r * .4, cy - r * .8, cx, cy - r * 1.7); }); oval(x, 'rgba(255,255,255,.8)', cx - r * .35, cy + r * .1, r * .2, r * .32, .3); };
const flame = (x, cx, cy, s, f) => { for (const [k, c] of [[1, C.TOMATO], [.68, '#ff8a1f'], [.38, C.LEMON]]) { const w = Math.sin(f * 1.3 + cx) * 16 * k; shape(x, c, q => { q.moveTo(cx - 62 * s * k, cy); q.bezierCurveTo(cx - 95 * s * k, cy + 90 * s * k, cx - 20 * s * k, cy + 120 * s * k, cx + w, cy + 270 * s * k); q.bezierCurveTo(cx + 20 * s * k, cy + 120 * s * k, cx + 95 * s * k, cy + 90 * s * k, cx + 62 * s * k, cy); q.closePath(); }); } };
function chilli(x, cx, cy, s, r = 0) { at(x, cx, cy, s, () => { shape(x, '#e8291c', q => { q.moveTo(-120, -34); q.bezierCurveTo(-40, -78, 90, -40, 190, 60); q.bezierCurveTo(90, 50, -30, 74, -120, 34); q.closePath(); }); line(x, 'rgba(255,215,190,.9)', 11, q => { q.moveTo(-84, -20); q.quadraticCurveTo(0, -40, 80, 0); }); shape(x, C.GREEN, q => { q.ellipse(-122, 0, 26, 42, 0, 0, TAU); }); line(x, C.GREEN, 17, q => { q.moveTo(-138, 0); q.quadraticCurveTo(-190, -10, -200, -52); }); }, r); }
function noodles(x, x0, x1, y0, y1, seed, f = 0, gap = 44) {     // glossy black strands: dark body, brown side, thin highlight
  x.save(); x.beginPath(); x.rect(x0 - 40, y0 - 90, x1 - x0 + 80, y1 - y0 + 180); x.clip(); let n = 0;
  for (let y = y0; y < y1 + gap; y += gap, n++) { const path = q => { const a = rnd(seed + n) * 6, h = 34 + rnd(seed + n + 40) * 40; for (let i = 0; i <= 24; i++) { const u = i / 24, px = lerp(x0 - 60, x1 + 60, u); q.lineTo(px, y + Math.sin(u * 7 + a + n) * h + Math.sin(u * 17 + a) * h * .3 + Math.sin(f * .1 + u * 5 + n) * 4); } };
    line(x, '#0d0605', gap * 1.12, path); line(x, '#4a2415', gap * .74, path); line(x, '#2a130c', gap * .5, path); x.save(); x.translate(0, -gap * .2); x.setLineDash([150, 90, 60, 130]); x.lineDashOffset = rnd(n) * 300; line(x, '#d99a6a', gap * .12, path); x.restore(); }
  x.restore();
}
function pot(x, cx, cy, s, o = {}) {                // the yellow tin pot every Korean noodle ad needs
  at(x, cx, cy, s, () => {
    for (const d of [-1, 1]) { line(x, '#a87418', 30, q => { q.moveTo(d * 285, 40); q.bezierCurveTo(d * 390, 20, d * 390, 110, d * 280, 100); }); }
    shape(x, C.GOLD, q => { q.moveTo(-300, -30); q.lineTo(-262, 215); q.quadraticCurveTo(-250, 255, -200, 255); q.lineTo(200, 255); q.quadraticCurveTo(250, 255, 262, 215); q.lineTo(300, -30); q.closePath(); });
    poly(x, '#f6cf6a', [[-240, 10], [-150, 10], [-138, 235], [-210, 235]]); poly(x, '#bd8420', [[200, 0], [298, -20], [258, 225], [205, 250]]);
    oval(x, '#c98f22', 0, -30, 312, 66); oval(x, '#241009', 0, -28, 280, 50);
    if (!o.empty) { x.save(); x.beginPath(); x.ellipse(0, -28, 280, 50, 0, 0, TAU); x.clip(); o.water ? (oval(x, '#5fb4ea', 0, -20, 280, 46), [...Array(7)].forEach((_, i) => { const u = (o.f * .06 + rnd(i)) % 1; oval(x, `rgba(255,255,255,${1 - u})`, -210 + i * 70, -20, 34 * u, 15 * u); })) : noodles(x, -280, 280, -70, 30, 5, 0, 26); x.restore(); }
  });
}
const lid = (x, cx, cy, s, r) => at(x, cx, cy, s, () => { shape(x, C.GOLD, q => { q.moveTo(-315, 20); q.quadraticCurveTo(-250, -90, 0, -96); q.quadraticCurveTo(250, -90, 315, 20); q.closePath(); }); shape(x, '#f6cf6a', q => { q.moveTo(-230, -14); q.quadraticCurveTo(-170, -70, -40, -78); q.lineTo(-60, -40); q.quadraticCurveTo(-150, -36, -230, -14); }); box(x, '#a87418', -315, 14, 630, 22, 11); box(x, C.INK, -40, -140, 80, 50, 20); }, r);
const bowl = (x, cx, cy, s, full = true) => at(x, cx, cy, s, () => { if (full) { x.save(); x.beginPath(); x.ellipse(0, -14, 190, 74, 0, PI, TAU); x.rect(-190, -16, 380, 30); x.clip(); noodles(x, -190, 190, -80, 10, 9, 0, 28); x.restore(); } shape(x, C.PAPER, q => { q.moveTo(-205, -8); q.bezierCurveTo(-190, 150, -90, 178, 0, 178); q.bezierCurveTo(90, 178, 190, 150, 205, -8); q.closePath(); }); shape(x, C.TOMATO, q => { q.moveTo(-203, 8); q.lineTo(203, 8); q.lineTo(198, 40); q.lineTo(-198, 40); q.closePath(); }); shape(x, '#e3d3b4', q => { q.moveTo(120, 40); q.lineTo(198, 40); q.bezierCurveTo(180, 140, 100, 176, 20, 178); q.bezierCurveTo(90, 150, 118, 100, 120, 40); }); box(x, '#e3d3b4', -76, 170, 152, 24, 8); });
function pack(x, cx, cy, s, name, sub, r = 0) {     // invented brand, own design: no real packet copied
  at(x, cx, cy, s, () => {
    box(x, 'rgba(60,10,5,.32)', -308, -388, 640, 820, 26);
    const zig = (y, d) => { const p = []; for (let i = 0; i <= 20; i++) p.push([-320 + i * 32, y + (i % 2 ? d * 16 : 0)]); return p; };
    poly(x, '#c22b1e', [...zig(-400, -1), ...zig(400, 1).reverse()]); box(x, C.TOMATO, -320, -345, 640, 690);
    for (const y of [-385, 352]) for (let i = 0; i < 20; i++) box(x, 'rgba(255,255,255,.25)', -312 + i * 32, y, 9, 34);
    oval(x, C.LEMON, 0, -130, 285, 205); oval(x, '#ffe98a', 0, -130, 250, 175);
    type(x, lay(x, name, 0, -130, 235, 500), 'hot');
    box(x, C.INK, -235, 82, 470, 84, 42); type(x, lay(x, sub, 0, 124, 64, 410), { fill: C.LEMON });
    bowl(x, 0, 250, .72); chilli(x, 175, 190, .5, -.5);
    poly(x, 'rgba(255,255,255,.2)', [[-300, -345], [-235, -345], [-275, 345], [-300, 345]]);
  }, r);
}

// ---------- people: invented cartoons, no real person's likeness. Head centre 0,0, about 230 wide; body runs down to y = 1500 ----------
function person(x, cx, cy, s, o) {
  const gran = o.kind === 'gran', girl = o.kind === 'girl', skin = gran ? '#eab98f' : '#f7c79c', dark = '#d08f64', HAIR = gran ? '#c9c4c4' : '#2a1716';
  at(x, cx, cy, s, () => {
    const cloth = { gran: '#7b4a8c', girl: C.TOMATO, man: C.LEMON }[o.kind], sleeve = { gran: '#e8a5b8', girl: C.TOMATO, man: C.LEMON }[o.kind];
    const arm = a => { if (!a) return; line(x, sleeve, 74, q => { q.moveTo(...a[0]); q.quadraticCurveTo(...a[1], ...a[2]); }); oval(x, skin, a[2][0], a[2][1], 44); };
    if (girl) { const p = o.perm || 0; for (let i = 0; i < 17; i++) { const a = PI * .82 + i / 16 * PI * 1.36, k = 150 + p * 80 + Math.sin(i * 2.4) * 10, w = p * Math.sin((o.f || 0) * 1.9 + i) * 9; oval(x, HAIR, Math.cos(a) * (k + w), Math.sin(a) * (k + 6 + w) - 14 - p * 46, 58 + p * 8); } oval(x, HAIR, 0, -52 - p * 40, 160 + p * 40, 132 + p * 40); }
    if (gran) { oval(x, HAIR, 0, -142, 62, 50); line(x, C.GREEN, 15, q => { q.moveTo(-92, -150); q.lineTo(92, -134); }); oval(x, C.GREEN, -96, -150, 14); }
    shape(x, cloth, q => { q.moveTo(-62, 138); q.bezierCurveTo(-190, 150, -194, 250, -204, 620); q.lineTo(-216, 1500); q.lineTo(216, 1500); q.lineTo(204, 620); q.bezierCurveTo(194, 250, 190, 150, 62, 138); q.closePath(); });
    x.save(); x.clip();
    if (o.kind === 'man') for (let i = 0; i < 16; i++) box(x, C.GREEN, -220, 215 + i * 84, 440, 38);
    if (girl) for (let i = 0; i < 126; i++) oval(x, C.PAPER, -190 + i % 6 * 76 + (Math.floor(i / 6) % 2) * 38, 190 + Math.floor(i / 6) * 66, 14);
    if (gran) { for (let i = -5; i < 16; i++) for (const d of [-1, 1]) line(x, '#5f3570', 6, q => { q.moveTo(-250, 180 + i * 90); q.lineTo(250, 180 + i * 90 + d * 250); }); box(x, '#e8a5b8', -18, 130, 36, 1400); for (let i = 0; i < 16; i++) oval(x, C.LEMON, 0, 215 + i * 84, 13); }
    x.restore();
    box(x, dark, -42, 84, 84, 88, 30);
    if (o.kind === 'man') poly(x, C.PAPER, [[-72, 134], [0, 196], [72, 134], [44, 118], [-44, 118]]); if (girl) for (const d of [-1, 1]) shape(x, C.PAPER, q => { q.moveTo(0, 160); q.quadraticCurveTo(d * 60, 110, d * 122, 150); q.quadraticCurveTo(d * 100, 226, d * 28, 218); q.closePath(); });
    if (o.armsBack) o.arms?.forEach(arm);
    x.save(); x.rotate(o.tilt || 0);
    for (const d of [-1, 1]) { oval(x, dark, d * 112, 10, 24, 34); if (girl) oval(x, C.LEMON, d * 122, 62, 20); }
    const head = q => { q.moveTo(-114, -20); q.bezierCurveTo(-118, -156, 118, -156, 114, -20); q.bezierCurveTo(112, 74, 62, 126, 0, 126); q.bezierCurveTo(-62, 126, -112, 74, -114, -20); q.closePath(); };
    shape(x, skin, head);
    if (o.heat) { x.save(); x.beginPath(); head(x); x.clip(); const y = lerp(135, -150, o.heat); shape(x, '#e23222', q => { q.moveTo(-130, 140); for (let i = 0; i <= 12; i++) q.lineTo(-130 + i * 22, y + Math.sin(i + (o.f || 0) * .5) * 7); q.lineTo(134, 140); q.closePath(); }); x.restore(); }
    if (o.kind === 'man') shape(x, HAIR, q => { q.moveTo(-122, 0); q.bezierCurveTo(-150, -190, 130, -210, 124, 0); q.quadraticCurveTo(112, -50, 84, -72); q.quadraticCurveTo(0, -60, -52, -104); q.quadraticCurveTo(-90, -80, -98, -40); q.closePath(); });
    if (girl) for (let i = 0; i < 6; i++) oval(x, HAIR, -92 + i * 37, -96 - Math.sin(i / 5 * PI) * 22 - (o.perm || 0) * 16, 35);
    if (gran) shape(x, HAIR, q => { q.moveTo(-118, -10); q.bezierCurveTo(-136, -172, 136, -172, 118, -10); q.quadraticCurveTo(92, -84, 0, -104); q.quadraticCurveTo(-92, -84, -118, -10); });
    const ink = o.heat > .55 ? '#4d0906' : C.INK;
    for (const d of [-1, 1]) {
      const a = d * 46;
      if (o.eye === 'wide') { oval(x, '#fff', a, -12, 31, 35); oval(x, ink, a + (o.look || 0) * 9, -10, 11); }
      else if (o.eye === 'shut') line(x, ink, 11, q => { q.moveTo(a - d * 25, -30); q.lineTo(a + d * 3, -12); q.lineTo(a - d * 25, 6); if (d) { } });
      else if (o.eye === 'happy') line(x, ink, 11, q => { q.moveTo(a - 24, -4); q.quadraticCurveTo(a, -36, a + 24, -4); });
      else if (gran) { line(x, ink, 11, q => { q.moveTo(a - 27, -10); q.quadraticCurveTo(a, o.blink ? -4 : -20, a + 27, -10); }); if (!o.blink) oval(x, ink, a, -7, 9); line(x, dark, 6, q => { q.moveTo(a - 22, 16); q.quadraticCurveTo(a, 26, a + 22, 14); }); }
      else oval(x, ink, a, -10, 13, 17);
      const b = o.brow || 0; line(x, gran ? '#968f8f' : ink, 11, q => { q.moveTo(a - d * 24, -48 - b); q.lineTo(a + d * 26, -52 + b * .5); });
      if (!o.heat) oval(x, 'rgba(230,80,60,.35)', d * 76, 34, 25, 18);
      if (gran) line(x, dark, 6, q => { q.moveTo(d * 40, 46); q.quadraticCurveTo(d * 62, 66, d * 52, 96); });
    }
    line(x, o.heat ? '#a81a10' : dark, 9, q => { q.moveTo(-10, 28); q.quadraticCurveTo(2, 38, 13, 27); });
    const m = o.mouth || 'smile', M = 72;
    if (m === 'open') { shape(x, '#7d1712', q => { q.moveTo(-44, M - 14); q.quadraticCurveTo(0, M - 4, 44, M - 14); q.quadraticCurveTo(32, M + 36, 0, M + 36); q.quadraticCurveTo(-32, M + 36, -44, M - 14); }); shape(x, '#fff', q => { q.moveTo(-36, M - 10); q.quadraticCurveTo(0, M, 36, M - 10); q.lineTo(30, M + 4); q.quadraticCurveTo(0, M + 11, -30, M + 4); q.closePath(); }); }
    if (m === 'scream') { oval(x, '#7d1712', 0, M + 4, 40, 45); oval(x, '#f0867a', 0, M + 28, 22, 14); }
    if (m === 'grit') { box(x, '#fff', -46, M - 14, 92, 34, 12); for (let i = 1; i < 5; i++) line(x, ink, 5, q => { q.moveTo(-46 + i * 18.4, M - 14); q.lineTo(-46 + i * 18.4, M + 20); }); line(x, ink, 5, q => { q.moveTo(-44, M + 3); q.lineTo(44, M + 3); }); }
    if (m === 'smile') line(x, ink, 10, q => { q.moveTo(-34, M - 6); q.quadraticCurveTo(0, M + 24, 34, M - 6); });
    if (m === 'flat') line(x, ink, 10, q => { q.moveTo(-28, M + 6); q.quadraticCurveTo(0, M, 28, M + 6); });
    x.restore();
    if (!o.armsBack) o.arms?.forEach(arm);
  }, o.lean || 0);
}
// ---------- finish: gently faded corners, not moved by a shot's screen shake ----------
function frame(x) { x.setTransform(1, 0, 0, 1, 0, 0); const g = x.createRadialGradient(540, 900, 700, 540, 960, 1260); g.addColorStop(0, 'rgba(60,20,0,0)'); g.addColorStop(1, 'rgba(60,20,0,.3)'); x.fillStyle = g; x.fillRect(0, 0, W, H); }
return { c: { ACC: C.LEMON, PAPER: C.PAPER, MAIN: C.TOMATO }, C, STY, PAL: { none: null }, CONF: [C.LEMON, C.TOMATO, C.PAPER, C.GREEN, C.SKY, '#ff8a1f'], background: () => {}, frame, clock: false,
  shape, oval, box, poly, line, at, lay, type, hit, slam, puff, drop, flame, chilli, noodles, pot, lid, bowl, pack, person };
};
