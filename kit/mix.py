"""Voice + ducked music + effects -> audio/out/mix.wav (old-TV tone) and out/mix_full.wav (full range).
Both 48 kHz stereo, exact length, -14 LUFS, below -1 dBTP.

  .venv-tts python kit/mix.py productions/<ad>      needs "music": {"take": "ace_11"} in lines.json, the chosen file in audio/out/music
Optional in lines.json: "voice": {"clear": true} keeps the voice out of the old-TV tone and dips its nasal band; {"room": 0.5} adds a public-hall echo.
"delay": 0.4 on a line starts its voice that many seconds into the line.
"gain": 3 on a line makes its voice that many dB louder than the rest; "echo": [0.18, 0.5] repeats it every 0.18 s, each repeat half as loud.
"song": {"take": "x", "shot": "s6", "from": 0.4} replaces the music with a sung track from that shot to the end.
"then": {"take": "then_11", "shot": "s7", "level": 0.12} changes to a second instrumental from that shot to the final chord; it dips under the voice like the first.
"""
import re, subprocess as sp, sys
import librosa, numpy as np, soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d
import synth as s
from ad import Ad

def clean(y):  # warmer, less nasal, more air. dB bells, no phase shift
    f = np.fft.rfftfreq(len(y), 1 / SR) + 1e-9; bell = lambda c, w, g: g * np.exp(-.5 * (np.log2(f / c) / w) ** 2)
    return np.fft.irfft(np.fft.rfft(y) * 10 ** ((bell(200, .6, 2.5) + bell(1050, .45, -4.5) + bell(3600, .7, 3) + bell(9000, .7, 4)) / 20), len(y))


ad = Ad(sys.argv[1]); OUT = ad.out; SR = s.SR
doc = ad.doc; fps = ad.fps; dur = doc["frames"] / fps; N = round(dur * SR)
at = {k: v / fps for k, v in ad.shots.items()}


def ffloud(path):
    e = sp.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, encoding="utf8").stderr
    e = e[e.rindex("Summary:"):]
    return float(re.search(r"I:\s+(-?[\d.]+) LUFS", e)[1]), float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", e)[1])


hits = list(at.values()); BEAT = 60 / ad.music["bpm"]; end = s.final_beat(dur, BEAT) * BEAT
# slide the track so its beats sit on the grid, then stop it for our own final button
y, _ = librosa.load(ad.out / "music" / f"{ad.music['take']}.wav", sr=SR, mono=False); y = np.atleast_2d(y); y = np.vstack([y, y])[:2]
o = librosa.onset.onset_strength(y=y.mean(0), sr=SR, hop_length=480); per = round(BEAT * 100)
lead = int(np.argmax([o[k::per][:30].mean() for k in range(per)])) * 480
m = np.zeros((N, 2)); y = y[:, lead:lead + N].T; m[:len(y)] = y
cut = round(end * SR); n = SR // 20; m[cut - n:cut] *= np.linspace(1, 0, n)[:, None]; m[cut:] = 0
m *= ad.music.get("level", .16) / np.sqrt((m[:cut] ** 2).mean()); song, V = doc.get("song", {}), doc.get("voice", {})
if "take" in (then := doc.get("then", {})):
    i = round(at[then["shot"]] * SR); m[i - n:i] *= np.linspace(1, 0, n)[:, None]; m[i:] = 0; hits = [h for h in hits if h <= at[then["shot"]]]
    y, _ = librosa.load(ad.out / "music" / f"{then['take']}.wav", sr=SR, mono=False); y = np.atleast_2d(y); y = np.vstack([y, y])[:2]
    y = y[:, np.flatnonzero(np.abs(y).max(0) > .02 * np.abs(y).max())[0]:][:, :cut - i].T; m[i:i + len(y)] = y * then.get("level", .16) / np.sqrt((y ** 2).mean())
    m[i:i + n] *= np.linspace(0, 1, n)[:, None]; m[cut - n:cut] *= np.linspace(1, 0, n)[:, None]
