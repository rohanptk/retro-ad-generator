// Mainland Chinese state-TV factory ad: flat blue title card, typed heavy Song lettering, stiff layout. See guide.md.
window.VIBE = K => {
const { W, H, NARROW } = K, ACC = '#ffd83d', PAPER = '#fff6dc', MAIN = '#c8102e';
const STY = {                                       // fill cycle, inner outline, outer outline, extrusion
  gold:  { fills: [ACC], in: '#b00c1f', out: '#b00c1f', ext: '#4d0610' },
  white: { fills: ['#ffffff'], in: '#0a1f66', out: '#0a1f66', ext: '#04103a' },
  red:   { fills: [MAIN], in: PAPER, out: PAPER, ext: '#5a0713' },
  leaf:  { fills: [PAPER], in: '#1d4a1c', out: '#1d4a1c', ext: '#0e2a10' },
};
const PAL = { blue: ['#1f4fbf', '#0a1f66'], deep: ['#1a3f9f', '#071547'], none: null };
function background(x, { pal }) {
  if (!pal) return;                                 // the shot paints its own scenery
  const g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, pal[0]); g.addColorStop(1, pal[1]); x.fillStyle = g; x.fillRect(0, 0, W, H);
}
function frame(x) { x.strokeStyle = ACC; x.lineWidth = 8; x.strokeRect(38, 38, W - 76, H - 76); x.lineWidth = 3; x.strokeRect(56, 56, W - 112, H - 112); }
// characters appear one by one where they stand. mod(i, slot) may return [x, y, scale, rotation, alpha] to move a landed one
function typed(x, cs, cy, size, lang, sty, f, t0, stag, mod, maxW = 900) {
  size = Math.min(size, maxW / (cs.reduce((a, c) => a + (NARROW.test(c) ? .56 : 1.02), 0) + .25));
  return K.row(x, cs, 540, cy, size, lang, STY[sty], 0, (i, s) => f < t0 + i * stag ? null : Object.assign(mod?.(i, s) || [s[0], s[1], 1, 0, 1], { still: true }));
}
const hei = (x, text, cx, cy, size, col, weight = 900, align = 'center') => { x.lang = 'zh-Hans'; x.font = `${weight} ${size}px hei`; x.textAlign = align; x.textBaseline = 'middle'; x.fillStyle = col; x.fillText(text, cx, cy); };
const load = async () => document.fonts.add(await new FontFace('hei', 'url(/kit/fonts/NotoSansSC-VF.ttf)', { weight: '100 900' }).load());
return { c: { ACC, PAPER, MAIN }, STY, PAL, CONF: [ACC, MAIN, PAPER], background, frame, typed, hei, load, clock: false };
};
