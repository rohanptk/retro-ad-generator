// Ad 005 v2 "add water, get fire": 3D toys on flat sets. Big words that belong to the story are 3D (blender/shots.py); the announcer's other words are type here.
window.SCENES = (K, V) => {
const { W, H, PI, TAU, clamp, ph, back, lerp, rnd } = K, { C, shape, oval, box, poly, line, at, lay, type, slam, puff } = V;
const SHOTS = Object.fromEntries(['s1', 's2', 's3', 's4', 's5', 's6', 's7'].map(s => [s, { pal: 'none', hero: [1, 0, 0], line: 9 }])); SHOTS.s5.hero = [.97, 0, -45]; SHOTS.s6.into = 'iris';
const by = (ls, id) => ls.find(l => l.id === id), rows = l => l.text.split('\n');
const HIT = { l1: [2, 14, 18, 24, 33, 40], l2: [2, 11, 40, 46, 50], l5: [14, 30] }, FIRE = 31;      // syllable frames, matched to the chosen takes; FIRE as in shots.py
const NIGHT = '#27336b', HOT = '#f7a21b';
const fill = (x, c) => { x.fillStyle = c; x.fillRect(-60, -60, W + 120, H + 120); };
const shake = (f, t, a = 16) => { const k = f < t ? 0 : a * Math.max(0, 1 - (f - t) / 8); return [Math.sin(f * 2.9) * k, Math.cos(f * 3.7) * k]; };
const mix = (a, b, t) => 'rgb(' + [1, 3, 5].map(i => Math.round(lerp(parseInt(a.slice(i, i + 2), 16), parseInt(b.slice(i, i + 2), 16), t))) + ')';
// kitchen set: wall, retro flower tiles, checked table. k: 0 day, 1 night
function room(x, k, f, day = C.SKY) {
  fill(x, mix(day, NIGHT, k)); const tile = mix('#8cc8f0', '#34427f', k), dot = mix(C.LEMON, '#4b5a9c', k);
  for (let r = 0; r < 8; r++) for (let c = 0; c < 6; c++) { const cx = c * 216, cy = r * 180 + 30; box(x, tile, cx - 100, cy - 82, 200, 164, 14); if ((r + c) % 2 === 0) at(x, cx, cy, 1, () => { for (let i = 0; i < 5; i++) { const a = i * TAU / 5; oval(x, mix(C.PAPER, '#5d6cae', k), Math.cos(a) * 26, Math.sin(a) * 26, 19); } oval(x, dot, 0, 0, 15); }); }
  x.fillStyle = mix(C.PAPER, '#8d95c4', k); x.fillRect(-60, 1330, W + 120, 660); x.save(); x.beginPath(); x.rect(-60, 1330, W + 120, 660); x.clip();
  for (let r = 0; r < 5; r++) for (let c = -7; c < 7; c++) if ((r + c) & 1) { const y = q => 1330 + 590 * (q / 5) ** 1.5, X = (q, z) => 540 + q * lerp(120, 330, (z - 1330) / 590), a = y(r), b = y(r + 1); poly(x, mix(C.TOMATO, '#4c3f7d', k), [[X(c, a), a], [X(c + 1, a), a], [X(c + 1, b), b], [X(c, b), b]]); }
  x.restore(); x.fillStyle = 'rgba(40,10,10,.25)'; x.fillRect(-60, 1330, W + 120, 14);
}
// hot set: big flame scallops rising slowly behind the hero. One steady colour, so nothing flashes
function blaze(x, f) {
  fill(x, HOT); for (const [c, y, h, s] of [['#ffc52e', 1000, 340, 1], [C.LEMON, 1330, 300, -1]]) shape(x, c, q => { q.moveTo(-80, 2000); for (let i = 0; i <= 24; i++) { const X = -80 + i * 52, k = i % 4 / 4; q.lineTo(X, y - (i % 4 === 2 ? h * (.75 + .25 * Math.sin(f * .16 * s + i)) : i % 4 ? h * .32 : 0)); } q.lineTo(1200, 2000); q.closePath(); });
}
const zzz = (x, f) => { const s = { fill: '#cfe3ff', line: C.NAVY }; type(x, [0, 1, 2].map(i => { const u = ((f + i * 25) % 75) / 75; return { c: 'z', x: 800 + u * 120 + Math.sin(u * 9) * 18, y: 1010 - u * 330, z: 60 + u * 100, sx: Math.min(1, u * 6, (1 - u) * 5), sy: Math.min(1, u * 6, (1 - u) * 5), r: .15 * Math.sin(u * 7) }; }), s); };
const steam = (x, f, n, h) => { for (let i = 0; i < n; i++) { const u = (f * .03 + i / n) % 1; puff(x, 540 + (rnd(i) - .5) * 620 + Math.sin(u * 5 + i) * 40, 1010 - u * h, 26 + u * 56, .5 * (1 - u)); } };

const DRAW = {
  s1(x, f, ls) {                                      // words tiptoe in
    room(x, 1, f); K.hero(x, 's1', f); zzz(x, f); const h = HIT.l1, [a, b] = rows(by(ls, 'l1'));
    const tip = (q, t, i) => f >= t && { ...q, y: q.y - 34 * Math.abs(Math.sin(ph(f, t, t + 8) * PI)) + 3 * Math.sin(f * .12 + i), sx: Math.min(1, .5 + (f - t) * .2), sy: Math.min(1, .5 + (f - t) * .2), r: (i % 2 ? .05 : -.05) };
    type(x, lay(x, a, 540, 420, 190).map((q, i) => tip(q, h[0] + i * 2, i)), 'cool'); type(x, lay(x, b, 540, 640, 165, 860).map((q, i) => tip(q, h[Math.min(i + 1, 5)], i)), 'cool');
  },
  s2(x, f, ls) {                                      // the hanging 3D word is "water"; the rest of the warning stands round it
    room(x, 1, f); K.hero(x, 's2', f); const h = HIT.l2, sty = { fill: C.LEMON, line: C.INK, shade: '#120c2e' }, sh = q => q && { ...q, x: q.x + Math.sin(f * 2.4 + q.y) * 3, r: q.r + Math.sin(f * 1.9 + q.x) * .02 };
    const [no, rest] = rows(by(ls, 'l2')), verb = rest.slice(2).split(' ');
    type(x, [...no].map((c, i) => sh(slam({ c, x: 165, y: 480 + i * 200, z: 205, sx: 1, sy: 1, r: -.05 }, f, h[i], .2))), sty);
    type(x, [...verb[0]].map((c, i) => sh(slam({ c, x: 905, y: 420 + i * 150, z: 155, sx: 1, sy: 1, r: .04 }, f, h[2 + i], -.2))), sty);
    K.burst(x, f - 31, 540, 600, 3, 1);
    type(x, lay(x, verb[1], 540, 872, 150, 560).map((q, i) => sh(slam(q, f, h[4] + Math.min(i, 2) * 5, -.2))), sty);
  },
  s3(x, f) { room(x, 1, f); K.hero(x, 's3', f); if (f >= 22 && f < 40) { const u = (f - 22) / 18; line(x, `rgba(190,225,255,${1 - u})`, 10 * (1 - u) + 1, q => q.ellipse(540, 935, 60 + u * 320, 16 + u * 70, 0, 0, TAU)); } },
  s4(x, f) {                                          // the set heats up once, exactly when water becomes fire
    x.translate(...shake(f, FIRE, 22)); if (f < FIRE) room(x, 1 - .25 * ph(f, 0, FIRE), f); else { fill(x, HOT); const r = 200 + 1500 * back(ph(f, FIRE, FIRE + 9), .4); room(x, .75, f); x.save(); x.beginPath(); x.arc(540, 620, r, 0, TAU); x.clip(); blaze(x, f); x.restore(); }
    steam(x, f, 9, 520); K.hero(x, 's4', f); [330, 540, 750].forEach((X, i) => K.burst(x, f - FIRE - 1, X, 520, i * 31, 1.3));
  },
  s5(x, f) {                                          // rocket, then the name
    const fly = f < 45; x.translate(...(fly ? [Math.sin(f * 2.9) * (4 + 14 * ph(f, 25, 44)), Math.cos(f * 3.7) * (4 + 14 * ph(f, 25, 44))] : shake(f, [72, 57, 45].find(t => f >= t), 14)));
    if (fly) { fill(x, C.SKY); oval(x, '#ffeaa0', 880, 330, 120); for (let i = 0; i < 9; i++) { const v = 26 + rnd(i) * 26, y = (rnd(i + 9) * 2300 + f * v) % 2300 - 200, s = .7 + rnd(i + 3) * .9; at(x, rnd(i + 20) * W, y, s, () => { x.fillStyle = 'rgba(255,250,238,.95)'; for (const [a, b, r] of [[-90, 10, 48], [-26, -28, 64], [46, -12, 54], [104, 14, 40]]) { x.beginPath(); x.arc(a, b, r, 0, TAU); x.fill(); } x.fillRect(-110, 10, 230, 46); }); } for (let i = 0; i < 12; i++) box(x, 'rgba(255,255,255,.55)', rnd(i + 40) * W, (rnd(i + 60) * 2200 + f * 90) % 2200 - 200, 7, 180, 4); }
    else blaze(x, f);
    K.hero(x, 's5', f, fly ? [1, 0, 0] : undefined); if (!fly) { [[45, 540, 480], [57, 290, 900], [72, 790, 900]].forEach(([t, X, Y], i) => K.burst(x, f - t, X, Y, i * 31, 1.4)); K.confetti(x, f, Math.round(26 * ph(f, 72, 84)), 5); K.sparkle(x, 330, 420, 90, f, 4); K.sparkle(x, 860, 780, 80, f, 13); }
  },
  s6(x, f, ls) {                                      // evening returns while it dozes off
    room(x, smooth(ph(f, 6, 46)), f); steam(x, f, Math.round(7 * (1 - ph(f, 10, 40))), 420); K.hero(x, 's6', f); const h = HIT.l5;
    type(x, lay(x, by(ls, 'l5').text.replaceAll('.', ''), 540, 560, 230).map((q, i) => { const u = f - h[Math.min(i, 1)]; return u >= 0 && { ...q, y: q.y - u * .9 + Math.sin(f * .16 + i) * 8, sx: Math.min(1, .4 + u * .12), sy: Math.min(1, .4 + u * .12), r: Math.sin(f * .1 + i) * .08 }; }), 'cool'); if (f > 40) zzz(x, f);
  },
  s7(x, f) {                                          // day snaps back; "water" and "put on" are 3D
    x.translate(...shake(f, f >= 24 ? 24 : 14, 16)); room(x, 1 - ph(f, 1, 6), f, C.LEMON); K.hero(x, 's7', f); K.burst(x, f - 14, 540, 560, 7, 1.3); K.burst(x, f - 26, 540, 850, 47, 1.3); if (f > 28) { K.sparkle(x, 330, 430, 90, f, 3); K.sparkle(x, 800, 860, 80, f, 14); }
  },
};
function smooth(t) { return t * t * (3 - 2 * t); }
return { SHOTS, DRAW };
};
