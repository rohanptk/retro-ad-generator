// Ad 005 "Bul-Jja-Jja": the words act out the joke, people and props support them. Words come from lines.json, frames are shot-local.
window.SCENES = (K, V) => {
const { W, H, PI, TAU, clamp, ph, back, out3, lerp, rnd } = K, { C, shape, oval, box, poly, line, at, lay, type, hit, slam, puff, drop, flame, chilli, noodles, pot, lid, bowl, pack, person } = V;
const SHOTS = Object.fromEntries(['s1', 's2', 's3', 's4', 's5', 's6', 's7', 's8'].map(s => [s, { pal: 'none' }])); SHOTS.s2.into = 'iris';
const by = (ls, id) => ls.find(l => l.id === id), rows = l => l.text.split('\n');
// frame on which each syllable lands, matched to the chosen voice takes
const HIT = { l1: [3, 8, 11, 15, 20, 32, 40, 47], l2: [4, 10], l3: [6, 10, 14, 22, 26, 32], l4: [3, 8, 12, 17, 22], l5: [3, 9, 16, 24, 28], l6: [2, 23], l7: [2, 11, 19, 30], l8: [45, 57, 72], l9: [3, 13, 29, 37, 45] };
const fillAll = (x, c) => { x.fillStyle = c; x.fillRect(0, 0, W, H); };
const shake = (f, ts, a = 16) => { const t = ts.findLast(t => f >= t), k = t === undefined ? 0 : a * Math.max(0, 1 - (f - t) / 7); return [Math.sin(f * 2.9) * k, Math.cos(f * 3.7) * k]; };
const cloud = (x, cx, cy, s, a = .95) => at(x, cx, cy, s, () => { x.fillStyle = `rgba(255,250,238,${a})`; for (const [a, b, r] of [[-120, 10, 62], [-40, -36, 84], [56, -18, 72], [130, 18, 52]]) { x.beginPath(); x.arc(a, b, r, 0, TAU); x.fill(); } x.fillRect(-150, 6, 310, 62); });
const bike = (x, cx, cy, s, f) => at(x, cx, cy, s, () => { for (const d of [-78, 78]) { line(x, C.NAVY, 9, q => q.arc(d, 0, 50, 0, TAU)); for (let i = 0; i < 3; i++) line(x, C.NAVY, 3, q => { const a = f * .2 + i * PI / 3; q.moveTo(d - Math.cos(a) * 48, -Math.sin(a) * 48); q.lineTo(d + Math.cos(a) * 48, Math.sin(a) * 48); }); } line(x, C.TOMATO, 12, q => { q.moveTo(-78, 0); q.lineTo(-24, -70); q.lineTo(52, -70); q.lineTo(0, 0); q.lineTo(-78, 0); q.moveTo(0, 0); q.lineTo(-24, -70); q.moveTo(78, 0); q.lineTo(46, -98); q.lineTo(78, -106); }); line(x, C.LEMON, 44, q => { q.moveTo(-20, -112); q.lineTo(8, -182); }); line(x, '#f7c79c', 15, q => { q.moveTo(12, -170); q.lineTo(70, -108); }); line(x, C.NAVY, 24, q => { q.moveTo(-16, -98); q.lineTo(24, -56); q.lineTo(4, -4); }); oval(x, '#f7c79c', 20, -230, 31); shape(x, C.INK, q => { q.arc(18, -238, 34, PI * .85, TAU); q.closePath(); }); });
const steam = (x, f, cx, cy, n, h, sp = 1) => { for (let i = 0; i < n; i++) { const u = (f * .028 * sp + i / n) % 1; puff(x, cx + Math.sin(u * 5 + i * 2) * 60 + (rnd(i) - .5) * 190, cy - u * h, 34 + u * 62, .55 * (1 - u)); } };

const DRAW = {
  s1(x, f, ls) {                                      // syllables burst out of the pot with the steam
    const [top, name] = rows(by(ls, 'l1')), h = HIT.l1; x.translate(...shake(f, h.slice(5)));
    x.fillStyle = C.SKY; x.fillRect(-40, -40, W + 80, H + 80); oval(x, '#ffeaa0', 890, 250, 120); cloud(x, 180 + f * .8, 940, .95); cloud(x, 900 - f * .6, 1010, .8);
    shape(x, '#6fbf7f', q => { q.moveTo(-40, 1160); q.quadraticCurveTo(240, 1010, 560, 1130); q.quadraticCurveTo(840, 1030, 1120, 1130); q.lineTo(1120, 1340); q.lineTo(-40, 1340); });
    x.fillStyle = '#3d86c6'; x.fillRect(-40, 1210, W + 80, 130); for (let i = 0; i < 9; i++) box(x, 'rgba(255,255,255,.55)', (i * 149 + f * 2) % 1200 - 80, 1228 + i % 4 * 27, 90, 8, 4);
    x.fillStyle = C.GREEN; x.fillRect(-40, 1320, W + 80, 660); bike(x, 130 + f * 2.4, 1330, .95, f); bike(x, 800 + f * 2.4, 1322, .85, f);
    poly(x, C.PAPER, [[120, 1500], [960, 1500], [1120, 1980], [-40, 1980]]); for (let i = 0; i < 4; i++) poly(x, 'rgba(217,58,43,.8)', [[190 + i * 210, 1500], [270 + i * 210, 1500], [235 + i * 270, 1980], [115 + i * 270, 1980]]);
    const open = ph(f, 0, 9); steam(x, f, 540, 1300, 9, 760, 1.5); pot(x, 540, 1390, 1.12);
    lid(x, lerp(540, 1010, open), 1340 - 470 * Math.sin(open * PI * .72) - open * 60, 1.12 * lerp(1, .8, open), open * 1.25);
    const out = (a, t, i) => { const u = back(ph(f, t - 3, t + 4), 1.3); return u > .02 && { ...a, x: lerp(540, a.x, u), y: lerp(1330, a.y, u) - Math.sin(clamp(u) * PI) * 120, sx: lerp(.2, 1, u), sy: lerp(.35, 1, u) * (1 + .25 * Math.sin(ph(f, t + 2, t + 9) * PI)), r: (1 - u) * (i % 2 ? 2 : -2) }; };
    type(x, lay(x, top, 540, 390, 205, 860).map((a, i) => out(a, h[Math.min(i, 4)], i)), 'cool');
    type(x, lay(x, name, 540, 745, 380, 900).map((a, i) => { const p = out(a, h[5 + i], i); return p && { ...p, y: p.y + Math.sin(f * .35 + i) * 5 * ph(f, 54, 58) }; }), 'sun');
    h.slice(5).forEach((t, i) => K.burst(x, f - t - 3, 260 + i * 280, 745, i * 31, 1.2));
  },
  s2(x, f, ls) {                                      // a tiny word in a lot of dark
    fillAll(x, '#160a09'); const z = 1 + f * .0022; at(x, 540, 1300, z, () => { noodles(x, -560, 560, -230, 700, 21, f, 78);
      const p = .75 + .25 * Math.sin(f * .28), g = x.createRadialGradient(0, -40, 30, 0, -40, 560); g.addColorStop(0, `rgba(255,90,30,${.85 * p})`); g.addColorStop(1, 'rgba(255,60,20,0)'); x.fillStyle = g; x.fillRect(-600, -640, 1200, 1300); chilli(x, -20, -50, 1.45, -.12); });
    const blink = f > 25 && f < 29; for (const [cx, cy, s] of [[270, 865, 1], [800, 835, .92]]) at(x, cx + Math.sin(f * 2.1 + cx) * 2, cy, s, () => { for (const d of [-54, 54]) { if (blink) line(x, C.PAPER, 9, q => { q.moveTo(d - 38, 0); q.lineTo(d + 38, 0); }); else { oval(x, C.PAPER, d, 0, 42, 48); oval(x, C.INK, d + (540 - cx) * .05, 21, 18); oval(x, '#ff7a3c', d + (540 - cx) * .05 + 4, 27, 6); } } });
    type(x, lay(x, by(ls, 'l2').text, 540, 560, 128).map((a, i) => f >= HIT.l2[Math.min(i, 1)] - 1 && { ...a, x: a.x + Math.sin(f * 2.7 + i * 2) * 4, y: a.y + Math.cos(f * 3.3 + i * 3) * 4, r: Math.sin(f * 2.2 + i) * .035 }), 'ember');
  },
  s3(x, f, ls) {                                      // word and face fill with the same red
    const [a, b] = rows(by(ls, 'l3')), h = HIT.l3, heat = ph(f, 16, 50) ** .9; x.translate(...shake(f, [h[0], h[3]])); fillAll(x, C.GREEN); x.fillRect(-40, -40, W + 80, H + 80); oval(x, '#5db87a', 540, 1230, 520);
    person(x, 540, 1100, 1.35, { kind: 'man', heat, f, eye: heat > .6 ? 'wide' : 'happy', brow: heat > .6 ? 16 : 0, mouth: heat > .4 ? 'grit' : 'open', tilt: Math.sin(f * 2.4) * .03 * heat, arms: [[[-150, 210], [-270, 330], [-140, 345]], [[150, 210], [270, 330], [140, 345]]] }); bowl(x, 540, 1530, 1.15);
    const words = [...lay(x, a, 540, 385, 270, 800).map((q, i) => slam(q, f, h[i], .3)), ...lay(x, b, 540, 700, 300, 900).map((q, i) => slam(q, f, h[Math.min(5, 3 + i)], -.3))].map(q => q && { ...q, x: q.x + Math.sin(f * 2.6 + q.x) * 5 * heat });
    type(x, words, { fill: C.PAPER, line: C.INK, shade: '#143c24' });
    if (heat) { const y = lerp(880, 240, heat); x.save(); x.beginPath(); x.moveTo(-40, 900); for (let i = 0; i <= 20; i++) x.lineTo(-40 + i * 58, y + Math.sin(i * .9 + f * .5) * 13); x.lineTo(W + 40, 900); x.clip(); type(x, words, 'hot', '#f0402c'); x.restore(); }
    for (let i = 0; i < 9; i++) { const t0 = 24 + i * 3, t = f - t0; if (t > 0) drop(x, [150, 930, 330, 760, 540, 215, 865, 440, 660][i] + (i % 2 ? 1 : -1) * t * 2, 480 + rnd(i) * 420 + t * t * .9, 21 + rnd(i + 9) * 12); }
  },
  s4(x, f, ls) {                                      // the words boil like a kettle
    const [a, b] = rows(by(ls, 'l4')), h = HIT.l4, p = ph(f, 20, 48), blow = f >= 40, pop = back(ph(f, 38, 45), 2.4), j = blow ? 9 : 5 * p; fillAll(x, C.LEMON); for (let i = 0; i < 6; i++) box(x, '#ffe77d', i * 200 - 20, 0, 100, H);
    const ear = (d, y, s) => { for (let i = 0; i < 9; i++) { const u = ((f - 36) * .075 + i / 9) % 1; if (f > 36 + i) puff(x, 540 + d * (175 + u * 520), y - u * 170 + Math.sin(i * 3) * 24, (26 + u * 88) * s, .92 * (1 - u ** 2)); } };
    person(x, 540, 1160 - 14 * pop, 1.32, { kind: 'girl', perm: pop * .8, heat: p * .8, f, eye: blow ? 'wide' : 'happy', brow: blow ? 18 : 6, mouth: blow ? 'grit' : 'open', tilt: Math.sin(f * .55) * .07 * (1 - p) + Math.sin(f * 2.7) * .03 * p }); ear(-1, 1160, 1); ear(1, 1160, 1);
    const swell = (q, i) => q && { ...q, x: 540 + (q.x - 540) * (1 + .05 * p) + Math.sin(f * 3.1 + i * 2) * j, y: q.y + Math.cos(f * 2.7 + i * 3) * j, sx: q.sx * (1 + .1 * p + .04 * Math.sin(f * .9 + i)), sy: q.sy * (1 + .2 * p - .04 * Math.sin(f * .9 + i)), r: Math.sin(f * 2.3 + i * 4) * .05 * p };
    type(x, [...lay(x, a, 540, 380, 290, 620).map((q, i) => swell(slam(q, f, h[i]), i)), ...lay(x, b, 540, 710, 285, 830).map((q, i) => swell(slam(q, f, h[Math.min(4, 2 + i)]), i + 3))], 'hot');
    if (blow) for (const [cx, cy, dx, dy] of [[200, 250, -1, -.7], [870, 250, 1, -.7], [90, 830, -1, .3], [990, 830, 1, .3]]) for (let i = 0; i < 5; i++) { const u = ((f - 40) * .1 + i / 5) % 1; if (f - 40 > i * 2 - 1) puff(x, cx + dx * u * 260, cy + dy * u * 260, 20 + u * 58, .95 * (1 - u)); }
  },
  s5(x, f, ls) {                                      // the sentence takes off, its last syllable trailing
    const cs = by(ls, 'l5').text, h = HIT.l5, go = 33, t = Math.max(0, f - go), fall = t * t * 3.2 + t * 14; fillAll(x, C.SKY);
    for (let i = 0; i < 9; i++) cloud(x, rnd(i) * 1000 + 40, (rnd(i + 20) * 1500 + 150 + fall * (.35 + rnd(i + 5) * .4)) % 2300 - 200, .6 + rnd(i + 9) * .6);
    x.fillStyle = C.GREEN; x.fillRect(0, 1500 + fall, W, 600); x.fillStyle = '#5db87a'; x.fillRect(0, 1500 + fall, W, 26);
    const rise = t * t * .55, burn = ph(f, 8, 26), jx = f > 10 && t < 14 ? Math.sin(f * 3) * 6 : 0, my = 1130 - rise * 1.1 + 90 * Math.sin(ph(f, 24, go + 3) * PI);
    for (let i = 0; i < 16; i++) { const a = f - 12 - i * 1.6; if (a > 0) puff(x, 540 + (i % 2 ? 1 : -1) * (60 + a * (7 + rnd(i) * 9)), 1540 + fall * .8 + Math.sin(i) * 30, 40 + a * 2.2, .8 * (1 - ph(a, 10, 34))); }
    if (burn) for (const d of [-1, 1]) flame(x, 540 + d * 70 + jx, my + 560, burn * (1 + (t > 0) * .5), f + d);
    at(x, 540 + jx, my, 1, () => { for (const d of [-1, 1]) { line(x, C.NAVY, 74, q => { q.moveTo(d * 62, 400); q.lineTo(d * 70, 520); }); box(x, C.PAPER, d * 70 - 52, 510, 104, 52, 22); } x.save(); x.beginPath(); x.rect(-500, -400, 1000, 830); x.clip(); person(x, 0, 0, .95, { kind: 'man', heat: 1, f, eye: 'shut', mouth: 'scream', brow: -14, armsBack: true, arms: [[[-150, 210], [-300, 200], [-275, 20]], [[150, 210], [300, 200], [275, 20]]] }); x.restore(); bowl(x, 275, -60, .62); });
    const parts = [cs.slice(0, 4), cs.slice(4)], hs = [h[0], h[1], h[2], h[3], h[4], h[4]]; let n = 0;
    const words = parts.flatMap((r, k) => lay(x, r.trim(), 540, 355 + k * 335, 285, 860).map(a => { const i = n++, q = slam(a, f, hs[i], .3), u = Math.max(0, f - go - 4 - i * 3.2); return q && { ...q, sy: q.sy * (1 + .55 * ph(f, go - 9, go + 8 + i * 2)), sx: q.sx * (1 - .16 * ph(f, go - 9, go + 8)), y: q.y - u * u * 6 + (k ? 60 : 0) * ph(f, go - 9, go + 8), x: q.x + jx }; }));
    words.forEach((q, i) => q && f > go - 6 && flame(x, q.x, q.y + q.z * .36 * q.sy, .85 * ph(f, go - 6, go + 4), f + i)); type(x, words, 'sun');
  },
  s6(x, f, ls) {                                      // nothing moves
    fillAll(x, '#f3e6c8'); box(x, '#d9c49a', 0, 1370, W, 560); box(x, '#c4ab7c', 0, 1370, W, 16);
    x.save(); x.beginPath(); x.rect(0, 0, W, 1480); x.clip(); person(x, 540, 910, 1.0, { kind: 'gran', mouth: 'flat', blink: f > 44 && f < 48 }); x.restore(); oval(x, '#b9a06f', 540, 1580, 440, 52); shape(x, '#3f6f8f', q => { q.moveTo(330, 1430); q.bezierCurveTo(120, 1450, 130, 1580, 260, 1580); q.lineTo(820, 1580); q.bezierCurveTo(950, 1580, 960, 1450, 750, 1430); q.closePath(); }); for (const [a, b] of [[230, 1520], [340, 1545], [420, 1490], [530, 1540], [640, 1500], [740, 1550], [850, 1515]]) { for (let i = 0; i < 5; i++) oval(x, '#f2a0b4', a + Math.cos(i * TAU / 5) * 15, b + Math.sin(i * TAU / 5) * 15, 11); oval(x, C.LEMON, a, b, 8); } box(x, '#9b5c33', 130, 1370, 820, 60, 20); box(x, '#7d4726', 190, 1430, 60, 130); box(x, '#7d4726', 830, 1430, 60, 130);
    bowl(x, 540, lerp(1050, 1228, out3(ph(f, 0, 9))), .78, false); if (f < 12) for (const d of [-1, 1]) oval(x, '#eab98f', 540 + d * 158, lerp(1100, 1275, out3(ph(f, 0, 9))), 42);
    type(x, lay(x, by(ls, 'l6').text.replace('\n', ' '), 540, 480, 118).filter((a, i) => f >= HIT.l6[i < 3 ? 0 : 1]), 'plain');
  },
  s7(x, f, ls) {
    const q = by(ls, 'l7').text.split(' '), h = HIT.l7, n = HIT.l8, name = [...by(ls, 'l8').text], lock = 84;
    if (f < n[0]) {                                   // question from the left, answer from the right
      const u = out3(ph(f, h[2] - 4, h[2] + 1)); fillAll(x, C.SKY); poly(x, C.TOMATO, [[0, lerp(H + 300, 1010, u)], [W, lerp(H + 300, 830, u)], [W, H], [0, H]]); x.translate(...shake(f, [h[0], h[2]], 20));
      const s = (a, t, d, i) => { const k = out3(ph(f, t - 3, t + 3)); return f >= t - 3 && { ...a, x: a.x + d * 1100 * (1 - k), sx: 1 + .4 * (1 - k), r: d * .3 * (1 - k) }; };
      person(x, 540, 1110, 1.25, { kind: 'girl', mouth: f < h[2] ? 'open' : 'smile', eye: 'wide', brow: 12, look: .9, tilt: -.08 }); x.fillStyle = C.TOMATO; if (u) poly(x, C.TOMATO, [[-40, lerp(H + 300, 1017, u)], [W + 40, lerp(H + 300, 823, u)], [W + 40, H + 40], [-40, H + 40]]);
      type(x, lay(x, q[0], 540, 470, 400, 900).map((a, i) => s(a, h[i ? 1 : 0], -1, i)), 'cool'); if (u) person(x, 760, 1530, 1.0, { kind: 'man', mouth: 'open', eye: 'happy', tilt: .08 });
      type(x, lay(x, q[1], 540, 1150, 400, 900).map((a, i) => s(a, h[i ? 3 : 2], 1, i)), { fill: C.LEMON, line: C.DEEP, shade: '#4a0b08' }); return;
    }
    const i = n.findLastIndex(t => f >= t);
    if (f < lock) {                                   // one syllable at a time owns the screen. One background colour and a small slam: changing both flashed 8 times a second
      const t = f - n[i], k = [1.16, 1.08, .97][t] ?? 1; fillAll(x, C.TOMATO); x.fillRect(-40, -40, W + 80, H + 80); x.translate(...shake(f, n, 18));
      for (const a of [180, 540, 900]) at(x, a, 1980, [1.5, -(1.5 + i * .5)], () => flame(x, 0, 0, 1.5, f + a));
      type(x, [{ c: name[i], x: 540, y: 860, z: 800, sx: k * (1 + t * .005), sy: k * (1 + t * .005), r: [0, -.08, .08][i] }], { fill: '#ffb52e', line: C.DEEP, shade: '#4a0b08' }); return;
    }
    const t = f - lock, k = back(ph(t, 0, 7), 1.5); fillAll(x, C.SKY); for (let a = 0; a < 5; a++) cloud(x, 120 + a * 230, 300 + a % 2 * 160, .8); box(x, C.GREEN, 0, 1420, W, 520);
    const hop = Math.abs(Math.sin(f * .3)) * 26; person(x, 128, 930 - hop, .74, { kind: 'girl', eye: 'happy', mouth: 'open', arms: [[[-140, 210], [-240, 60], [-150, -170]]] }); person(x, 952, 904 + hop, .74, { kind: 'man', eye: 'happy', mouth: 'open', arms: [[[140, 210], [240, 60], [150, -170]]] });
    pack(x, 540, 830, lerp(2.4, 1.04, k), name.slice(0, 3).join(''), by(ls, 'p1').text, .03 * Math.sin(f * .3)); person(x, 540, 1375, .6, { kind: 'gran', mouth: 'flat' }); K.confetti(x, f, 34, 7);
  },
  s8(x, f, ls) {                                      // the order: water drops, "put on" shoves up, then it all holds still
    const [ask, order] = rows(by(ls, 'l9')), [w, up] = order.split(' '), h = HIT.l9, land = h[2]; x.translate(...shake(f, [land, h[3]], 24)); fillAll(x, C.LEMON); x.fillRect(-40, -40, W + 80, H + 80); oval(x, C.TOMATO, 540, 1330, 560);
    box(x, '#d9c49a', -40, 1705, W + 80, 260); box(x, '#c4ab7c', -40, 1705, W + 80, 16); for (let i = 0; i < 6; i++) shape(x, i % 2 ? '#5fb4ea' : '#2f7fd6', q => { const a = 118 + i * 40; q.moveTo(a - 17, 1650); q.quadraticCurveTo(a - 12, 1622, a, 1604 - 8 * Math.sin(f * 1.1 + i * 2)); q.quadraticCurveTo(a + 12, 1622, a + 17, 1650); });
    box(x, C.INK, 60, 1640, 316, 18, 9); box(x, C.GREEN, 44, 1654, 348, 66, 14); oval(x, C.PAPER, 340, 1687, 20); line(x, C.INK, 6, q => { q.moveTo(340, 1687); q.lineTo(340, 1672); });
    pot(x, 218, 1450, .68, { water: true, f }); steam(x, f, 200, 1400, 4, 230);
    // she glares at the viewer, points at the pot with one hand and holds up the pack with the other
    const jab = back(ph(f, 1, 7), 2.2) * 26 + 34 * Math.sin(ph(f, land, land + 9) * PI), sk = '#eab98f', dk = '#b87a50', pink = '#e8a5b8', gx = 665, gy = 1190;
    person(x, gx, gy, .98, { kind: 'gran', mouth: f < 20 || (f > land && f < h[4] + 8) ? 'open' : 'flat', brow: -8, blink: f > 66 && f < 70 });
    line(x, pink, 78, q => { q.moveTo(gx + 145, gy + 215); q.quadraticCurveTo(gx + 270, gy + 370, 930, 1440); }); pack(x, 930, 1275, .36, '불짜짜', by(K.linesOf('s7'), 'p1').text, .07);
    oval(x, dk, 930, 1428, 50, 42); oval(x, sk, 930, 1425, 45, 37); for (let i = 0; i < 4; i++) box(x, i % 2 ? '#f0c49c' : sk, 892 + i * 20, 1384, 18, 46, 9);
    x.save(); const hx = 418 - jab * .8, hy = 1290 + jab * .45; line(x, pink, 78, q => { q.moveTo(gx - 145, gy + 215); q.quadraticCurveTo(gx - 210, gy + 300, hx + 66, hy - 28); });
    at(x, hx, hy, .92, () => {                        // side view: long index finger, thumb on top, three fingers folded under
      box(x, '#c97f97', 52, -50, 34, 100, 15); for (const [c, g] of [[dk, 6], [sk, 0]]) { box(x, c, -168 - g, -40 - g, 190 + g * 2, 40 + g * 2, 20 + g); box(x, c, -62 - g, -46 - g, 126 + g * 2, 100 + g * 2, 36 + g); }
      for (let i = 0; i < 3; i++) { box(x, dk, -72 + i * 9, 0 + i * 20, 74, 28, 14); box(x, sk, -67 + i * 9, 3 + i * 20, 66, 21, 11); }
      line(x, dk, 38, q => { q.moveTo(36, -32); q.quadraticCurveTo(2, -66, -36, -62); }); line(x, sk, 27, q => { q.moveTo(36, -32); q.quadraticCurveTo(2, -66, -36, -62); }); box(x, '#fbe3cf', -164, -37, 25, 17, 8);
    }, -.42); x.restore();
    const sq = ph(f, land - 1, land + 2); if (sq < 1) type(x, lay(x, ask, 540, 520, 330, 880).map((a, i) => { const q = slam(a, f, h[Math.min(i, 1)], .2); return q && { ...q, y: q.y + 130 * sq, sy: q.sy * (1 - sq * .9), sx: q.sx * (1 + sq * .3) }; }), 'hot');
    const d = ph(f, land - 6, land), sqz = Math.sin(ph(f, land, land + 7) * PI) * .22, W0 = { c: w, x: 540, y: lerp(-420, 420, d * d), z: 430, sx: 1 + sqz - .2 * (d < 1), sy: 1 - sqz + .3 * (d < 1), r: 0 };
    if (f >= land - 6) { type(x, [W0], 'water'); x.save(); x.beginPath(); const y = 420 + 25; x.moveTo(0, 700); for (let i = 0; i <= 24; i++) x.lineTo(i * 45, y + Math.sin(i * 1.1 + f * .3) * 14); x.lineTo(W, 700); x.clip(); if (d === 1) type(x, [W0], 'water', '#1f6fc0'); x.restore(); }
    for (let i = 0; i < 16; i++) { const t = f - land; if (t >= 0 && t < 26) { const a = -PI * (.08 + .84 * i / 15), v = 24 + rnd(i) * 22; drop(x, 540 + Math.cos(a) * (150 + v * t), 600 + Math.sin(a) * v * t + t * t * 1.7, 17 + rnd(i + 5) * 16, '#3f9be0'); } }
    const u = back(ph(f, h[3] - 5, h[3] + 4), 1.9); if (u > 0) type(x, lay(x, up, 540, 790, 345, 900).map((a, i) => ({ ...a, y: a.y + (1 - u) * 560, sy: lerp(1.7, 1, clamp(u)) })), 'hot');
    const s = f - 70; if (s > 0) for (let i = 0; i < 3; i++) { const v = clamp((s - i * 3) / 17); if (v > 0) puff(x, 785 + v * 18, 1165 - v * 170 - i * 12, 14 + v * 34, .95 * (1 - v ** 3), '120,110,110'); }
  },
};
return { SHOTS, DRAW };
};
