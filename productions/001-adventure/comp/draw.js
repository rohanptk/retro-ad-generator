// Every frame is a pure function of the frame number: draw(ctx, f). Text and timing come from lines.json (window.DATA).
(() => {
const W = 1080, H = 1920, PI = Math.PI, TAU = PI * 2;
const clamp = (t, a = 0, b = 1) => Math.max(a, Math.min(b, t));
const ph = (f, a, b) => clamp((f - a) / (b - a));
const out3 = t => 1 - (1 - t) ** 3, back = (t, s = 1.8) => 1 + (s + 1) * (t - 1) ** 3 + s * (t - 1) ** 2;
const lerp = (a, b, t) => a + (b - a) * t;
const rnd = n => { let t = (n + 1) * 0x6D2B79F5 | 0; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const canvas = (w, h) => Object.assign(document.createElement('canvas'), { width: Math.ceil(w), height: Math.ceil(h) });

// ---------- look ----------
const YEL = '#ffd90f', WHT = '#fffbe8', RED = '#e3121b', CYAN = '#25b9ff', PINK = '#ff5c9a';
const STY = {                                       // fill cycle, inner outline, outer outline, extrusion
  fire:  { fills: [YEL, '#ffa800', WHT], in: '#a3000c', out: '#fff3c4', ext: '#6d0509' },
  gold:  { fills: [YEL], in: '#c90f14', out: WHT, ext: '#5c0408' },
  ice:   { fills: [WHT], in: '#1f3fc4', out: '#bfe6ff', ext: '#0a1a63' },
  cool:  { fills: [WHT, CYAN, WHT], in: '#1a36b8', out: WHT, ext: '#0a1a63' },
  red:   { fills: [RED], in: WHT, out: '#22120c', ext: '#22120c' },
  burst: { fills: ['#b0000f'], in: '#fff', out: '#22120c', ext: '#22120c' },     // darker red: Korean strokes are thin and need the brightness contrast on tape
  green: { fills: ['#19d81f'], in: '#083d12', out: WHT, ext: '#083d12' },
};
const PAL = {                                       // ray A, ray B, centre glow, edge shade
  s1: ['#c9101c', '#7d0912', '#ff4a33', '#3a0207'], s2: ['#3f9bea', '#1b52c0', '#8fd6ff', '#0b2670'],
  s3: ['#ffa62b', '#ff7a12', '#ffe066', '#b84300'], s4: ['#4fb25a', '#0c7c4b', '#b6f277', '#04402a'],
  s5: ['#ffc21f', '#a95a14', '#fff08a', '#4a2204'], s6: ['#ff5a1e', '#dd0f1a', '#ffc83d', '#7a0409'],
  s7: ['#7fd0f0', '#279fe0', '#f2ffe0', '#0d5fa6'], s8: ['#ff6a1c', '#dc0f16', '#ffd23f', '#7a0409'],
};
const FONT = { ja: 'Dela', 'zh-Hant': 'TC', ko: 'KR', en: 'Anton' };
// hero: [scale, dx, dy] of the 3D layer about the frame centre. ground: y of its feet in the source render. cy: sunburst centre.
const SHOTS = {
  s1: { cy: 1010, hero: [.84, 0, 15], ground: 1375, floor: 'shadow', beams: 1 },
  s2: { cy: 1010, hero: [.84, 0, 0], ground: 1360, floor: 'podium' },
  s3: { cy: 980, hero: [.88, 0, -45], ground: 1325, floor: 'podium' },
  s4: { cy: 960, hero: [.86, 0, 10] },
  s5: { cy: 990, hero: [1, 0, 0], line: 4 },
  s6: { cy: 1000, hero: [.84, 0, 45], ground: 1395, floor: 'shadow' },
  s7: { cy: 1000, hero: [1.1, 0, -60] },
  s8: { cy: 900, hero: [1, 0, 0], ground: 1366, floor: 'podium', beams: 1 },
};
let L, SEQ, LINES, order;
const linesOf = s => LINES.filter(l => l.shot === s);

// ---------- 3D layer ----------
const imgs = new Map();
const seqFrame = (s, f) => SEQ[s] ? clamp(Math.floor(f), 0, SEQ[s] - 1) : -1;
async function loadImg(s, f) {
  const i = seqFrame(s, f); if (i < 0) return;
  const k = s + i; if (imgs.has(k)) return;
  const im = new Image(); im.src = `${L.base}/${s}/${String(i).padStart(4, '0')}.png`;
  await im.decode(); imgs.set(k, im);
  if (imgs.size > 6) imgs.delete(imgs.keys().next().value);
}
let sil, layer;
function cutout(x, src, t, line = 9) {                        // white sticker outline + soft shadow, both from the layer's alpha
  const s = sil.getContext('2d'); s.setTransform(1, 0, 0, 1, 0, 0);
  s.globalCompositeOperation = 'copy'; s.drawImage(src, 0, 0, W, H);
  s.globalCompositeOperation = 'destination-in'; s.drawImage(src, 0, 0, W, H); s.drawImage(src, 0, 0, W, H);   // alpha^3: faint pixels get no outline
  s.globalCompositeOperation = 'source-in'; s.fillStyle = '#fffdf2'; s.fillRect(0, 0, W, H);
  const o = layer.getContext('2d'); o.clearRect(0, 0, W, H);
  for (const r of [line, line * .55]) for (let i = 0; i < 20; i++) o.drawImage(sil, Math.cos(i * TAU / 20) * r, Math.sin(i * TAU / 20) * r);
  x.save(); x.translate(W / 2 + t[1], H / 2 + t[2]); x.scale(t[0], t[0]); x.translate(-W / 2, -H / 2);
  x.save(); x.shadowColor = 'rgba(40,5,0,.55)'; x.shadowBlur = 26; x.shadowOffsetX = 14; x.shadowOffsetY = 22; x.drawImage(layer, 0, 0); x.restore();
  x.drawImage(src, 0, 0, W, H); x.restore();
}
function placeholder(s, f) {                        // stand-in until Blender frames exist
  const c = canvas(W, H), x = c.getContext('2d'), g = SHOTS[s].ground || 1300;
  const rr = (a, b, w, h, r, c) => { x.fillStyle = c; x.beginPath(); x.roundRect(a, b, w, h, r); x.fill(); };
  const laptop = (cx, y, k, hat) => { x.save(); x.translate(cx, y); x.scale(k, k); x.rotate(Math.sin(f / 7) * .03);
    rr(-250, -90, 500, 90, 24, '#e6d8b4'); rr(-215, -430, 430, 340, 34, '#f3e7c8'); rr(-175, -395, 350, 270, 24, '#24403c');
    if (hat) { x.fillStyle = '#7b4a22'; x.beginPath(); x.ellipse(0, -430, 250, 38, 0, 0, TAU); x.fill(); rr(-135, -560, 270, 130, 50, '#7b4a22'); rr(-135, -470, 270, 32, 4, '#2c1608'); } x.restore(); };
  if (s === 's4') { rr(-0 + 380, 1000, 320, 340, 16, '#8a8a78'); x.fillStyle = '#f0b51d'; x.beginPath(); x.ellipse(540, 850, 120, 160, 0, 0, TAU); x.fill(); }
  else if (s === 's5') { x.fillStyle = '#7a6a5a'; x.beginPath(); x.arc(540, 850, 260 + f * 2, 0, TAU); x.fill(); laptop(540 + Math.sin(f / 4) * 40, 1330, .7, 1); }
  else if (s === 's7') { rr(140, 760, 800, 560, 20, '#e8cf94'); x.strokeStyle = RED; x.lineWidth = 16; x.setLineDash([36, 20]); x.beginPath(); x.moveTo(230, 1200); x.quadraticCurveTo(540, 760, 230 + 600 * ph(f, 5, 37), 900); x.stroke(); }
  else laptop(540, g, s === 's6' ? .85 : 1, s > 's2');
  x.font = '700 34px Barlow'; x.textAlign = 'center'; x.fillStyle = '#000'; x.fillText(`3D PLACEHOLDER ${s} ${f}`, 540, g - 30);
  return c;
}
function hero(x, s, f, t = SHOTS[s].hero) {
  const i = seqFrame(s, f);
  cutout(x, i < 0 ? placeholder(s, f) : imgs.get(s + i), t, SHOTS[s].line);
}

// ---------- scenery ----------
function sunburst(x, s, f) {
  const [a, b, glow, edge] = PAL[s], cy = SHOTS[s].cy, n = 14, rot = f * .0085 * (order.indexOf(s) % 2 ? -1 : 1);
  x.fillStyle = b; x.fillRect(0, 0, W, H); x.fillStyle = a; x.beginPath();
  for (let i = 0; i < n; i++) { const t = rot + i * TAU / n; x.moveTo(540, cy); x.lineTo(540 + Math.cos(t) * 2400, cy + Math.sin(t) * 2400); x.lineTo(540 + Math.cos(t + PI / n) * 2400, cy + Math.sin(t + PI / n) * 2400); }
  x.fill();
  let g = x.createRadialGradient(540, cy, 0, 540, cy, 820); g.addColorStop(0, glow); g.addColorStop(.25, glow + 'b0'); g.addColorStop(1, glow + '00');
  x.fillStyle = g; x.fillRect(0, 0, W, H);
  g = x.createRadialGradient(540, 960, 700, 540, 960, 1250); g.addColorStop(0, edge + '00'); g.addColorStop(1, edge + 'c0'); x.fillStyle = g; x.fillRect(0, 0, W, H);
}
function bulbs(x, f) {
  const step = 72, m = 26, on = Math.floor(f / 10) % 2; let i = 0;
  const dot = (a, b) => { const lit = (i++ + on) % 2; x.fillStyle = 'rgba(60,10,0,.55)'; x.beginPath(); x.arc(a, b, 15, 0, TAU); x.fill();
    x.fillStyle = lit ? '#fff6cf' : '#e08a1e'; x.beginPath(); x.arc(a, b, 11, 0, TAU); x.fill(); };
  const nx = Math.round((W - 2 * m) / step), ny = Math.round((H - 2 * m) / step), dx = (W - 2 * m) / nx, dy = (H - 2 * m) / ny;
  for (let k = 0; k < nx; k++) dot(m + k * dx, m); for (let k = 0; k < ny; k++) dot(W - m, m + k * dy);
  for (let k = 0; k < nx; k++) dot(W - m - k * dx, H - m); for (let k = 0; k < ny; k++) dot(m, H - m - k * dy);
}
function floor(x, s, t) {
  const c = SHOTS[s]; if (!c.floor) return;
  const k = t[0], y = 960 + t[2] + (c.ground - 960) * k, cx = 540 + t[1];
  const el = (dy, rx, ry, col) => { x.fillStyle = col; x.beginPath(); x.ellipse(cx, y + dy * k, rx * k, ry * k, 0, 0, TAU); x.fill(); };
  if (c.floor === 'shadow') return el(0, 420, 84, 'rgba(45,0,4,.72)');
  el(52, 440, 92, 'rgba(60,15,0,.35)'); el(34, 430, 86, '#a85a08'); el(20, 430, 86, '#d98a12');
  const g = x.createLinearGradient(cx - 430 * k, 0, cx + 430 * k, 0); g.addColorStop(0, '#ffc62e'); g.addColorStop(.5, '#fff0a0'); g.addColorStop(1, '#f7a916');
  el(0, 430, 86, '#fff3b8'); el(3, 414, 78, g); el(0, 300, 48, 'rgba(150,70,0,.35)');
}
function beams(x, f) {
  x.save(); x.globalCompositeOperation = 'screen';
  [['#9dffc0', .055, .3, 200], ['#ff7bf0', -.047, 1.9, 880], ['#ffe98a', .038, 2.6, 540]].forEach(([c, w, p, ox]) => {
    const a = p + f * w, dx = Math.cos(a) * 2400, dy = Math.sin(a) * 2400, y = 900;
    for (const [lw, al] of [[26, .16], [7, .9]]) { x.strokeStyle = c; x.globalAlpha = al; x.lineWidth = lw; x.beginPath(); x.moveTo(ox - dx, y - dy); x.lineTo(ox + dx, y + dy); x.stroke(); }
  }); x.restore();
}
const CONF = [YEL, '#25b9ff', '#28c840', PINK, WHT, '#ff9d1c'];
function confetti(x, f, n, seed) {
  for (let i = 0; i < n; i++) {
    const r = k => rnd(seed + i * 7 + k), v = 7 + r(1) * 9, y = ((r(2) * 2100 + v * f) % 2100) - 90, px = r(0) * W + Math.sin(f * .1 + i) * 26;
    x.save(); x.translate(px, y); x.rotate(f * (.1 + r(3) * .2) + i); x.fillStyle = CONF[i % 6]; const w = 16 + r(4) * 12; x.fillRect(-w / 2, -w / 2 * Math.cos(f * .3 + i), w, w * Math.cos(f * .3 + i)); x.restore();
  }
}
function star5(x, cx, cy, r, rot, n = 5, q = .45) { x.beginPath(); for (let i = 0; i < n * 2; i++) { const a = rot + i * PI / n, k = i % 2 ? r * q : r; x.lineTo(cx + Math.cos(a) * k, cy + Math.sin(a) * k); } x.closePath(); x.fill(); }
function burst(x, t, cx, cy, seed, spread = 1) {    // little stars thrown off when a character lands
  if (t < 0 || t > 20) return;
  for (let i = 0; i < 10; i++) { const a = rnd(seed + i) * TAU, v = (9 + rnd(seed + i + 50) * 20) * spread, d = 50 + v * 8 * (1 - Math.exp(-t / 8));
    x.globalAlpha = 1 - ph(t, 12, 20); x.fillStyle = CONF[(i + seed) % 6]; star5(x, cx + Math.cos(a) * d, cy + Math.sin(a) * d + t * t * .7, 11 + rnd(seed + i + 90) * 11, t * .2 + i); }
  x.globalAlpha = 1;
}
function sparkle(x, cx, cy, r, f, p) {              // slow twinkle with a lens streak
  const k = Math.max(0, Math.sin((f + p) * TAU / 22)); if (k < .05) return;
  x.save(); x.globalCompositeOperation = 'screen'; x.translate(cx, cy);
  const g = x.createRadialGradient(0, 0, 0, 0, 0, r * k); g.addColorStop(0, 'rgba(255,250,210,.9)'); g.addColorStop(1, 'rgba(255,240,170,0)'); x.fillStyle = g; x.fillRect(-r, -r, 2 * r, 2 * r); x.restore();
  x.fillStyle = '#fffef4'; star5(x, cx, cy, r * k, -PI / 2, 4, .1); star5(x, cx, cy, r * k * .5, PI / 4, 4, .16);
}
function speedLines(x, f, cy) {
  x.fillStyle = 'rgba(70,28,0,.55)';
  for (let i = 0; i < 34; i++) { const s = i + Math.floor(f / 2) * 40, a = rnd(s) * TAU, r0 = 560 + rnd(s + 9) * 260, w = .008 + rnd(s + 5) * .014;
    x.beginPath(); x.moveTo(540 + Math.cos(a) * r0, cy + Math.sin(a) * r0 * 1.25); x.lineTo(540 + Math.cos(a - w) * 1700, cy + Math.sin(a - w) * 1700); x.lineTo(540 + Math.cos(a + w) * 1700, cy + Math.sin(a + w) * 1700); x.fill(); }
}
function ribbon(x, y, w, h, col, dark, t) {
  const k = back(ph(t, 0, 7)); if (k < .05) return; w *= k; const l = 540 - w / 2, r = 540 + w / 2;
  x.fillStyle = 'rgba(40,5,0,.4)'; x.fillRect(l + 8, y + 16, w, h);
  for (const s of [-1, 1]) { const e = s < 0 ? l : r; x.fillStyle = dark; x.beginPath(); x.moveTo(e - s * 34, y + 26); x.lineTo(e + s * 52, y + 26); x.lineTo(e + s * 22, y + 26 + h / 2); x.lineTo(e + s * 52, y + 26 + h); x.lineTo(e - s * 34, y + 26 + h); x.fill(); }
  x.fillStyle = YEL; x.fillRect(l, y, w, h); x.fillStyle = col; x.fillRect(l + 8, y + 8, w - 16, h - 16);
}
function badge(x, cx, cy, r, t, f, text, lang, col, sty) {
  const k = back(ph(t, 0, 7), 2.6); if (t < 0) return;
  x.save(); x.translate(cx, cy); x.scale(k, k); x.rotate(-.12 + .05 * Math.sin(f * .7));
  const spikes = (R, c, dx, dy) => { x.fillStyle = c; x.beginPath(); for (let i = 0; i < 32; i++) { const a = i * TAU / 32, q = i % 2 ? .76 : 1 + .1 * rnd(i); x.lineTo(dx + Math.cos(a) * R * q * 1.28, dy + Math.sin(a) * R * q * .8); } x.fill(); };
  spikes(r, 'rgba(40,5,0,.45)', 12, 18); spikes(r, '#3a0a04', 0, 0); spikes(r * .95, WHT, 0, 0); spikes(r * .86, col, 0, 0);
  const cs = [...text], size = Math.min(210, r * 2.55 / cs.length);
  row(x, cs, 0, 0, size, lang, STY[sty], 0); x.restore();
}
function clock(x, f) {                              // tape clock: 7-segment digits drawn as shapes
  const SEG = ['abcdef', 'bc', 'abged', 'abgcd', 'fgbc', 'afgcd', 'afgedc', 'abc', 'abcdefg', 'abcdfg'], s = 20 * 3600 + 59 * 60 + 47 + Math.floor(f / 30);
  const str = [s / 3600, s / 60 % 60, s % 60].map(v => String(Math.floor(v)).padStart(2, '0')).join(':');
  const w = 21, h = 42, g = 16; const px = 988 - (6 * (w + g) + 2 * 18 - g);
  x.fillStyle = '#140600'; x.fillRect(px - 16, 1386, 1004 - px + 16, 66);      // solid plate and pale amber: the tape look smears colour, so contrast must come from brightness
  { let a = px; const y = 1398; x.lineCap = 'round'; x.strokeStyle = '#ffd464'; x.lineWidth = 8; x.beginPath();
    for (const c of str) {
      if (c === ':') { x.moveTo(a + 2, y + 12); x.lineTo(a + 2, y + 13); x.moveTo(a + 2, y + 30); x.lineTo(a + 2, y + 31); a += 18; continue; }
      const P = { a: [0, 0, w, 0], b: [w, 0, w, h / 2], c: [w, h / 2, w, h], d: [0, h, w, h], e: [0, h / 2, 0, h], f: [0, 0, 0, h / 2], g: [0, h / 2, w, h / 2] };
      for (const q of SEG[c]) { const p = P[q]; x.moveTo(a + p[0], y + p[1]); x.lineTo(a + p[2], y + p[3]); } a += w + g;
    } x.stroke(); }
}

// ---------- type ----------
const sprites = new Map();
function glyph(ch, size, lang, sty, fill, part) {   // part 0: extrusion + outer outline, 1: inner outline, 2: fill. Cached at 1.6x so fly-ins stay clean
  const key = [ch, Math.round(size), lang, part, part === 2 ? fill : sty.in + sty.out + sty.ext].join(); if (sprites.has(key)) return sprites.get(key);
  const q = 1.6, s = size * q, pad = s * .38, c = canvas(s * 1.5 + pad * 2, s * 1.2 + pad * 2), x = c.getContext('2d');
  x.lang = lang; x.font = `900 ${s}px ${FONT[lang]}`; x.textAlign = 'center'; x.textBaseline = 'alphabetic'; x.lineJoin = 'round';
  const m = x.measureText('国'), ref = lang === 'en' ? x.measureText('H') : lang === 'ko' ? x.measureText('빨') : m;
  const cx = c.width / 2, cy = c.height / 2 + (ref.actualBoundingBoxAscent - ref.actualBoundingBoxDescent) / 2, k = lang === 'en' ? .8 : 1, D = s * .085;
  const st = (w, col, d) => { x.strokeStyle = col; x.lineWidth = w; x.strokeText(ch, cx + d * .7, cy + d); };
  if (part === 0) { for (let d = D; d >= 0; d -= 2) st(s * .25 * k, sty.ext, d); st(s * .25 * k, sty.ext, 0); st(s * .205 * k, sty.out, 0); }
  if (part === 1) st(s * .135 * k, sty.in, 0);
  if (part === 2) { x.fillStyle = fill; x.fillText(ch, cx, cy); if (lang === 'ja') { x.globalCompositeOperation = 'destination-out'; st(s * .028, '#000', 0); } }      // open the thin counters (冒, 働) so they survive the 360 px tape pass. Only for Dela: fonts with overlapping contours (Noto variable) would show lines inside strokes
  const o = { c, q }; sprites.set(key, o); return o;
}
const NARROW = /[！!。、,.?？']/;
const meas = canvas(8, 8).getContext('2d');
function advances(cs, size, lang) {                 // real advances for ko/en; Japanese and Chinese are full width with tight punctuation
  meas.font = `900 ${size}px ${FONT[lang]}`;
  return cs.map(c => c === ' ' ? size * .3 : lang === 'ja' || lang === 'zh-Hant' ? size * (NARROW.test(c) ? .56 : 1.02) : meas.measureText(c).width + size * (lang === 'en' ? .045 : .02));
}
function row(x, cs, cx, cy, size, lang, sty, f, pose) {
  const adv = advances(cs, size, lang); let px = cx - adv.reduce((a, b) => a + b, 0) / 2;
  const slots = cs.map((c, i) => { const s = [px + adv[i] / 2, cy]; px += adv[i]; return s; });
  // punctuation sits at the left or right of its full-width box: shift it back into the tight slot
  const put = (i, [X, Y, sc, rot, al], parts = [0, 1, 2]) => { if (cs[i] === ' ' || al <= 0) return; const fill = sty.fills[(Math.floor(f / 10) + i) % sty.fills.length];
    x.save(); x.globalAlpha *= al; x.translate(X, Y); x.rotate(rot); x.scale(sc / 1.6, sc / 1.6);
    const dx = lang === 'ja' && /[、。]/.test(cs[i]) ? size * .14 * 1.6 : 0;
    for (const p of parts) { const g = glyph(cs[i], size, lang, sty, fill, p); x.drawImage(g.c, -g.c.width / 2 + dx, -g.c.height / 2); } x.restore(); };
  if (!pose) pose = (i, s) => Object.assign([s[0], s[1], 1, 0, 1], { still: true });
  // echoes go behind everything; landed characters share one merged outline so none cuts into a neighbour's strokes; flying ones go on top
  slots.forEach((s, i) => { for (let e = 5; e >= 1; e--) { const p = pose(i, s, -e * .8); if (p && !p.still) put(i, [p[0], p[1], p[2], p[3], p[4] * .5 * (1 - e / 6.5)], [1, 2]); } });
  const now = slots.map((s, i) => pose(i, s, 0));
  for (const p of [0, 1, 2]) now.forEach((q, i) => q?.still && put(i, q, [p]));
  now.forEach((q, i) => q && !q.still && put(i, q));
  return slots;
}
// entry styles: t = frames since this character started, STAG = frames until the next one starts, LAND = frames to settle
const SLAM = [4.2, 3.3, 2.4, 1.7, 1.3, 1.07, 1];    // measured on the reference (docs/style-bible.md); the first value is the half-visible fade-in frame
const STAG = { zoom: 3, drop: 1.6, slide: 2.2, spin: 1.6 }, LAND = { zoom: 6, drop: 8, slide: 7, spin: 9 };
const slam = t => { const i = clamp(Math.floor(t), 0, 6); return lerp(SLAM[i], SLAM[Math.min(6, i + 1)], clamp(t - i)); };
const FLY = {
  zoom: (t, s, i) => { const k = slam(t), u = 1 - (k - 1) / 3.2; return [lerp(540 + (s[0] - 540) * .55 + (i % 2 ? 120 : -120), s[0], u), lerp(s[1] - 40 + (i % 2 ? 150 : 40), s[1], u), k, lerp(i % 2 ? .22 : -.2, 0, u)]; },
  drop: (t, s, i) => { const u = out3(ph(t, 0, 8)); return [lerp(s[0] + 160, s[0], u), lerp(s[1] - 480, s[1], u), lerp(1.7, 1, u), lerp(.6, 0, u)]; },
  slide: (t, s, i) => { const u = out3(ph(t, 0, 7)); return [lerp(s[0] + 900, s[0], u), s[1], 1 + .3 * (1 - u), lerp(.12, 0, u)]; },
  spin: (t, s, i) => { const u = out3(ph(t, 0, 9)); return [lerp(540, s[0], u), lerp(s[1] + 420, s[1], u), lerp(2.6, 1, u), lerp(-3.4, 0, u)]; },
};
function headline(x, cs, cy, size, lang, sty, f, t0, stag, fly, maxW = 920) {
  const w = advances(cs, 100, lang).reduce((a, b) => a + b, 0) / 100; size = Math.min(size, maxW / (w + .25));
  const slots = row(x, cs, 540, cy, size, lang, STY[sty], f, (i, s, e) => {
    const t = f + e - t0 - i * stag; if (t < 0) return null;
    const p = FLY[fly](t, s, i), r = [...p, t < 1 ? .45 : 1]; r.still = t >= LAND[fly]; return r;
  });
  cs.forEach((c, i) => burst(x, f - t0 - i * stag - LAND[fly], slots[i][0], slots[i][1], i * 31 + Math.round(t0), .7));
}
const split = t => t.split(/(?<=、)|\s+/).filter(Boolean).map(s => [...s]);      // break after a Japanese comma or at a space
const stagger = (n, room, fly) => Math.min(STAG[fly], room / n);

// two stacked headline rows (or one) centred in [y0, y1]
function stack(x, line, f, y0, y1, sty, fly, size = 190) {
  const rows = split(line.text), n = rows.length, hgt = (y1 - y0) / n, total = rows.flat().length, st = stagger(total, (line.end - line.start) * .62, fly); let k = 0;
  rows.forEach((cs, i) => { headline(x, cs, y0 + hgt * (i + .5), Math.min(size, hgt * .84), line.lang, sty, f, line.start - T0 + k * st, st, fly); k += cs.length; });
}
let T0 = 0;                                         // start of the shot being drawn; f inside shots is shot-local

// ---------- counter ----------
function counter(x, f, target, y) {
  const n = target.length, tw = Math.min(118, 920 / n - 6), th = tw * 1.45, gap = 6, x0 = 540 - (n * (tw + gap) - gap) / 2, F = c => { x.font = `900 ${tw * 1.02}px Archivo`; x.textAlign = 'center'; x.textBaseline = 'middle'; };
  [...target].forEach((c, i) => {
    const lock = 11 + i * 2.4, done = f >= lock, a = x0 + i * (tw + gap), step = Math.floor(f / 2);
    const now = done || !/\d/.test(c) ? c : String((step * 7 + i * 3) % 10), prev = done || !/\d/.test(c) ? c : String(((step - 1) * 7 + i * 3 + 70) % 10), hop = done ? -30 * Math.sin(ph(f, lock, lock + 7) * PI) : 0;
    x.save(); x.translate(a, y + hop); x.fillStyle = 'rgba(50,0,0,.5)'; x.fillRect(8, 12, tw, th);
    x.fillStyle = YEL; x.beginPath(); x.roundRect(-5, -5, tw + 10, th + 10, 12); x.fill(); x.fillStyle = '#141a4f'; x.beginPath(); x.roundRect(2, 2, tw - 4, th - 4, 8); x.fill();
    const face = (ch, y0, y1, sy) => { x.save(); x.beginPath(); x.rect(2, y0, tw - 4, y1 - y0); x.clip(); x.translate(tw / 2, th / 2); x.scale(1, sy); F(); x.fillStyle = done ? YEL : '#fff'; x.fillText(ch, 0, 6); x.restore(); };
    const flip = !done && f % 2 === 0; face(now, 0, th / 2, 1); face(flip ? prev : now, th / 2, th, 1); if (flip) face(prev, th * .18, th / 2, .6);
    x.fillStyle = 'rgba(0,0,0,.65)'; x.fillRect(2, th / 2 - 2, tw - 4, 5); x.restore();
    burst(x, f - lock, a + tw / 2, y + th / 2, i * 17 + 5, .6);
  });
}

// ---------- shots (f is shot-local) ----------
const DRAW = {
  s1(x, f, [l]) {
    const word = split(l.text)[0].filter(c => !NARROW.test(c)), t = f - 30;      // wallpaper of the first word, as the reference does
    if (t >= 0) { const cols = ['ice', 'gold', 'green', 'red']; for (let r = 0; r < 12; r++) { if (t < r * .5) continue; for (let c = -1; c < 4; c++) { const px = c * 400 + (r % 2 ? 200 : 0) + (r % 2 ? 1 : -1) * t * 5; x.globalAlpha = .85; row(x, word, px, 90 + r * 160, 66, l.lang, { ...STY[cols[r % 4]] }, 0); } } x.globalAlpha = 1; }
    floor(x, 's1', SHOTS.s1.hero); beams(x, f); hero(x, 's1', f); stack(x, l, f, 250, 740, 'fire', 'zoom', 225);
  },
  s2(x, f, [l, k]) {
    const t = SHOTS.s2.hero; floor(x, 's2', t); hero(x, 's2', f); stack(x, l, f, 300, 560, 'ice', 'spin');
    if (k) badge(x, 745, 745, 215, f - (k.start - T0), f, k.text, k.lang, YEL, 'burst');
  },
  s3(x, f, [l]) {
    const t = SHOTS.s3.hero, rows = split(l.text), a = rows[0], b = rows.slice(1).flat(), st = stagger(a.length + b.length, 26, 'zoom'), t1 = a.length * st + 3;
    floor(x, 's3', t); hero(x, 's3', f); headline(x, a, 400, 240, l.lang, 'fire', f, 0, st, 'zoom');
    if (b.length) { ribbon(x, 1198, 860, 160, RED, '#7d0a0a', f - t1 + 3); headline(x, b, 1276, 150, l.lang, 'cool', f, t1, st, 'zoom', 780); }
    [[230, 640, 90, 0], [870, 700, 110, 8], [820, 1040, 70, 15], [200, 980, 80, 12]].forEach(([a, b, r, p]) => f > 14 && sparkle(x, a, b, r, f, p));
  },
  s4(x, f, [l]) {
    hero(x, 's4', f); stack(x, l, f, 270, 610, 'fire', 'drop', 270);
    [[250, 760, 100, 0], [850, 830, 120, 9], [790, 700, 70, 15]].forEach(([a, b, r, p]) => f > 24 && sparkle(x, a, b, r, f, p));
  },
  s5(x, f, [l, k]) {
    speedLines(x, f, 960); const q = Math.exp(-(f % 13) / 3) * 9; x.save(); x.translate(q * Math.sin(f * 2.1), q * Math.cos(f * 1.7)); hero(x, 's5', f); x.restore();
    if (f + T0 < l.end) stack(x, l, f, 260, 560, 'red', 'slide', 235);
    if (k) badge(x, 540, 335, 255, f - (k.start - T0), f, k.text, k.lang, YEL, 'burst');
  },
  s6(x, f, [l]) {
    floor(x, 's6', SHOTS.s6.hero); hero(x, 's6', f);
    const num = (l.sub.match(/[\d,]+%/) || ['1,000,000%'])[0].replace(/,/g, '');
    const rows = split(l.text); headline(x, rows[0], 330, 130, l.lang, 'cool', f, 0, STAG.drop, 'drop'); if (rows[1]) headline(x, rows.slice(1).flat(), 485, 180, l.lang, 'fire', f, 6, 2.8, 'zoom');
    counter(x, f, num, 600); if (f > 32) confetti(x, f, 60, 40);
  },
  s7(x, f, [l]) { hero(x, 's7', f); ribbon(x, 330, 960, 215, '#1a49c4', '#0a1f66', f + 1); headline(x, [...l.text], 435, 200, l.lang, 'gold', f, 2, 3, 'zoom', 900); sparkle(x, 840, 700, 90, f, 3); sparkle(x, 230, 1230, 80, f, 13); },
  s8(x, f, ls) {
    const jp = ls.find(l => l.lang === 'ja'), t = [1, 0, -155];
    confetti(x, f, 60, 900); beams(x, f); floor(x, 's8', t); hero(x, 's8', f, t); confetti(x, f, 50, 300);
    stack(x, jp, f, 240, 525, 'fire', 'zoom', 185);
  },
};

function shot(x, s, f) {                            // f is shot-local
  T0 = L.start[s]; x.save(); sunburst(x, s, f + T0); DRAW[s](x, f, linesOf(s)); if (s !== 's1') bulbs(x, f + T0); x.restore();
}

// ---------- transitions: play over the first frames of the incoming shot, as in the reference ----------
let bufA;
const TR = {
  iris: [7, (x, t, old, now) => { now(x); const o = bufA.getContext('2d'); old(o); const r = 1180 * (t / 7) ** 1.25 + 40; o.globalCompositeOperation = 'destination-out'; o.beginPath(); o.arc(540, 940, r, 0, TAU); o.fill(); o.globalCompositeOperation = 'source-over'; x.drawImage(bufA, 0, 0); x.strokeStyle = WHT; x.lineWidth = 16; x.beginPath(); x.arc(540, 940, r, 0, TAU); x.stroke(); }],
  blinds: [7, (x, t, old, now) => { now(x); const o = bufA.getContext('2d'); old(o); const n = 16, h = H / n; for (let i = 0; i < n; i++) o.clearRect(0, i * h, W, h * (t + 1) / 8); x.drawImage(bufA, 0, 0); }],
  spin: [7, (x, t, old, now) => { now(x); old(bufA.getContext('2d')); const u = (t + .6) / 7, k = 1 - .94 * u; x.save(); x.translate(540, 960); x.rotate(u * 5.6); x.scale(k, k * (1 - .25 * Math.sin(u * PI))); x.shadowColor = 'rgba(0,0,0,.5)'; x.shadowBlur = 40; x.drawImage(bufA, -540, -960); x.restore(); }],
  mosaic: [5, (x, t, old, now) => { now(x); const o = bufA.getContext('2d'); old(o); const c = 120; for (let j = 0; j < 16; j++) for (let i = 0; i < 9; i++) if (rnd(i * 91 + j * 17 + 3) * 5 < t + .6) o.clearRect(i * c, j * c, c, c); x.drawImage(bufA, 0, 0); }],
};
const INTO = { s3: 'iris', s4: 'blinds', s5: 'spin', s7: 'mosaic', s8: 'iris' };      // the rest are hard cuts

function subs(x, f, captions) {                               // transparent layer with the lighter tape look: subtitles and the parody notice
  const on = LINES.filter(l => l.lang !== 'en' && f >= l.start && f < l.end).sort((a, b) => b.voice - a.voice);
  const put = (t, y, size, col, cx = 540) => { x.font = `700 ${size}px Barlow`; x.textAlign = 'center'; x.textBaseline = 'alphabetic'; x.lineJoin = 'round'; x.strokeStyle = '#0a0a0a'; x.lineWidth = 13; x.strokeText(t, cx + 2, y + 3); x.fillStyle = col; x.fillText(t, cx, y); };
  const shown = on.filter(l => captions && l.caption !== false), voiced = shown.filter(l => l.voice), quiet = shown.filter(l => !l.voice);
  if (voiced[0]) put(voiced.at(-1).sub, 1580, 58, '#fff8d8');
  const note = on.find(l => l.id === 'l9');
  if (quiet[0]) put(quiet[0].sub, 1522, 44, '#ffe04a');
  if (note) { const h = 78, y = 1307; x.lang = note.lang; x.font = '900 54px Dela'; const w = x.measureText(note.text).width + 56; x.save(); x.translate(540, y + h / 2); x.scale(back(ph(f - note.start, 4, 10)), 1);
    x.fillStyle = '#1c0600'; x.fillRect(-w / 2 - 7, -h / 2 - 7, w + 14, h + 14); x.fillStyle = YEL; x.fillRect(-w / 2, -h / 2, w, h); x.fillStyle = '#120500'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(note.text, 0, 3); x.restore(); }
}

const shotAt = f => order.findLast(s => f >= L.start[s]);
window.Comp = {
  W, H,
  async init(data) {
    L = data; LINES = data.lines; SEQ = data.seq; L.start = {};
    order = [...new Set(LINES.map(l => l.shot))]; for (const s of order) L.start[s] = Math.min(...linesOf(s).map(l => l.start));
    sil = canvas(W, H); layer = canvas(W, H); bufA = canvas(W, H);
    await Promise.all(['Dela', 'TC', 'KR', 'Archivo', 'Anton', 'Barlow'].map(n => document.fonts.load(`${n === 'Barlow' ? 700 : 900} 40px ${n}`, 'あ國빨A').then(r => { if (!r.length) throw Error('font missing: ' + n); })));
  },
  // draw frame f; which = 'main' | 'subs' | 'nocaps' (parody notice only)
  async draw(x, f, which = 'main') {
    x.setTransform(1, 0, 0, 1, 0, 0); x.globalAlpha = 1; x.clearRect(0, 0, W, H);
    if (which !== 'main') return subs(x, f, which === 'subs');
    const s = shotAt(f), t = f - L.start[s], p = order[order.indexOf(s) - 1], tr = INTO[s] && TR[INTO[s]];
    await loadImg(s, t);
    if (tr && t < tr[0]) { const pf = f - L.start[p]; await loadImg(p, pf); tr[1](x, t, o => { o.setTransform(1, 0, 0, 1, 0, 0); o.clearRect(0, 0, W, H); shot(o, p, pf); }, o => shot(o, s, t)); if (t < 2) { x.fillStyle = `rgba(255,251,240,${[.42, .24][t]})`; x.fillRect(0, 0, W, H); } }      // white pop
    else shot(x, s, t);
    clock(x, f);
  },
};
})();
