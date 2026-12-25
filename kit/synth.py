"""Original sound effects and closing chord, numpy only (seeded, so every run is identical)."""
import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000
rng = np.random.default_rng(1986)
NOTE = {n: i for i, n in enumerate("C C# D D# E F F# G G# A A# B".split())}


def hz(n): return 440 * 2 ** ((NOTE[n[:-1]] + 12 * int(n[-1]) - 57) / 12)
def tt(d): return np.arange(round(d * SR)) / SR
def env(t, a, d): return np.minimum(1, t / a) * np.exp(-np.maximum(0, t - a) / d)
def filt(x, kind, f, o=2): return sosfilt(butter(o, f, kind, fs=SR, output="sos"), x)
def noise(d): return rng.standard_normal(round(d * SR))
def fade(x, s=.01): n = min(len(x), round(s * SR)); x = x.copy(); x[-n:] *= np.linspace(1, 0, n); return x
def add(buf, x, at, g=1., pan=0.):
    i = round(at * SR); x = x[:max(0, len(buf) - i)]
    buf[i:i + len(x)] += x[:, None] * g * np.array([np.sqrt((1 - pan) / 2), np.sqrt((1 + pan) / 2)]) * 1.414
def room(x, wet=.18, d=.35):
    t = tt(d); ir = np.stack([noise(d), noise(d)], 1) * np.exp(-t / (d / 5))[:, None]; ir /= np.sqrt((ir ** 2).sum(0))
    return x + wet * np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1)


# --- instruments
def brass(f, d):
    t = tt(d + .08); out = 0
    for det in (.994, 1, 1.006):
        ph = 2 * np.pi * np.cumsum(f * det * (1 - .04 * np.exp(-t / .02))) / SR + rng.uniform(0, 6)
        for k in range(1, min(16, int(15000 / f))):
            out = out + np.sin(k * ph) / k * np.exp(-k * (.05 + .35 * np.exp(-t / .03) + .08 * t / d))
    return out * np.minimum(1, t / .012) * np.where(t < d, 1 - .35 * t / d, .65 * np.exp(-(t - d) / .02))
def slap(f, d):
    t = tt(d); body = np.sin(2 * np.pi * f * t + 3.5 * np.exp(-t / .05) * np.sin(2 * np.pi * f * 2 * t)) * env(t, .002, d * .5)
    return fade(body + .25 * filt(noise(d), "high", 2500) * np.exp(-t / .006))
def bell(f, d=.5):
    t = tt(d); return fade(np.sin(2 * np.pi * f * t + 2 * np.exp(-t / .08) * np.sin(2 * np.pi * f * 3.5 * t)) * env(t, .002, d * .3))
def kick():
    t = tt(.22); return fade(np.sin(2 * np.pi * (48 * t + 5.5 * (1 - np.exp(-t / .03)))) * np.exp(-t / .08))
def snare():
    t = tt(.2); return fade((.8 * filt(noise(.2), "band", (900, 8000)) + .6 * np.sin(2 * np.pi * 190 * t) * np.exp(-t / .04)) * np.where(t < .13, np.exp(-t / .16), .45 * np.exp(-(t - .13) / .01)))
def hat(d=.05): return filt(noise(d), "high", 7500) * np.exp(-tt(d) / (d / 4))
def bongo(f): t = tt(.16); return fade(np.sin(2 * np.pi * f * (t + .012 * (1 - np.exp(-t / .02)))) * np.exp(-t / .045))
def crash(d=1.): return filt(noise(d), "high", 4000) * np.exp(-tt(d) / (d / 4))


def final_beat(dur, beat): return int((dur - .6) / beat + 1e-6)  # leaves at least 0.6 s for the last chord to ring
def button(b, at, key="D major"):
    root, mode = key.split(); up = 2 ** ((NOTE[root] - NOTE["D"]) / 12); third = "F" if mode == "minor" else "F#"
    for n in f"D2 D3 A3 D4 {third}4 A4 D5 {third}5".split(): add(b, brass(hz(n) * up, .22), at, .12)
    add(b, kick(), at, 1.); add(b, snare(), at, .7); add(b, crash(.9), at, .35); add(b, bell(hz("D6") * up, .7), at, .25)


