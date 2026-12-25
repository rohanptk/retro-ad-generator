// Collect the inputs for the page: lines.json, 3D frame counts, and a link to the Blender frames. Checks font coverage.
import { mkdirSync, readFileSync, writeFileSync, existsSync, readdirSync, symlinkSync, lstatSync, unlinkSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { execFileSync } from 'node:child_process';
const here = dirname(fileURLToPath(import.meta.url)), prod = dirname(here), root = join(prod, '..', '..'), src = process.env.SEQ_DIR || join(prod, 'blender', 'out');      // SEQ_DIR: try another set of 3D frames
const F = f => join(here, 'fonts', f);
execFileSync('python', [join(root, 'scripts/check_lines.py'), join(prod, 'lines.json'), 'ja=' + F('DelaGothicOne-Regular.ttf'), 'ko=' + F('BlackHanSans-Regular.ttf'), 'zh-Hant=' + F('NotoSansTC-VF.ttf'), 'en=' + F('Anton-Regular.ttf')], { stdio: 'inherit' });
const data = JSON.parse(readFileSync(join(prod, 'lines.json'), 'utf8')), shots = [...new Set(data.lines.map(l => l.shot))], start = s => Math.min(...data.lines.filter(l => l.shot === s).map(l => l.start));
data.seq = {}; data.base = 'assets/3d';
shots.forEach((s, i) => {
  const need = (shots[i + 1] ? start(shots[i + 1]) : data.frames) - start(s), d = join(src, s), have = existsSync(d) ? new Set(readdirSync(d)) : new Set();
  const full = Array.from({ length: need }, (_, f) => String(f).padStart(4, '0') + '.png').every(n => have.has(n));
  if (full) data.seq[s] = need; else console.log(`3D ${s}: ${have.size}/${need} frames, using the placeholder`);
});
mkdirSync(join(here, 'assets'), { recursive: true });
const link = join(here, 'assets', '3d'); if (lstatSync(link, { throwIfNoEntry: false })) unlinkSync(link);      // removes the link only, never the frames
if (Object.keys(data.seq).length) symlinkSync(src, link, 'junction');
writeFileSync(join(here, 'assets', 'data.js'), 'window.DATA = ' + JSON.stringify(data) + ';\n');
