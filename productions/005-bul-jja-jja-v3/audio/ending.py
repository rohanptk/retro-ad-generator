"""ending-B: the sung name, a hush while Milk hesitates, then the tragic ballad comes back for the second breakdown and is cut dead for the moon. .venv-tts python ending.py ace_11"""
import os, sys, librosa, numpy as np, soundfile as sf
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out/music'); SR = 48000
rms = lambda y: np.sqrt((y[np.abs(y) > .02 * np.abs(y).max()] ** 2).mean())
a, _ = librosa.load(f'{M}/ending-A.wav', sr=SR); b, _ = librosa.load(f'{M}/{sys.argv[1]}.wav', sr=SR); a = a[SR // 2:]                    # sung syllables land 1.0, 1.4 and 1.9 s in
k = max(range(6, 13), key=lambda s: rms(b[s * SR:int((s + 1.7) * SR)])); b = b[k * SR:int((k + 1.7) * SR)] * rms(a) / rms(b) * .32; n = SR // 100; b[:n] *= np.linspace(0, 1, n); b[-SR // 20:] *= np.linspace(1, 0, SR // 20)
y = np.zeros(8 * SR); y[:len(a)] = a; i = int(4.5 * SR); y[i:i + len(b)] += b[:len(y) - i]; sf.write(f'{M}/ending-B.wav', y, SR); print('ballad from', k, 's')
