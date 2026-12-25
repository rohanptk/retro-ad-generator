// Six echo-trail variations, one per 60-frame shot. A trail is the word drawn at earlier moments: far copies first, faded and hue-shifted, the crisp word last.
window.SCENES = (K, V) => {
const { W, H, PI, TAU, ph, back, lerp } = K, { C, lay, type, poly } = V;
const SHOTS = Object.fromEntries([1, 2, 3, 4, 5, 6].map(i => ['s' + i, { pal: 'none', hero: [1, 0, 0] }]));
const bg = (x, a, b) => { const g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, a); g.addColorStop(1, b); x.fillStyle = g; x.fillRect(-60, -60, W + 120, H + 120); };
const rays = (x, f, cy, col) => { for (let i = 0; i < 12; i++) { const a = i * TAU / 12 + f * .006; poly(x, col, [[540, cy], [540 + Math.cos(a) * 2200, cy + Math.sin(a) * 2200], [540 + Math.cos(a + .24) * 2200, cy + Math.sin(a + .24) * 2200]]); } };
const RAIN = ['#ffd93d', '#ff9a3d', '#f26a5a', '#c98bb0', '#8fb3c9', '#7cc4a0', '#c9d36a'];
function echo(x, n, at, sty, col, a0 = .75, step = 1) {     // at(e): the actors e copies ago
  for (let e = n; e >= 1; e--) { x.save(); x.globalAlpha = a0 * (1 - (e - 1) / n) ** 1.1; const c = col(e); type(x, at(e * step), typeof c === 'string' ? { fill: c, line: null } : c); x.restore(); }
  type(x, at(0), sty);
}
const DRAW = {
  s1(x, f, [l]) {                                   // 1 classic: slams down, stack stays hanging above
    bg(x, '#d9241c', '#f7941d'); rays(x, f, 1250, 'rgba(255,190,60,.35)');
    const k = back(ph(f, 0, 10), 1.2), base = lay(x, l.text, 540, 1250, 330, 940);
    const y = lerp(-1100, 0, k), gap = lerp(20, 96, ph(f, 4, 16)) + 5 * Math.sin(f * .15);
    const at = e => base.map(a => ({ ...a, y: a.y + y - e * gap }));
    echo(x, 11, at, { fill: C.PAPER, line: '#d9241c', shade: '#7d1712' }, e => ({ fill: RAIN[(e + Math.floor(f / 5)) % 7], line: 'rgba(217,60,30,.5)' })); at(0).forEach((a, i) => type(x, [a], { fill: ["#fffdf2", "#ffd93d", "#ff8a1f", "#fffdf2"][i], line: null }));
  },
  s2(x, f, [l]) {                                   // 2 crash tunnel: one syllable per zoom, copies rush at the viewer
    bg(x, '#1a1030', '#43123a'); const i = Math.min(2, Math.floor(f / 15)), t = f - i * 15, z = 1 + .035 * t;
    const k = [1.9, 1.35, 1.08, .96][t] ?? 1, at = e => [{ c: l.text[i], x: 540, y: 880, z: 640, sx: k * z * (1 - e * .085), sy: k * z * (1 - e * .085), r: e * .035 * (i % 2 ? -1 : 1) }];
    for (let e = 10; e >= 1; e--) { const p = .22 * ((f * .25) % 1); x.save(); x.globalAlpha = .25 + .07 * (10 - e); const q = at(-e + p)[0]; type(x, [{ ...q, sx: q.sx * (1 + e * .12), sy: q.sy * (1 + e * .12) }], { fill: 'rgba(0,0,0,0)', line: null }); x.strokeStyle = e % 2 ? '#ff3d5a' : '#5a7dff'; x.lineWidth = 9; x.font = '900 640px title-ko'; x.textAlign = 'center'; x.translate(q.x, q.y); x.rotate(q.r); x.scale(q.sx * (1 + e * .12), q.sy * (1 + e * .12)); x.strokeText(q.c, 0, 230); x.restore(); }
    type(x, at(0), { fill: C.PAPER, line: '#e0253c', shade: '#2a0712' });
  },
  s3(x, f, [l]) {                                   // 3 weeping: copies run down like wet paint, each syllable at its own speed
    bg(x, '#1b2a55', '#3b5590'); const base = lay(x, l.text, 540, 640, 260, 920);
    const at = e => base.map((a, i) => { const d = Math.max(0, f - 4 - i * 4) * (1 + .5 * Math.sin(i * 2.3)); return { ...a, x: a.x + Math.sin(e * .7 + i + f * .08) * e * 1.6, y: a.y + e * Math.min(64, d * 1.9), sy: 1 + e * .05, sx: 1 - e * .03 }; });
    echo(x, 13, at, { fill: '#f2f8ff', line: '#2d63b8', shade: '#0e1b3d' }, e => ['#bfe0ff', '#8fc3f5', '#6aa6ea', '#5b86d6'][e % 4], .7);
  },
  s4(x, f, [l]) {                                   // 4 neon swing: swaggers side to side, afterimages lag behind
    bg(x, '#12060d', '#3a0914'); const at = e => { const u = f - e * 1.5, s = Math.sin(u * .15) * ph(u, 0, 12); return [...lay(x, l.text.slice(0, 2), 540, 730, 380), ...lay(x, l.text.slice(3), 540, 1130, 380)].map(a => { const X = a.x - 540, Y = a.y - 1500, r = s * .26; return { ...a, x: 540 + X * Math.cos(r) - Y * Math.sin(r), y: 1500 + X * Math.sin(r) + Y * Math.cos(r), r }; }); };
    echo(x, 12, at, { fill: '#fff0e6', line: '#ff2338', shade: '#5a0714' }, e => ({ fill: 'rgba(0,0,0,0)', line: ['#ff2338', '#ff5a2a', '#c2185b'][e % 3] }), .42);
  },
  s5(x, f, [l]) {                                   // 5 noodle snake: copies pile into ribbons that wriggle back and down
    bg(x, '#f7a21b', '#ffd93d'); const base = lay(x, l.text, 540, 620, 270, 900);
    const at = e => base.map((a, i) => ({ ...a, x: a.x + Math.sin(e * .3 - f * .2 + i * .25) * Math.min(95, e * 11), y: a.y + e * 27 * ph(f, 2, 14), r: Math.cos(e * .3 - f * .2) * .12 * Math.min(1, e / 5), sx: 1 - e * .012, sy: 1 - e * .012 }));
    echo(x, 30, at, { fill: C.PAPER, line: C.TOMATO, shade: C.DEEP }, e => e % 3 === 0 ? '#b0602c' : e % 3 === 1 ? '#1c0f0c' : '#4a2415', 1);
  },
  s6(x, f, [l]) {                                   // 6 shatter ring: copies orbit the word, then snap in on the hit
    bg(x, '#2a1140', '#a3123a'); const base = lay(x, l.text, 540, 880, 460, 900), R = f < 22 ? lerp(430, 0, ph(f, 8, 22) ** 3) : 70 * back(ph(f, 22, 32), 3), n = 10;
    for (let e = 0; e < n; e++) { const a = e * TAU / n + f * .07; x.save(); x.globalAlpha = .5; type(x, base.map(q => ({ ...q, x: q.x + Math.cos(a) * R, y: q.y + Math.sin(a) * R * 1.4 })), { fill: RAIN[e % 7], line: null }); x.restore(); }
    if (f >= 22) { const k = [1.5, 1.2, .95][f - 22] ?? 1; type(x, base.map(q => ({ ...q, sx: k, sy: k })), { fill: C.LEMON, line: '#2a1140', shade: '#12061e' }); }
  },
};
for (const s in DRAW) { const d = DRAW[s]; DRAW[s] = (x, f, ls) => { x.save(); d(x, f, ls); x.restore(); x.fillStyle = '#fff'; x.font = '700 84px Barlow'; x.textAlign = 'left'; x.textBaseline = 'alphabetic'; x.fillText(s[1], 90, 1690); }; }
return { SHOTS, DRAW };
};
