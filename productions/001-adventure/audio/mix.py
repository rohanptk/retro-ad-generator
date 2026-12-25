"""Voice + ducked music + effects -> out/mix.wav (old-TV tone) and out/mix_full.wav (full range).
Both 48 kHz stereo, exact length, -14 LUFS, below -1 dBTP.

  python mix.py [--music out/music/ace_11.wav] [--tag _synth]      default music: the numpy jingle.  Run with .venv-tts.
"""
import argparse, json, re, subprocess as sp
from pathlib import Path
import librosa, numpy as np, soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d
import synth as s

HERE = Path(__file__).resolve().parent; OUT = HERE / "out"; SR = s.SR
doc = json.loads((HERE.parent / "lines.json").read_text(encoding="utf8")); fps = doc["fps"]; dur = doc["frames"] / fps; N = round(dur * SR)
shots = {}
for l in doc["lines"]: shots[l["shot"]] = min(l["start"], shots.get(l["shot"], 10 ** 9))
at = {k: v / fps for k, v in shots.items()}
p = argparse.ArgumentParser(); p.add_argument("--music"); p.add_argument("--tag", default="", help="added to the output names, e.g. _synth"); a = p.parse_args()


def ffloud(path):
    e = sp.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, encoding="utf8").stderr
    e = e[e.rindex("Summary:"):]
    return float(re.search(r"I:\s+(-?[\d.]+) LUFS", e)[1]), float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", e)[1])


hits = list(at.values())
if a.music:  # external track: slide it so its beats sit on the 0.4 s grid, then stop it for our own final button
    y, _ = librosa.load(a.music, sr=SR, mono=False); y = np.atleast_2d(y); y = np.vstack([y, y])[:2]
    o = librosa.onset.onset_strength(y=y.mean(0), sr=SR, hop_length=480); per = round(s.BEAT * 100)
    lead = int(np.argmax([o[k::per][:30].mean() for k in range(per)])) * 480
    m = np.zeros((N, 2)); y = y[:, lead:lead + N].T; m[:len(y)] = y
    end = s.final_beat(dur) * s.BEAT; cut = round(end * SR); n = SR // 20; m[cut - n:cut] *= np.linspace(1, 0, n)[:, None]; m[cut:] = 0
    m *= .16 / np.sqrt((m[:cut] ** 2).mean()); s.button(m, end)
    for h in hits: s.add(m, s.crash(), h, .15)
else:
    m = s.jingle(dur, hits); m *= .16 / np.sqrt((m ** 2).mean())

v = np.zeros(N); dip = np.full(N, 8.)   # dB the music drops under a voice; a line's `duck` in lines.json overrides it (effects drop 4 dB less)
for l in doc["lines"]:
    f = OUT / "voice" / f"{l['id']}.wav"
    if not l["voice"]: continue
    y, sr = sf.read(f); assert sr == SR
    y = s.filt(y, "high", 110); y = y + .35 * s.filt(y, "high", 2800)
    e = np.sqrt(uniform_filter1d(y ** 2, SR // 50)) + 1e-4; y = y * (e / e.max()) ** -.35   # gentle levelling
    y *= .2 / np.sqrt((y[np.abs(y) > .02 * np.abs(y).max()] ** 2).mean())
    i = round(l["start"] / fps * SR); dip[i:round(l["end"] / fps * SR)] = l.get("duck", 8); y = y[:N - i]; v[i:i + len(y)] += y

fx = np.zeros((N, 2)); F = lambda x: x / np.abs(x).max()
for snd, t, g, pan in [(s.alarm(), at["s1"], .10, 0), (s.droop(), at["s2"] + .2, .10, 0), (s.whoosh(), at["s3"] - .1, .3, -.3), (s.hatpop(), at["s3"] + .4, .4, 0), (s.sparkle(), at["s3"] + .5, .22, .3),
                       (s.whoosh(), at["s4"] - .25, .35, .4), (s.fanfare(), at["s4"] + .55, .25, 0), (s.rumble(), at["s5"], .4, 0), (s.ticks(), at["s6"], .28, .2), (s.ding(), at["s6"] + 1.15, .25, 0),
                       (s.whoosh(), at["s7"] - .25, .35, -.4), (s.whoosh(), at["s8"] - .3, .4, 0), (s.sparkle(), at["s8"] + .1, .2, -.3), (s.cheer(), s.final_beat(dur) * s.BEAT - .7, .22, 0)]:
    s.add(fx, F(snd), t, g, pan)

act = uniform_filter1d(maximum_filter1d((np.abs(v) > .02).astype(float), round(.12 * SR)), round(.06 * SR))
mix = m * (10 ** (-dip * act / 20))[:, None] + fx * (10 ** (-(dip - 4) * act / 20))[:, None] + v[:, None]
mix[-SR // 20:] *= np.linspace(1, 0, SR // 20)[:, None]

vo = np.abs(v) > .02
bed = (m * (10 ** (-dip * act / 20))[:, None] + fx * (10 ** (-(dip - 4) * act / 20))[:, None]).mean(1)
tv = lambda x: s.filt(s.filt(x.T, "low", 4300, 6), "high", 130).T  # the reference falls steeply above 4-5 kHz
db = lambda x: 20 * np.log10(np.sqrt((x[vo] ** 2).mean()))
for name, x, over in ((f"mix{a.tag}.wav", tv(mix), db(tv(v)) - db(tv(bed))), (f"mix{a.tag}_full.wav", mix, db(v) - db(bed))):
    out, raw, gain = OUT / name, OUT / "_raw.wav", 1.
    for _ in range(8):
        sf.write(raw, x * gain, SR, subtype="FLOAT")
        # limit at 4x rate so the ceiling holds between samples
        sp.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "aresample=192000,alimiter=limit=0.82:attack=2:release=60:level=false:latency=true,aresample=48000", "-c:a", "pcm_s24le", out], check=True)
        y, _ = sf.read(out); y = y[:N]; sf.write(out, np.pad(y, ((0, N - len(y)), (0, 0))), SR, subtype="PCM_24")
        I, tp = ffloud(out)
        if abs(I + 14) < .1: break
        gain *= 10 ** ((-14 - I) / 20)
    raw.unlink()
    P = np.abs(np.fft.rfft(y.mean(1))) ** 2; f99 = np.searchsorted(np.cumsum(P) / P.sum(), .99) * SR / len(y)
    print(f"{name}: {sf.info(out).frames / SR:.4f}s  {I} LUFS  {tp} dBTP  99% of energy below {f99:.0f} Hz  voice over bed {over:.1f} dB")
    assert sf.info(out).frames == N and abs(I + 14) < .5 and tp < -1
for name, x in (("music", m), ("fx", fx), ("voice", np.stack([v, v], 1))): sf.write(OUT / f"stem_{name}.wav", x, SR, subtype="FLOAT")