# --- effects
def alarm(d=.9):
    t = tt(d); f = np.where((t * 5).astype(int) % 2, 960, 720); return fade(np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f) / SR)))
def whoosh(d=.45):
    n = noise(d); t = tt(d) / d; out = sum(filt(n, "band", (c, c * 1.8)) * np.exp(-((t - p) / .16) ** 2) for c, p in ((400, .25), (1000, .45), (2400, .6), (5000, .72))); return fade(out)
def hatpop():
    t = tt(.16); return fade(np.sin(2 * np.pi * np.cumsum(260 + 900 * t / .16) / SR) * env(t, .002, .05) + .5 * filt(noise(.16), "band", (800, 4000)) * np.exp(-t / .008))
def sparkle():
    out = np.zeros(round(.9 * SR))
    for k, n in enumerate("D6 F#6 A6 D7 F#7 A7 D8".split()): x = bell(hz(n), .5); i = round(k * .045 * SR); out[i:i + len(x)] += x[:len(out) - i]
    return out
def rumble(d=1.9):
    t = tt(d); return fade(filt(noise(d), "low", 140, 4) * 6 * (.3 + .7 * t / d) * (1 + .5 * np.sin(2 * np.pi * 9 * t)), .05)
def ticks(d=1.1):
    out = np.zeros(round((d + .1) * SR)); at = 0.
    while at < d:
        x = filt(noise(.02), "band", (1800, 6000)) * np.exp(-tt(.02) / .003); i = round(at * SR); out[i:i + len(x)] += x; at += .035 + .05 * (at / d) ** 2
    return out
def ding(): return bell(hz("A6"), .8) + bell(hz("E7"), .8)
def droop(d=.8):
    t = tt(d); f = 520 * 2 ** (-1.6 * t / d) * (1 + .03 * np.sin(2 * np.pi * 7 * t)); return fade(np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * .6, .1)
def cheer(d=2.2):
    t = tt(d); out = np.zeros(len(t))
    for _ in range(45):  # crowd-like: many short vowel-ish formant voices over noise
        f = rng.uniform(170, 480) * (1 + .15 * np.sin(2 * np.pi * rng.uniform(.4, 1.5) * t + rng.uniform(0, 6)) + .02 * np.sin(2 * np.pi * 6 * t))
        out += np.tanh(4 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-((t - rng.uniform(.3, 1.6)) / .5) ** 2)
    out = filt(out, "band", (600, 1500)) + .5 * filt(out, "band", (2200, 3400)) + 2.5 * filt(noise(d), "band", (900, 5000)) * np.exp(-((t - .8) / .7) ** 2)
    return fade(out * np.minimum(1, t / .15), .5)
def fanfare():
    out = np.zeros(round(1. * SR))
    for at, d, ns in ((0, .07, "D4 A4"), (.1, .07, "F#4 D5"), (.2, .45, "A4 D5 F#5")):
        for n in ns.split(): x = brass(hz(n), d); i = round(at * SR); out[i:i + len(x)] += x
    return out
def typing(d=1., n=14):
    out = np.zeros(round((d + .1) * SR))
    for k in range(n):
        x = (filt(noise(.05), "band", (1500, 7000)) + .8 * np.sin(2 * np.pi * rng.uniform(170, 240) * tt(.05))) * np.exp(-tt(.05) / .008); i = round((k + rng.uniform(-.15, .15) * (k > 0)) * d / n * SR); out[i:i + len(x)] += x
    return out