if "take" not in song: s.button(m, end, ad.music["key"])
for h in hits: s.add(m, s.crash(), h, .15)
if "stop" in ad.music:  # "stop": {"shot": "s7", "dt": 0.3} silences the music from there until the closing chord
    i, j = round((at[ad.music["stop"]["shot"]] + ad.music["stop"].get("dt", 0)) * SR), round(end * SR); m[i - n:i] *= np.linspace(1, 0, n)[:, None]; m[i:j] = 0

sung = np.zeros(N)
if "take" in song:  # the chorus carries its own band, so the music bed stops where it starts
    i = round(at[song["shot"]] * SR); m[i - n:i] *= np.linspace(1, 0, n)[:, None]; m[i:] = 0
    y, _ = librosa.load(ad.out / "music" / f"{song['take']}.wav", sr=SR); y = y[round(song.get("from", 0) * SR):][:N - i]; sung[i:i + len(y)] = y * .2 / np.sqrt((y[np.abs(y) > .02 * np.abs(y).max()] ** 2).mean())

v = np.zeros(N); dip = np.full(N, 8.)   # dB the music drops under a voice; a line's `duck` in lines.json overrides it (effects drop 4 dB less)
for l in doc["lines"]:
    f = OUT / "voice" / f"{l['id']}.wav"
    if not l["voice"]: continue
    y, sr = sf.read(f); assert sr == SR
    y = clean(s.filt(y, "high", 85)) if V.get("clear") else s.filt(y, "high", 110) + .35 * s.filt(s.filt(y, "high", 110), "high", 2800)
    e = np.sqrt(uniform_filter1d(y ** 2, SR // 50)) + 1e-4; y = y * (e / e.max()) ** -.35   # gentle levelling
    y *= .2 * 10 ** (l.get("gain", 0) / 20) / np.sqrt((y[np.abs(y) > .02 * np.abs(y).max()] ** 2).mean())
    if "echo" in l: k, g = round(l["echo"][0] * SR), l["echo"][1]; y = sum(np.pad(y, (j * k, (5 - j) * k)) * g ** j * (1 if j == 0 else .7) for j in range(6))
    i = round((l["start"] / fps + l.get("delay", 0)) * SR); dip[i:round(l["end"] / fps * SR)] = l.get("duck", 8); y = y[:N - i]; v[i:i + len(y)] += y

fx = np.zeros((N, 2)); F = lambda x: x / np.abs(x).max()
for e in doc.get("fx", []):  # sound effects: seconds after a shot starts, or after the final beat when no shot is given
    s.add(fx, F(getattr(s, e["snd"])()), (at[e["shot"]] if "shot" in e else end) + e.get("dt", 0), e["gain"], e.get("pan", 0))

if V.get("room"): v = v + V["room"] * sum(np.pad(v, (round(k * SR), 0))[:N] * g for k, g in ((.045, .5), (.09, .35), (.15, .22)))
act = uniform_filter1d(maximum_filter1d((np.abs(v) > .02).astype(float), round(.12 * SR)), round(.06 * SR))
mix = m * (10 ** (-dip * act / 20))[:, None] + fx * (10 ** (-(dip - 4) * act / 20))[:, None] + v[:, None]
mix += sung[:, None]
mix[-SR // 20:] *= np.linspace(1, 0, SR // 20)[:, None]

vo = np.abs(v) > .02
bed = (m * (10 ** (-dip * act / 20))[:, None] + fx * (10 ** (-(dip - 4) * act / 20))[:, None]).mean(1)
tv = lambda x: s.filt(s.filt(x.T, "low", 4300, 6), "high", 130).T  # the reference falls steeply above 4-5 kHz
db = lambda x: 20 * np.log10(np.sqrt((x[vo] ** 2).mean()))
for name, x, over in (("mix.wav", tv(mix - sung[:, None] - v[:, None] * bool(V.get("clear"))) + sung[:, None] + v[:, None] * bool(V.get("clear")), db(tv(v)) - db(tv(bed))), ("mix_full.wav", mix, db(v) - db(bed))):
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
