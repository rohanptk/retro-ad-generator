"""Word times of voice takes: python onsets.py l3_* ...   (faster to read than to listen; used to place the words)"""
import glob, sys, os, librosa, numpy as np, whisper
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out/takes/custom'); m = whisper.load_model('turbo')
for p in [q for a in sys.argv[1:] for q in sorted(glob.glob(os.path.join(T, a + '.wav')))]:
    y, _ = librosa.load(p, sr=16000); r = m.transcribe(y, language='ko', word_timestamps=True); f0 = librosa.yin(y, fmin=70, fmax=500, sr=16000); e = librosa.feature.rms(y=y, frame_length=2048, hop_length=512)[0]; n = min(len(e), len(f0))
    print(os.path.basename(p)[:-4], f'{len(y)/16000:.2f}s f0 {np.median(f0[:n][e[:n] > .2 * e.max()]):.0f}', ' '.join(f"{w['word'].strip()}@{w['start']:.2f}-{w['end']:.2f}" for s in r['segments'] for w in s['words']), flush=True)
