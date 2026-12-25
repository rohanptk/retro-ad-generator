// 1980s-90s Indian television, drawn as inked cel cartoons on painted sets. See guide.md.
// Two moods share the drawing tools: a bright product advert (rounded Baloo) and a grey printed notice (Rozha serif).
window.VIBE = K => {
const { W, H, PI, TAU, clamp, ph, back, lerp, rnd } = K, INK = '#2a1410', PAPER = '#f7ead0', ACC = '#eda31c', MAIN = '#b8312f', TEAL = '#2e7d7a', LEAF = '#3f8f3a';
const STY = {                                       // family, fill, outline, hard shadow
  shout:  { font: 'title-hi', fill: PAPER, line: '#7c1a1b', shade: '#4d0d10' },
  sunny:  { font: 'title-hi', fill: '#ffd04a', line: '#7c1a1b', shade: '#4d0d10' },
  name:   { font: 'title-hi', fill: MAIN, line: PAPER, shade: '#5a1512' },
  leaf:   { font: 'title-hi', fill: '#fff6d8', line: '#1f5a2b', shade: '#0f3517' },
  notice: { font: 'rozha', fill: '#15100e', line: null, shade: null },
  noticeW:{ font: 'rozha', fill: '#f4efe4', line: null, shade: '#15100e' },
  song:   { font: 'rozha', fill: '#ffe07a', line: '#8d1f3c', shade: '#4c0d22' },
};
// ---------- ink ----------
const shape = (x, fill, fn, lw = 7, ink = INK) => { x.beginPath(); fn(x); if (fill) { x.fillStyle = fill; x.fill(); } if (lw) { x.strokeStyle = ink; x.lineWidth = lw; x.lineJoin = x.lineCap = 'round'; x.stroke(); } };
const oval = (x, fill, cx, cy, rx, ry, lw = 7, r = 0) => shape(x, fill, c => c.ellipse(cx, cy, rx, ry, r, 0, TAU), lw);
const box = (x, fill, a, b, w, h, r = 0, lw = 7) => shape(x, fill, c => c.roundRect(a, b, w, h, r), lw);
const poly = (x, fill, pts, lw = 7) => shape(x, fill, c => { pts.forEach(p => c.lineTo(...p)); c.closePath(); }, lw);
const line = (x, fn, lw = 7, col = INK) => shape(x, null, fn, lw, col);
const grad = (x, y0, y1, ...cs) => { const g = x.createLinearGradient(0, y0, 0, y1); cs.forEach((c, i) => g.addColorStop(i / (cs.length - 1), c)); return g; };
const limb = (x, pts, w, col) => { for (const [d, c] of [[14, INK], [0, col]]) line(x, q => { q.moveTo(...pts[0]); q.quadraticCurveTo(...pts[1], ...pts[2]); }, w + d, c); };

// ---------- lettering ----------
function word(x, t, cx, cy, size, sty, align = 'center', part = 'both') {
  const s = STY[sty]; x.lang = 'hi'; x.font = `900 ${size}px ${s.font}`; x.textAlign = align; x.textBaseline = 'alphabetic'; x.lineJoin = 'round'; const y = cy + size * .24;
  if (part !== 'fill' && s.shade) { x.fillStyle = x.strokeStyle = s.shade; x.lineWidth = s.line ? size * .15 : 1; x.strokeText(t, cx + size * .055, y + size * .07); x.fillText(t, cx + size * .055, y + size * .07); }
  if (part !== 'fill' && s.line) { x.strokeStyle = s.line; x.lineWidth = size * .15; x.strokeText(t, cx, y); }
  if (part !== 'under') { x.fillStyle = s.fill; x.fillText(t, cx, y); }
}
// rows of text; whole words pop in one after another, because Hindi letters join
// stag: frames between words, or a list with the frame each word lands on
function title(x, text, f, y0, gap, size, sty, stag = 4, maxW = 920, t0 = 0) {
  // outlines of every row first, so none covers a vowel sign of the row above
  for (const part of ['under', 'fill']) { let n = 0; for (const [r, t] of text.split('\n').entries()) {
    const font = z => x.font = `900 ${z}px ${STY[sty].font}`; font(100); const sz = Math.min(size, maxW / (x.measureText(t).width / 100 + .15)); font(sz);
    const ws = t.split(' '), sp = x.measureText(' ').width, wd = ws.map(w => x.measureText(w).width); let px = 540 - (wd.reduce((a, b) => a + b, 0) + sp * (ws.length - 1)) / 2;
    ws.forEach((w, i) => { const at = Array.isArray(stag) ? stag[n] : t0 + n * stag, k = back(ph(f, at, at + 6), 1.5); n++; if (k > .02) { x.save(); x.translate(px + wd[i] / 2, y0 + r * gap); x.scale(k, k); word(x, w, 0, 0, sz, sty, 'center', part); x.restore(); } px += wd[i] + sp; });
  } }
}

// ---------- people: invented cartoons, no real person's likeness. Head centre at 0,0, about 200 x 245; body runs down to y = 640 ----------
const eye = (x, d, o, look) => {
  const k = o.eye || 'open', a = d * 42;
  if (k === 'closed') return line(x, q => { q.moveTo(a - 22, -6); q.quadraticCurveTo(a, -26, a + 22, -6); }, 8);
  oval(x, o.red ? '#ffe3d6' : '#fffaf0', a, -8, 23, k === 'stare' ? 25 : 18, 5); oval(x, INK, a + look * 9, k === 'half' ? -1 : -8, 9, 10, 0);
  if (k === 'half') { shape(x, o.skin, q => { q.ellipse(a, -9, 24, 19, 0, PI, TAU); q.closePath(); }, 5); }
};
function person(x, cx, cy, s, o) {
  x.save(); x.translate(cx, cy); x.scale(s, s); const c = o.cloth, dk = 'rgba(42,20,16,.16)';
  if (o.lean) x.rotate(o.lean);
  const arm = i => { const a = o.arms?.[i]; if (!a) return; const d = i ? 1 : -1; limb(x, [[d * 138, 225], a[0], a[1]], 66, o.sleeve || c);
    x.save(); x.translate(...a[1]); x.rotate(a[2] || 0); if (a[3] === 'point') box(x, o.skin, -11, -92, 24, 80, 12, 6); oval(x, o.skin, 0, 0, 40, 38, 7); if (a[3] === 'palm') for (let q = 0; q < 4; q++) box(x, o.skin, 20, -36 + q * 18, 62, 20, 10, 5); x.restore(); };
  if (o.behind) o.arms.forEach((_, i) => arm(i));
  if (o.hair === 'bun') oval(x, '#241a1a', 0, -132, 62, 52);
  shape(x, c, q => { q.moveTo(-60, 150); q.bezierCurveTo(-190, 165, -182, 260, -190, 640); q.lineTo(190, 640); q.bezierCurveTo(182, 260, 190, 165, 60, 150); q.closePath(); });
  box(x, o.skin, -40, 88, 80, 96, 30);
  if (o.kind === 'sari') { shape(x, o.cloth2, q => { q.moveTo(-126, 172); q.bezierCurveTo(-60, 300, 120, 420, 188, 560); q.lineTo(190, 640); q.lineTo(-190, 640); q.bezierCurveTo(-186, 420, -186, 260, -126, 172); q.closePath(); }); line(x, q => { q.moveTo(-104, 196); q.bezierCurveTo(-40, 312, 120, 440, 184, 588); }, 17, '#f2bd3a'); for (let i = 0; i < 4; i++) line(x, q => { q.moveTo(-160 + i * 40, 330 + i * 34); q.quadraticCurveTo(-140 + i * 44, 480, -130 + i * 50, 630); }, 4, dk); }
  if (o.kind === 'jacket') { poly(x, '#f3ecdc', [[-44, 160], [0, 236], [44, 160], [26, 640], [-26, 640]]); line(x, q => { q.moveTo(-46, 158); q.lineTo(-22, 270); q.lineTo(-22, 640); q.moveTo(46, 158); q.lineTo(22, 270); q.lineTo(22, 640); }); for (let i = 0; i < 4; i++) oval(x, '#f3ecdc', 46, 320 + i * 80, 8, 8, 4); box(x, null, -140, 330, 74, 60, 6, 5); }
  if (o.kind === 'kurta') { line(x, q => { q.moveTo(0, 180); q.lineTo(0, 400); }, 5); for (let i = 0; i < 3; i++) oval(x, '#f2bd3a', 0, 230 + i * 56, 7, 7, 3); }
  if (o.kind === 'tee') { shape(x, null, q => q.ellipse(0, 156, 62, 36, 0, 0, PI), 7); }
  x.save(); x.rotate(o.tilt || 0);
  for (const d of [-1, 1]) { oval(x, o.skin, d * 101, 4, 21, 32); if (o.kind === 'sari') oval(x, '#f2bd3a', d * 108, 44, 11, 14, 4); }
  shape(x, o.skin, q => { q.moveTo(-100, -20); q.bezierCurveTo(-104, -150, 104, -150, 100, -20); q.bezierCurveTo(98, 80, 50, 128, 0, 128); q.bezierCurveTo(-50, 128, -98, 80, -100, -20); q.closePath(); });
  if (o.blush) for (const d of [-1, 1]) oval(x, `rgba(222,84,58,${o.blush})`, d * 62, 40, 27, 18, 0);
  const hc = o.hair === 'grey' ? '#cfc8bd' : '#241a1a';
  if (o.hair === 'messy') shape(x, hc, q => { q.moveTo(-106, 0); [[-122, -60], [-104, -74], [-118, -128], [-76, -124], [-62, -172], [-22, -138], [14, -178], [38, -138], [86, -152], [92, -104], [124, -84], [106, 0], [84, -58], [44, -72], [8, -54], [-34, -78], [-80, -50]].forEach(p => q.lineTo(...p)); q.closePath(); });
  else shape(x, hc, q => { q.moveTo(-105, 2); q.bezierCurveTo(-134, -168, 134, -168, 105, 2); q.quadraticCurveTo(98, -70, 48, -88); q.quadraticCurveTo(-10, -70, -40, -94); q.quadraticCurveTo(-94, -70, -105, 2); q.closePath(); });
  if (o.hair !== 'bun') line(x, q => { q.moveTo(-34, -112); q.quadraticCurveTo(10, -128, 56, -108); }, 6, 'rgba(255,255,255,.25)');
  for (const d of [-1, 1]) { eye(x, d, o, o.look || 0); const b = o.brow?.[d > 0 ? 1 : 0] || [0, 0]; line(x, q => { q.moveTo(d * 68, -42 - b[0]); q.quadraticCurveTo(d * 46, -56 - b[0], d * 20, -42 - b[1]); }, o.tache ? 13 : 9, hc === '#241a1a' ? hc : '#8d857a'); }
  if (o.bags) for (const d of [-1, 1]) line(x, q => { q.moveTo(d * 24, 22); q.quadraticCurveTo(d * 44, 34, d * 64, 20); }, 5, 'rgba(60,30,60,.55)');
  if (o.specs) { for (const d of [-1, 1]) box(x, 'rgba(255,255,255,.18)', d * 45 - 36, -36, 72, 58, 16, 8); line(x, q => { q.moveTo(-9, -12); q.lineTo(9, -12); }, 8); }
  line(x, q => { q.moveTo(4, 2); q.quadraticCurveTo(22, 40, -4, 42); }, 6);
  if (o.bindi) oval(x, MAIN, 0, -62, 10, 10, 0);
  const m = o.mouth || 'smile', my = o.tache ? 88 : 74;
  if (o.tache) shape(x, hc, q => { q.moveTo(0, 54); q.bezierCurveTo(30, 40, 62, 58, 78, 44); q.bezierCurveTo(72, 88, 26, 84, 0, 70); q.bezierCurveTo(-26, 84, -72, 88, -78, 44); q.bezierCurveTo(-62, 58, -30, 40, 0, 54); }, 4);
  if (m === 'open') { shape(x, '#7a1a1c', q => { q.moveTo(-40, my - 10); q.quadraticCurveTo(0, my - 2, 40, my - 10); q.quadraticCurveTo(28, my + 38, 0, my + 38); q.quadraticCurveTo(-28, my + 38, -40, my - 10); }, 6); shape(x, '#fffaf0', q => { q.moveTo(-31, my - 5); q.quadraticCurveTo(0, my + 2, 31, my - 5); q.lineTo(26, my + 8); q.quadraticCurveTo(0, my + 13, -26, my + 8); q.closePath(); }, 0); }
  else line(x, q => { const k = { smile: 24, dreamy: 34, flat: 0, frown: -20, smirk: 14 }[m]; q.moveTo(-34, my + (m === 'smirk' ? 8 : 0)); q.quadraticCurveTo(0, my + k, 36, my - (m === 'smirk' ? 8 : 0)); }, 8, o.lips || INK);
  x.restore();
  if (!o.behind) o.arms?.forEach((_, i) => arm(i));
  x.restore();
}
// ---------- grass: curved tapering blades, batched by colour ----------
const GREENS = ['#2c7431', '#4ba53f', '#86c648'];
function grass(x, a, b, y, h, n, seed, f, dy = 0, cols = GREENS) {
  cols.forEach((c, j) => { x.fillStyle = c; x.beginPath(); for (let i = j; i < n; i += cols.length) { const r = q => rnd(seed + i * 5 + q), px = lerp(a, b, r(0)), py = y + r(1) * dy, q = h * (.55 + r(2) * .6), w = q * .055 + 3, sw = (r(3) - .5) * q * .7 + Math.sin(f * .08 + px * .012) * q * .08; x.moveTo(px - w, py); x.quadraticCurveTo(px - w * .4, py - q * .6, px + sw, py - q); x.quadraticCurveTo(px + w * 1.3, py - q * .5, px + w, py); } x.fill(); });
}
// ---------- finish: paper grain, soft dark corners ----------
let grain;
function frame(x, f) {
  if (!grain) { grain = K.canvas(270, 270); const g = grain.getContext('2d'), d = g.createImageData(270, 270); for (let i = 0; i < 270 * 270; i++) { const v = rnd(i) * 255; d.data.set([v, v, v, 34], i * 4); } g.putImageData(d, 0, 0); }
  x.save(); x.globalCompositeOperation = 'overlay'; x.fillStyle = x.createPattern(grain, 'repeat'); const o = f % 5 * 53; x.translate(-o, -o); x.scale(2, 2); x.fillRect(0, 0, W, H); x.restore();
  const g = x.createRadialGradient(540, 900, 640, 540, 960, 1240); g.addColorStop(0, 'rgba(50,15,0,0)'); g.addColorStop(1, 'rgba(50,15,0,.42)'); x.fillStyle = g; x.fillRect(0, 0, W, H);
}
const background = () => {};                        // every shot paints its own set
const load = async () => document.fonts.add(await new FontFace('rozha', 'url(/kit/fonts/RozhaOne-Regular.ttf)').load());
return { c: { ACC, PAPER, MAIN, INK, TEAL, LEAF }, STY, PAL: { none: null }, CONF: [ACC, MAIN, PAPER, TEAL, LEAF, '#e8709a'], background, frame, load, clock: false, shape, oval, box, poly, line, grad, limb, word, title, person, grass, GREENS };
};
