"""Original jingle and sound effects, numpy only (seeded, so every run is identical). 150 BPM: every shot start lands on a beat."""
import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000
BEAT = .4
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


def jingle(dur, hits):
    b = np.zeros((round(dur * SR), 2)); B = lambda x: x * BEAT
    # (beat, root, chord) - each block is one shot
    bars = [(0, "D", "D4 F#4 A4 D5"), (4, "A#", "A#3 D4 F4 G#4"), (7, "G", "G3 B3 D4 A4"), (9, "A", "A3 C#4 E4 G4"), (11, "A#", "A#3 D4 F4 A#4"), (13, "C", "C4 E4 G4 C5"),
            (15, "E", "E4 G4 B4 D5"), (18, "F", "F4 G#4 C5 D#5"), (20, "A", "A3 C#4 G4 B4"), (24, "G", "G3 B3 D4 F#4"), (26, "A", "A3 C#4 E4 G4"), (28, "D", "D4 F#4 A4 D5"), (30, "A#", "A#3 D4 F4 A#4"), (32, "C", "C4 E4 G4 C5"), (34, "A", "A3 C#4 E4 A4")]
    last = round(final_beat(dur))
    for i, (s, root, ch) in enumerate(bars):
        end = bars[i + 1][0] if i + 1 < len(bars) else last
        for k in range((end - s) * 2):  # octave slap bass, eighth notes
            add(b, slap(hz(root + ("2" if k % 2 == 0 else "3")), .19), B(s + k / 2), .42)
        for off, d in ((0, .3), (1.5, .1), (2.5, .1), (3, .1)):
            if s + off < end:
                for j, n in enumerate(ch.split()): add(b, brass(hz(n), d), B(s + off), .085, (j - 1.5) * .35)
    drums = [x for x in range(last) if not 4 <= x < 7]  # drums drop out while the laptop wilts
    for x in drums:
        add(b, kick(), B(x), .75)
        if x % 2: add(b, snare(), B(x), .5)
        for q in range(4): add(b, hat(.09 if q == 2 else .04), B(x + q / 4), .16, .3)
        for q, f in ((.75, 330), (1.25, 250), (1.5, 390)): add(b, bongo(f), B(x + q), .2, -.45)
    tune = [(0, "A5"), (.5, "F#5"), (1, "A5"), (1.5, "B5"), (2.5, "D6"), (3, "A5"), (4, "A#5"), (4.75, "G#5"), (5.5, "F5"), (6.25, "D5"),
            (7, "B5"), (7.5, "D6"), (8, "B5"), (8.5, "A5"), (9.5, "E6"), (10, "C#6"), (10.5, "E6"), (11, "F6"), (11.5, "D6"), (12, "F6"), (13, "G6"), (13.5, "E6"), (14, "G6")]
    tune += [(15 + k / 2, n) for k, n in enumerate("E5 G5 F#5 A5 G5 B5 G#5 C6 A5 D#6".split())] + [(20 + k / 2, n) for k, n in enumerate("A5 B5 C#6 E6 C#6 E6 F#6 G6".split())]
    tune += [(24, "D6"), (24.5, "B5"), (25.5, "D6"), (26, "E6"), (26.5, "C#6"), (27.5, "E6"), (28, "F#6"), (28.5, "D6"), (29, "A5"), (29.5, "D6"), (30, "F6"), (31, "D6"), (32, "E6"), (32.5, "G6"), (33, "E6"), (33.5, "C6"), (34, "C#6"), (34.5, "E6"), (35, "A6"), (35.5, "C#6")]
    for x, n in tune: add(b, bell(hz(n)), B(x), .2, .2); add(b, brass(hz(n) / 2, .13), B(x), .1, -.2)
    for h in hits:
        add(b, crash(), h, .22)
    button(b, B(last))
    return room(b)


def final_beat(dur): return int((dur - .6) / BEAT + 1e-6)  # leaves at least 0.6 s for the last chord to ring
def button(b, at):
    for n in "D2 D3 A3 D4 F#4 A4 D5 F#5".split(): add(b, brass(hz(n), .22), at, .12)
    add(b, kick(), at, 1.); add(b, snare(), at, .7); add(b, crash(.9), at, .35); add(b, bell(hz("D6"), .7), at, .25)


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
