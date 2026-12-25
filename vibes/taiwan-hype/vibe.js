// Taiwanese hype ad: turning sunburst, chasing bulbs, fat outlined type. Measured from the sample ad (docs/style-bible.md).
window.VIBE = ({ W, H, PI, TAU }) => {
const ACC = '#ffd90f', PAPER = '#fffbe8', MAIN = '#e3121b', CYAN = '#25b9ff', PINK = '#ff5c9a';
const STY = {                                       // fill cycle, inner outline, outer outline, extrusion
  fire:  { fills: [ACC, '#ffa800', PAPER], in: '#a3000c', out: '#fff3c4', ext: '#6d0509' },
  gold:  { fills: [ACC], in: '#c90f14', out: PAPER, ext: '#5c0408' },
  ice:   { fills: [PAPER], in: '#1f3fc4', out: '#bfe6ff', ext: '#0a1a63' },
  cool:  { fills: [PAPER, CYAN, PAPER], in: '#1a36b8', out: PAPER, ext: '#0a1a63' },
  red:   { fills: [MAIN], in: PAPER, out: '#22120c', ext: '#22120c' },
  burst: { fills: ['#b0000f'], in: '#fff', out: '#22120c', ext: '#22120c' },     // darker red: Korean strokes are thin and need the brightness contrast on tape
  green: { fills: ['#19d81f'], in: '#083d12', out: PAPER, ext: '#083d12' },
};
const PAL = {                                       // ray A, ray B, centre glow, edge shade
  alarm: ['#c9101c', '#7d0912', '#ff4a33', '#3a0207'], blue: ['#3f9bea', '#1b52c0', '#8fd6ff', '#0b2670'],
  orange: ['#ffa62b', '#ff7a12', '#ffe066', '#b84300'], green: ['#4fb25a', '#0c7c4b', '#b6f277', '#04402a'],
  yellow: ['#ffc21f', '#a95a14', '#fff08a', '#4a2204'], red: ['#ff5a1e', '#dd0f1a', '#ffc83d', '#7a0409'],
  sky: ['#7fd0f0', '#279fe0', '#f2ffe0', '#0d5fa6'], finale: ['#ff6a1c', '#dc0f16', '#ffd23f', '#7a0409'],
};
const CONF = [ACC, '#25b9ff', '#28c840', PINK, PAPER, '#ff9d1c'];
function background(x, { pal, cy, i: index }, f) {
  const [a, b, glow, edge] = pal, n = 14, rot = f * .0085 * (index % 2 ? -1 : 1);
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
function beams(x, f) {
  x.save(); x.globalCompositeOperation = 'screen';
  [['#9dffc0', .055, .3, 200], ['#ff7bf0', -.047, 1.9, 880], ['#ffe98a', .038, 2.6, 540]].forEach(([c, w, p, ox]) => {
    const a = p + f * w, dx = Math.cos(a) * 2400, dy = Math.sin(a) * 2400, y = 900;
    for (const [lw, al] of [[26, .16], [7, .9]]) { x.strokeStyle = c; x.globalAlpha = al; x.lineWidth = lw; x.beginPath(); x.moveTo(ox - dx, y - dy); x.lineTo(ox + dx, y + dy); x.stroke(); }
  }); x.restore();
}
return { c: { ACC, PAPER, MAIN }, STY, PAL, CONF, background, frame: bulbs, beams };
};
