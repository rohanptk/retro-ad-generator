"""Try takes inside the finished mix: .venv-tts python try.py l8=l8_30,l8_31 ...   prints how often Whisper hears each line (6 listens)."""
import json, os, re, subprocess as sp, sys
D = 'productions/005-bul-jja-jja-v3'; P = f'{D}/lines.json'; opts = dict(a.split('=') for a in sys.argv[1:]); opts = {k: v.split(',') for k, v in opts.items()}; py = sys.executable; keep = open(P, encoding='utf8').read(); env = os.environ | {'HF_HOME': 'models', 'PYTHONIOENCODING': 'utf-8'}
for r in range(max(map(len, opts.values()), default=1)):
    s = keep
    for k, v in opts.items(): s = re.sub(rf'("id": "{k}".*?"take": ")[^"@]*', rf'\g<1>{v[min(r, len(v) - 1)]}', s)
    open(P, 'w', encoding='utf8', newline='\n').write(s); print('---', {k: v[min(r, len(v) - 1)] for k, v in opts.items()}, flush=True)
    sp.run([py, 'kit/voice.py', 'pick', D], env=env, capture_output=True); sp.run([py, 'kit/mix.py', D], env=env, capture_output=True)
    print('\n'.join(l for l in sp.run([py, 'scripts/check_voice.py', P, f'{D}/audio/out/mix.wav'], env=env, capture_output=True, text=True, encoding='utf8').stdout.splitlines() if l.startswith('l')), flush=True)
