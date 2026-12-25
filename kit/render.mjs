// node kit/render.mjs productions/<ad> [--layer main|subs|nocaps] [--range 0-47 | --frames 26,60] [--out DIR|file.mp4|file.mov] [--workers 4] [--scale 1]
// Needs once: npm i --prefix tools/hyperframes hyperframes@0.10.68 (puppeteer-core comes with it) and a Playwright Chromium.
// Draws the page frame by frame in local Chromium and saves the canvas itself (lossless, alpha kept).
import http from 'node:http';
import { createReadStream, existsSync, mkdirSync, readdirSync, writeFileSync, readFileSync } from 'node:fs';
import { dirname, join, normalize, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { spawn, spawnSync } from 'node:child_process';
const here = dirname(fileURLToPath(import.meta.url)), root = resolve(here, '..'), prod = resolve(process.argv[2]), tools = join(root, 'tools/hyperframes');
if (process.platform === 'win32' && !process.env.HEAVY && spawnSync('python', [join(here, 'power.py'), 'gate'], { stdio: 'inherit' }).status) process.exit(1);
const { default: puppeteer } = await import(pathToFileURL(join(tools, 'node_modules/puppeteer-core/lib/puppeteer/puppeteer-core.js')));
const arg = (n, d) => { const i = process.argv.indexOf('--' + n); return i < 0 ? d : process.argv[i + 1]; };
const json = f => JSON.parse(readFileSync(f, 'utf8')), data = json(join(prod, 'lines.json'));
data.languages = json(join(root, 'languages.json'));
// 3D frames: a shot counts only if every frame is there. "seq" in lines.json can point a shot at other frames: { "s1": "productions/001-adventure/blender/out/s1" }
const shots = [...new Set(data.lines.map(l => l.shot))], start = s => Math.min(...data.lines.filter(l => l.shot === s).map(l => l.start)), dirs = {}, from = data.seq || {}; data.seq = {}; data.base = '/3d';
shots.forEach((s, i) => {
  const need = (shots[i + 1] ? start(shots[i + 1]) : data.frames) - start(s), d = dirs[s] = from[s] ? join(root, from[s]) : join(process.env.SEQ_DIR || join(prod, 'blender/out'), s);
  const have = existsSync(d) ? readdirSync(d).filter(n => /^\d{4}\.png$/.test(n)).length : 0;
  if (from[s] ? have : have >= need) data.seq[s] = from[s] ? have : need; else if (have || existsSync(join(prod, 'blender'))) console.log(`3D ${s}: ${have}/${need} frames, using the placeholder`);
});
const layer = arg('layer', 'main'), out = resolve(arg('out', join(prod, 'out', layer))), workers = +arg('workers', 4), scale = +arg('scale', 1);
const [lo, hi] = arg('range', `0-${data.frames - 1}`).split('-').map(Number), frames = arg('frames') ? arg('frames').split(',').map(Number) : Array.from({ length: hi - lo + 1 }, (_, i) => lo + i);
const type = { html: 'text/html', js: 'text/javascript', png: 'image/png', ttf: 'font/ttf' };
const within = (dir, p) => { const f = normalize(join(dir, p)); return f.startsWith(dir) ? f : ''; };
const file = u => u === '/scenes.js' ? join(prod, 'scenes.js') : u === '/vibe.js' ? join(root, 'vibes', data.vibe, 'vibe.js') : u.startsWith('/kit/') ? within(here, u.slice(5)) : u.startsWith('/vibes/') ? within(join(root, 'vibes'), u.slice(7)) : u.startsWith('/3d/') ? within(dirs[u.split('/')[2]] || here, u.split('/').slice(3).join('/')) : '';
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]);
  if (u === '/data.js') return r.writeHead(200, { 'content-type': 'text/javascript' }).end('window.DATA = ' + JSON.stringify(data));
  const p = file(u); if (!p || !existsSync(p)) return r.writeHead(404).end();
  r.writeHead(200, { 'content-type': type[p.split('.').pop()] || 'application/octet-stream' }); createReadStream(p).pipe(r);
});
await new Promise(r => srv.listen(0, '127.0.0.1', r));
const pw = join(process.env.LOCALAPPDATA, 'ms-playwright');      // newest Chromium Playwright has already downloaded; set CHROME to use another
const exe = process.env.CHROME || readdirSync(pw).filter(d => d.startsWith('chromium_headless_shell-')).sort((a, b) => b.split('-')[1] - a.split('-')[1]).map(d => join(pw, d, 'chrome-headless-shell-win64/chrome-headless-shell.exe')).find(existsSync);
const video = /\.(mp4|mov)$/.test(out); mkdirSync(video ? dirname(out) : out, { recursive: true });
const t0 = Date.now(), done = new Map(); let next = 0, wrote = 0, ff;
if (video) {
  const codec = out.endsWith('.mov') ? ['-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le'] : ['-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart'];
  ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'png', '-i', '-', '-vf', `scale=${1080 * scale}:-2`, ...codec, out], { stdio: ['pipe', 'inherit', 'inherit'] });
}
const flush = async () => { while (done.has(wrote)) { const b = done.get(wrote); done.delete(wrote++); if (!ff.stdin.write(b)) await new Promise(r => ff.stdin.once('drain', r)); } };
let q = Promise.resolve();
await Promise.all(Array.from({ length: Math.min(workers, frames.length) }, async () => {
  const b = await puppeteer.launch({ executablePath: exe, headless: true, args: ['--force-color-profile=srgb', ...(process.env.GPU ? ['--use-angle=d3d11', '--enable-gpu'] : ['--disable-gpu'])] });
  const p = await b.newPage(); p.on('pageerror', e => { console.error(e); process.exit(1); });
  await p.goto(`http://127.0.0.1:${srv.address().port}/kit/index.html`); await p.evaluate(() => window.ready);
  for (let i; (i = next++) < frames.length;) {
    const s = await p.evaluate(async (f, l) => { await window.show(f, l); const b = await new Promise(r => document.getElementById('c').toBlob(r, 'image/png')); return new Promise(r => { const d = new FileReader(); d.onload = () => r(d.result.split(',')[1]); d.readAsDataURL(b); }); }, frames[i], layer);
    const buf = Buffer.from(s, 'base64');
    if (video) { done.set(i, buf); q = q.then(flush); await q; } else writeFileSync(join(out, String(frames[i]).padStart(4, '0') + '.png'), buf);
  }
  await b.close();
}));
if (ff) { await q; ff.stdin.end(); await new Promise((r, j) => ff.on('close', c => c ? j(Error('ffmpeg ' + c)) : r())); }
srv.close(); console.log(`${frames.length} frames in ${((Date.now() - t0) / 1000).toFixed(1)}s -> ${out}`);
