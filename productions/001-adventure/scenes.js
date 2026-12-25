// Ad 001 in the shared-kit form. The delivered video was made with comp/; this copy proves the kit draws the same picture.
window.SCENES = (K, V) => {
const { split, NARROW, STAG, row, floor, hero, stack, stagger, headline, ribbon, sparkle, badge, speedLines, counter, confetti } = K, { STY } = V, { ACC, MAIN } = V.c;
// hero: [scale, dx, dy] of the 3D layer about the frame centre. ground: y of its feet in the source render. cy: background centre.
const SHOTS = {
  s1: { pal: 'alarm', frame: false, cy: 1010, hero: [.84, 0, 15], ground: 1375, floor: 'shadow' },
  s2: { pal: 'blue', cy: 1010, hero: [.84, 0, 0], ground: 1360, floor: 'podium' },
  s3: { pal: 'orange', into: 'iris', cy: 980, hero: [.88, 0, -45], ground: 1325, floor: 'podium' },
  s4: { pal: 'green', into: 'blinds', cy: 960, hero: [.86, 0, 10] },
  s5: { pal: 'yellow', into: 'spin', cy: 990, hero: [1, 0, 0], line: 4 },
  s6: { pal: 'red', cy: 1000, hero: [.84, 0, 45], ground: 1395, floor: 'shadow' },
  s7: { pal: 'sky', into: 'mosaic', cy: 1000, hero: [1.1, 0, -60] },
  s8: { pal: 'finale', into: 'iris', cy: 900, hero: [1, 0, 0], ground: 1366, floor: 'podium' },
};
const DRAW = {
  s1(x, f, [l]) {
    const word = split(l.text, l.lang)[0].filter(c => !NARROW.test(c)), t = f - 30;      // wallpaper of the first word, as the reference does
    if (t >= 0) { const cols = ['ice', 'gold', 'green', 'red']; for (let r = 0; r < 12; r++) { if (t < r * .5) continue; for (let c = -1; c < 4; c++) { const px = c * 400 + (r % 2 ? 200 : 0) + (r % 2 ? 1 : -1) * t * 5; x.globalAlpha = .85; row(x, word, px, 90 + r * 160, 66, l.lang, { ...STY[cols[r % 4]] }, 0); } } x.globalAlpha = 1; }
    floor(x, 's1', SHOTS.s1.hero); V.beams(x, f); hero(x, 's1', f); stack(x, l, f, 250, 740, 'fire', 'zoom', 225);
  },
  s2(x, f, [l, k]) {
    const t = SHOTS.s2.hero; floor(x, 's2', t); hero(x, 's2', f); stack(x, l, f, 300, 560, 'ice', 'spin');
    if (k) badge(x, 745, 745, 215, f - (k.start - K.T0), f, k.text, k.lang, ACC, 'burst');
  },
  s3(x, f, [l]) {
    const t = SHOTS.s3.hero, rows = split(l.text, l.lang), a = rows[0], b = rows.slice(1).flat(), st = stagger(a.length + b.length, 26, 'zoom'), t1 = a.length * st + 3;
    floor(x, 's3', t); hero(x, 's3', f); headline(x, a, 400, 240, l.lang, 'fire', f, 0, st, 'zoom');
    if (b.length) { ribbon(x, 1198, 860, 160, MAIN, '#7d0a0a', f - t1 + 3); headline(x, b, 1276, 150, l.lang, 'cool', f, t1, st, 'zoom', 780); }
    [[230, 640, 90, 0], [870, 700, 110, 8], [820, 1040, 70, 15], [200, 980, 80, 12]].forEach(([a, b, r, p]) => f > 14 && sparkle(x, a, b, r, f, p));
  },
  s4(x, f, [l]) {
    hero(x, 's4', f); stack(x, l, f, 270, 610, 'fire', 'drop', 270);
    [[250, 760, 100, 0], [850, 830, 120, 9], [790, 700, 70, 15]].forEach(([a, b, r, p]) => f > 24 && sparkle(x, a, b, r, f, p));
  },
  s5(x, f, [l, k]) {
    speedLines(x, f, 960); const q = Math.exp(-(f % 13) / 3) * 9; x.save(); x.translate(q * Math.sin(f * 2.1), q * Math.cos(f * 1.7)); hero(x, 's5', f); x.restore();
    if (f + K.T0 < l.end) stack(x, l, f, 260, 560, 'red', 'slide', 235);
    if (k) badge(x, 540, 335, 255, f - (k.start - K.T0), f, k.text, k.lang, ACC, 'burst');
  },
  s6(x, f, [l]) {
    floor(x, 's6', SHOTS.s6.hero); hero(x, 's6', f);
    const num = (l.sub.match(/[\d,]+%/) || ['1,000,000%'])[0].replace(/,/g, '');
    const rows = split(l.text, l.lang); headline(x, rows[0], 330, 130, l.lang, 'cool', f, 0, STAG.drop, 'drop'); if (rows[1]) headline(x, rows.slice(1).flat(), 485, 180, l.lang, 'fire', f, 6, 2.8, 'zoom');
    counter(x, f, num, 600); if (f > 32) confetti(x, f, 60, 40);
  },
  s7(x, f, [l]) { hero(x, 's7', f); ribbon(x, 330, 960, 215, '#1a49c4', '#0a1f66', f + 1); headline(x, [...l.text], 435, 200, l.lang, 'gold', f, 2, 3, 'zoom', 900); sparkle(x, 840, 700, 90, f, 3); sparkle(x, 230, 1230, 80, f, 13); },
  s8(x, f, ls) {
    const jp = ls.find(l => l.screen !== false && !l.note), t = [1, 0, -155];
    confetti(x, f, 60, 900); V.beams(x, f); floor(x, 's8', t); hero(x, 's8', f, t); confetti(x, f, 50, 300);
    stack(x, jp, f, 240, 525, 'fire', 'zoom', 185);
  },
};
return { SHOTS, DRAW };
};
