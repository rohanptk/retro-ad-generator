"""Closing music for shot s7: 1.5 s of the instrumental, then one sung pass of the name with the singers brought forward.
.venv-hindi python productions/005-bul-jja-jja/audio/ending.py song_44 2.22 A      -> out/music/ending-A.wav  (take, second where the name starts, label)"""
import sys, numpy as np, soundfile as sf, librosa, torch
from pathlib import Path
from demucs.pretrained import get_model
from demucs.apply import apply_model
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "kit")); import synth as s
SR = s.SR; M = Path(__file__).parent / "out/music"; take, at, label = sys.argv[1], float(sys.argv[2]), sys.argv[3]; bed = sys.argv[4] if len(sys.argv) > 4 else "ace_11"
y, _ = librosa.load(M / f"{take}.wav", sr=44100, mono=False); y = np.atleast_2d(y); y = np.vstack([y, y])[:2]
m = get_model("htdemucs").cuda().eval(); t = torch.tensor(y).float(); r = t.mean(0)
o = apply_model(m, ((t - r.mean()) / r.std())[None].cuda(), shifts=2)[0].cpu() * r.std() + r.mean(); i = m.sources.index("vocals")
vox, band = (librosa.resample(k.mean(0).numpy(), orig_sr=44100, target_sr=SR)[round(at * SR):][:2 * SR] for k in (o[i], o.sum(0) - o[i]))
rms = lambda z: np.sqrt((z[np.abs(z) > .05 * np.abs(z).max()] ** 2).mean())
vox = s.filt(vox, "high", 140); vox = vox + .6 * s.filt(vox, "high", 2500); sung = vox / rms(vox) * .2 + band / rms(band) * .1
b, _ = librosa.load(M / f"{bed}.wav", sr=SR); b = b[4 * SR:][:round(1.5 * SR)]; b = b / rms(b) * .08   # two bars in, at 120 bpm
n = SR // 50; b[-n:] *= np.linspace(1, 0, n); sung[:n] *= np.linspace(0, 1, n); sung[-SR // 5:] *= np.linspace(1, 0, SR // 5)
z = np.concatenate([b, sung]); sf.write(M / f"ending-{label}.wav", z * .8 / np.abs(z).max(), SR); print(label, len(z) / SR, "s")