def stamp(): t = tt(.3); return fade(np.sin(2 * np.pi * (70 * t + 3 * (1 - np.exp(-t / .02)))) * np.exp(-t / .06) + .6 * filt(noise(.3), "low", 1800) * np.exp(-t / .015))
def buzz(d=1.4):
    t = tt(d); out = 0
    for _ in range(3): out = out + np.tanh(3 * np.sin(2 * np.pi * np.cumsum(rng.uniform(150, 230) * (1 + .1 * np.sin(2 * np.pi * rng.uniform(1, 3) * t + rng.uniform(0, 6)))) / SR)) * (.6 + .4 * np.sin(2 * np.pi * rng.uniform(.5, 2) * t))
    return fade(filt(out, "band", (300, 3500)) * np.minimum(1, t / .2), .3)
def unplug(d=.6):  # a click, then the picture tube dying away
    t = tt(d); f = 1800 * np.exp(-t / .12) + 60; return fade(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .2) + 2 * filt(noise(d), "high", 2000) * np.exp(-t / .004), .1)
def crickets(d=1.1):
    t = tt(d); return fade(np.sin(2 * np.pi * 4100 * t) * np.clip(np.sin(2 * np.pi * 28 * t), 0, 1) * (np.sin(2 * np.pi * 2.6 * t) > .1), .1)
def birds(d=3.8):
    out = np.zeros(round(d * SR))
    for at in np.arange(.1, d - .5, .42):
        for k in range(rng.integers(2, 5)):
            t = tt(.09); lo = rng.uniform(2300, 3400); x = np.sin(2 * np.pi * np.cumsum(lo + 900 * np.sin(np.pi * t / .09)) / SR) * np.sin(np.pi * t / .09) * rng.uniform(.3, 1); i = round((at + k * .11 + rng.uniform(0, .04)) * SR); x = x[:max(0, len(out) - i)]; out[i:i + len(x)] += x
    return out + .05 * filt(noise(d), "low", 900)
def steam(d=.75):  # kettle: hiss with a rising whistle
    t = tt(d); f = 1900 + 700 * np.minimum(1, t / .3) + 25 * np.sin(2 * np.pi * 11 * t); return fade((.5 * np.sin(2 * np.pi * np.cumsum(f) / SR) + .6 * filt(noise(d), "high", 3000)) * np.minimum(1, t / .08), .15)
def clink(): t = tt(.35); return fade(sum(np.sin(2 * np.pi * f * t) * np.exp(-t / k) for f, k in ((1850, .07), (2930, .05), (4470, .03))) + .7 * np.sin(2 * np.pi * 150 * t) * np.exp(-t / .03))
def splash(d=.7):
    t = tt(d); out = filt(noise(d), "band", (500, 5000)) * np.exp(-t / .12) + .9 * np.sin(2 * np.pi * 85 * t) * np.exp(-t / .07)
    for _ in range(9): u = tt(.07); x = np.sin(2 * np.pi * np.cumsum(rng.uniform(500, 1100) * (1 + 9 * u)) / SR) * np.exp(-u / .02); i = round(rng.uniform(.1, .55) * SR); out[i:i + len(x)] += .5 * x
    return fade(out)
def rain(d=8.4): x = np.pad(filt(noise(d), "high", 900), 0); t = tt(d); return x * (.8 + .2 * np.sin(2 * np.pi * .4 * t)) * np.minimum(1, t / .15) * np.minimum(1, (d - t) / .05)
def sting(d=1.1):  # soap-opera "dun!": low brass minor chord with a drum under it
    t = tt(d); x = sum(brass(hz(n), d)[:len(t)] for n in ("A2", "E3", "A3", "C4")) * np.exp(-t / .45); x[:round(.3 * SR)] += 2.2 * stamp()[:round(.3 * SR)]; return fade(x, .05)
def slurp(d=.62):  # wet noise sweeping up, chopped by the noodle flapping, then a pop
    t = tt(d); u = t / d; x = sum(filt(noise(d), "band", (f, f * 1.5)) * np.exp(-((u - c) / .22) ** 2) for f, c in ((700, .1), (1100, .35), (1800, .6), (2900, .85))) * (.55 + .45 * np.sin(2 * np.pi * (24 + 22 * u) * t)); p = tt(.07); return fade(np.concatenate([x, .9 * np.sin(2 * np.pi * (500 + 9000 * p) * p) * np.exp(-p / .018)]))
