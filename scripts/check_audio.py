"""Finds sounds nobody meant to be there. Exits 1 on any fault. Light: runs on the laptop in seconds.

  .venv-tts/Scripts/python scripts/check_audio.py <wav or video...> [--lines productions/<ad>/lines.json]     or  --selftest
Kinds: click, burst (short sound with quiet around it, or a spike far above its surroundings), jump (the level steps up or down and stays),
dropout (a hole with hard edges), cut (ends in the middle of a sound), clipping.
--lines: a burst or jump inside a spoken line, or at an effect, shot start, music stop or final beat, is printed as "planned" and is no fault. Mixes, stems and videos only: single takes start at 0, so they are always judged in full.
Voice files and stem_voice are judged strictly. mix*, stem_music, stem_fx and videos are full of drums, so only clear faults count there.
shortcut: AAC smears a click until it is hard to see, so check mix.wav too, not only the video.
"""
import json, re, subprocess as sp, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.ndimage import maximum_filter1d
from scipy.signal import resample_poly
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kit"))
db = lambda x: 20 * np.log10(np.maximum(x, 1e-9))


def load(f):
    if Path(f).suffix.lower() == ".wav": return sf.read(f, always_2d=True)
    raw = sp.run(["ffmpeg", "-v", "error", "-i", f, "-vn", "-ac", "2", "-ar", "48000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float), 48000


def level(y, sr, ms):
    """RMS of each block of that many milliseconds."""
    h = round(sr * ms / 1000); return np.sqrt((y[:len(y) // h * h].reshape(-1, h) ** 2).mean(1))


def runs(on):
    """[start, end) of each stretch of True."""
    d = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0])); return list(zip(d[::2], d[1::2]))


def faults(x, sr, careful, whole=True):
    """-> [(second, kind, size in words)]. whole=False: the end does not matter (mix.py fades the mix, not the stems)"""
    y = x.mean(1); out = []
    if len(y) < sr // 10 or np.abs(y).max() < 1e-3: return [(0., "dropout", "silent or empty file")]
    # click: one bend in the wave far sharper than anything 13 ms before or after, and as steep as the jump is high. Drums and consonants stay rough for longer; the release of a "t" is rounder
    a = np.abs(np.diff(y, 2)); w = round(.013 * sr); gap = round(.0006 * sr); m = maximum_filter1d(a, w); s = gap + w // 2; near = np.zeros(len(a))
    near[s:] = m[:-s]; near[:-s] = np.maximum(near[:-s], m[s:])
    n = 2 * round(sr / 9600) + 1; high = maximum_filter1d(y, n) + maximum_filter1d(-y, n)
    for i, j in runs((a > (6 if careful else 4) * near) & (a > .02) & (a > .5 * high[1:-1])): out.append((i / sr, "click", f"{db(a[i:j].max() / max(near[i:j].min(), 1e-5)):.0f} dB sharper than its surroundings"))

    e = level(y, sr, 10); top = np.percentile(e, 95); on = e > e.max() * .05; seg = runs(on)
    for k, (i, j) in enumerate(seg):   # alone: under 0.12 s of sound, 0.15 s or more of quiet on both sides (the ends of a file count as quiet)
        before = i - seg[k - 1][1] if k else 99; after = seg[k + 1][0] - j if k + 1 < len(seg) else 99
        if len(seg) > 1 and j - i < 12 and before >= 15 and after >= 15 and e[i:j].max() > .12 * top: out.append((i / 100, "burst", f"{(j - i) * 10} ms alone, {db(e[i:j].max() / top):+.0f} dB against the file"))
    # spike: against the usual peaks of the 0.3 s on each side; in a mix against the loudest moment of 1.2 s on each side, so that a beat does not count
    spike, step, w, pc = (12, 18, 120, 100) if careful else (13, 16, 30, 90)
    for i in range(30, len(e) - 30):
        b, f = np.percentile(e[max(0, i - w):i - 6], pc), np.percentile(e[i + 12:i + 12 + w], pc)
        if e[i] == e[i - 5:i + 6].max() and e[i] > .02 and min(b, f) > e.max() * .02 and db(e[i] / max(b, f)) > spike: out.append((i / 100, "burst", f"{db(e[i] / max(b, f)):.0f} dB above its surroundings"))
        b, f = e[i - 30:i], e[i:i + 30]    # jump: both sides sound without a pause, and the change happens within 20 ms
        if on[i - 30:i + 30].all() and abs(d := db(np.median(f) / np.median(b))) > step and abs(db(e[i + 1] / e[i - 1])) > step * .6: out.append((i / 100, "jump", f"{d:+.0f} dB"))

    q = level(y, sr, 1); loud = maximum_filter1d(q, 61)
    for i, j in runs(q < loud * .003):   # dropout: from full sound to nothing and back, each within 2 ms. A mouth closes and opens slower
        if 3 <= j - i <= 300 and i > 3 and j < len(q) - 3 and min(q[i - 3:i].max(), q[j:j + 3].max()) > .15 * loud[i] and loud[i] > .02: out.append((i / 1000, "dropout", f"{j - i} ms hole"))

    tail = level(y[-round(.04 * sr):], sr, 5)   # cut: still loud at the very end, or just before the 20 ms fade that voice.py puts on every take
    if whole and (tail[-1] > .1 * top or not careful and tail[:4].mean() > .4 * top): out.append((len(y) / sr, "cut", f"{db(max(tail[-1], tail[:4].mean()) / top):+.0f} dB at the end"))

    for c in x.T:
        hi = np.abs(c) > max(.3, .97 * np.abs(c).max()); flat = np.r_[hi[1:] & (np.abs(np.diff(c)) < 1e-6), False]
        bad = [(i, j) for i, j in runs(flat) if j - i >= 4] + [(i, j) for i, j in runs(np.abs(c) >= .999) if j - i >= 3 and np.abs(c).max() < 1.001]   # stems may pass 1.0: they are floats
        if bad: out.append((min(bad)[0] / sr, "clipping", f"{len(bad)} flat tops")); break
    out.sort(); keep = []
    for f in out:
        if not any(f[1] == k[1] and f[0] - k[0] < .1 for k in keep): keep.append(f)
    return keep


def planned(path):
    """Stretches of time in which something loud is meant to happen."""
    import synth
    f = Path(path).resolve(); doc = json.loads(f.read_text("utf8")); fps, dur = doc["fps"], doc["frames"] / doc["fps"]; shots = {}
    vibe = json.loads((f.parents[2] / "vibes" / doc["vibe"] / "vibe.json").read_text("utf8"))["music"] | doc.get("music", {}); t = []
    for l in doc["lines"]: shots[l["shot"]] = min(l["start"] / fps, shots.get(l["shot"], 1e9))
    ends = [synth.final_beat(dur, 60 / b) * 60 / b for b in {vibe["bpm"], doc.get("then", {}).get("bpm", vibe["bpm"])}]
    t += [*shots.values(), *ends] + [(shots[e["shot"]] if "shot" in e else z) + e.get("dt", 0) for e in doc.get("fx", []) for z in ends]
    if "stop" in vibe: t.append(shots[vibe["stop"]["shot"]] + vibe["stop"].get("dt", 0))
    return [(a - .06, a + .5) for a in t] + [(l["start"] / fps - .05, l["end"] / fps + .05) for l in doc["lines"] if l["voice"] or l.get("sung")]


def check(files, lines=None):
    windows = planned(lines) if lines else []; bad = 0
    for f in files:
        name = Path(f).name; careful = not name.endswith(".wav") or bool(re.match(r"mix|stem_(?!voice)", name)); found = faults(*load(f), careful, not name.startswith("stem_"))
        for t, kind, size in found:
            fine = kind in ("burst", "jump") and (careful or name.startswith("stem_")) and any(a <= t <= b for a, b in windows); bad += not fine
            print(f"{'planned' if fine else 'FAULT  '}  {f}  {t:.2f}s  {kind}  {size}")
        if not found: print(f"ok       {f}")
    return bad


def selftest():
    sr = 48000; rng = np.random.default_rng(1); t = np.arange(2 * sr) / sr
    env = np.interp(t, [0, .05, .1, .25, .33, .4, .45, .7, .75, .8, .85, 1.1, 1.2, 1.3, 1.35, 1.7, 1.95, 2], [0, 0, 1, .8, .1, 0, .9, .7, .05, .05, 1, .8, 0, 0, .8, .6, 0, 0])
    f0 = 2 * np.pi * np.cumsum(140 + 25 * np.sin(4 * t)) / sr
    y = .3 * env * sum(np.sin(k * f0) / k for k in range(1, 25)) / 1.5 + .03 * np.interp(t, [.75, .76, .84, .85], [0, 1, 1, 0]) * rng.standard_normal(len(t)) + 1e-4 * rng.standard_normal(len(t))
    st = lambda v: np.stack([v, v], 1)
    beat = np.exp(-(t % .5) * 30) * np.sin(2 * np.pi * 60 * t) * .5 + np.exp(-((t + .25) % .5) * 60) * rng.standard_normal(len(t)) * .15 + .05 * np.sin(2 * np.pi * 220 * t); beat[-sr // 20:] *= np.linspace(1, 0, sr // 20)
    for clean, careful in ((y, False), (y[::2], False), (beat, True), (beat + y, True)): assert not (r := faults(st(clean), sr // (len(t) // len(clean)), careful)), r
    def plant(at, kind, change, base=y, careful=False):
        z = base.copy(); z = change(z, round(at * sr)); z = z if z is not None else base; r = faults(st(z), sr, careful)
        assert any(k == kind and abs(s - at) < .04 for s, k, _ in r) and all(abs(s - at) < .15 for s, *_ in r), (kind, at, r)
    def add(n, v): return lambda z, i: np.r_[z[:i], z[i:i + n] + v, z[i + n:]]
    thump = np.sin(np.arange(sr // 20) * .02) * np.hanning(sr // 20); hole = lambda n: lambda z, i: np.r_[z[:i], np.zeros(n), z[i + n:]]
    plant(.55, "click", add(1, .4)); plant(1.25, "click", add(1, .1)); plant(.6, "click", add(1, .7), beat, True); plant(.55, "click", lambda z, i: np.r_[z[:i], z[i:] + .2 * np.exp(-np.arange(len(z) - i) / 4000)])
    plant(.55, "click", lambda z, i: resample_poly(add(1, .4)(z[::2], i // 2), 2, 1))   # a voice model's 24 kHz click, brought to 48 kHz
    plant(.55, "dropout", hole(960)); plant(.7, "dropout", hole(2400), beat, True)
    plant(2.2, "burst", add(len(thump), .3 * thump), np.r_[y, np.zeros(sr // 2)]); plant(.55, "burst", add(len(thump), 3 * thump), .3 * y); plant(.6, "burst", add(len(thump), 3 * thump), .2 * beat, True)
    plant(1.6, "cut", lambda z, i: z[:i]); plant(1.6, "cut", lambda z, i: np.r_[z[:i - 960], z[i - 960:i] * np.linspace(1, 0, 960)])
    tone = .02 * np.sin(np.arange(2 * sr) * .03) * np.r_[np.linspace(0, 1, 4800), np.ones(2 * sr - 9600), np.linspace(1, 0, 4800)]; plant(1., "jump", lambda z, i: np.r_[z[:i], z[i:] * 12], tone)
    loud = np.clip(y * 3, -.6, .6); r = faults(st(loud), sr, False); assert [k for _, k, _ in r] == ["clipping"], r
    print("selftest passed")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8"); a = sys.argv[1:]
    if a == ["--selftest"]: raise SystemExit(selftest())
    lines = a.pop(a.index("--lines") + 1) if "--lines" in a else None; a = [f for f in a if f != "--lines"]
    if not a: raise SystemExit(__doc__)
    sys.exit(check(a, lines) > 0)
