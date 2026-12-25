"""What does Whisper hear for each spoken line in a finished video? Six listens per line, because one can be lucky.

  bash scripts/gpu.sh .venv-tts/Scripts/python scripts/check_voice.py <lines.json> <video>
"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kit")); from power import gate; gate()
import json, subprocess, collections, numpy as np, whisper
L = json.load(open(sys.argv[1], encoding="utf8")); w = whisper.load_model("large-v3-turbo")
raw = subprocess.run(["ffmpeg","-v","error","-i",sys.argv[2],"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True,check=True).stdout
y = np.frombuffer(raw, np.float32).copy()
for l in L["lines"]:
    if not l["voice"]: continue
    c = collections.Counter()
    for off in (-.15, -.05, .05):
        for beam in (None, 5):
            a, b = max(0, l["start"]/L["fps"]+off), l["end"]/L["fps"]+.05
            c[w.transcribe(y[int(a*16000):int(b*16000)], language=l["lang"][:2], temperature=0, beam_size=beam, condition_on_previous_text=False)["text"].strip()] += 1
    print(f"{l['id']:4} {l['text']}  <- {dict(c)}")
