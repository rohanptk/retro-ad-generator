"""Voice takes for every voiced line in lines.json.  Run with .venv-tts:

  python voice.py gen design|custom|voicevox [--takes N] [--only l6,l8]   -> out/takes/<engine>/<line>_<n>.wav
  python voice.py pick [--force l10=custom/l10_k10@1.12] [--device cpu]       -> out/voice/<line>.wav, out/voice.json
"""
import argparse, difflib, json, os, re, subprocess as sp, sys, time, urllib.parse, urllib.request
from pathlib import Path
import librosa, numpy as np, soundfile as sf

HERE = Path(__file__).resolve().parent
os.environ.setdefault("HF_HOME", str(HERE.parents[2] / "models"))
DOC = json.loads((HERE.parent / "lines.json").read_text(encoding="utf8"))
FPS = DOC["fps"]
LINES = [l for l in DOC["lines"] if l["voice"]]
TAKES = HERE / "out/takes"
LANG = {"ja": "Japanese", "zh-Hant": "Chinese", "ko": "Korean", "en": "English"}
MAX_TEMPO = 1.15

VOICE = ("Adult male announcer in his forties, bright, brassy, slightly raspy tenor voice, hosting a frantic 1980s "
         "Japanese TV-shopping commercial. Hysterically excited, shouting at the top of his lungs, very fast tempo, "
         "exaggerated pitch swings, punchy attack on every word, no pauses.")
MOOD = {"l1": "Alarmed, like breaking news.", "l2": "Comically exhausted wail, still loud.", "l3": "Bursting with joy, rising pitch.",
        "l4": "Heroic battle cry.", "l5": "Panicked scream, extremely fast.", "l5k": "Panicked, extremely fast, words run together.",
        "l6": "Announcing a jackpot, as fast as possible, no pause.", "l7": "Joyful invitation, shouting outdoors.",
        "l10": "Grand, confident final slogan, clear words, triumphant ending."}
ACCENT = "Speaks English with a very strong Japanese accent, like a proud retro Japanese TV announcer."
SPEAKER = {"ja": "Ono_Anna", "en": "Ono_Anna", "zh-Hant": "Vivian", "ko": "Sohee"}
VOICEVOX_STYLE = ("玄野武宏", "喜び")  # credit "VOICEVOX:玄野武宏" if used


def slot(l): return (l["end"] - l["start"]) / FPS
def spoken(l):
    t = l.get("say", l["text"])
    return t if slot(l) > 2 else t.replace("、", "")  # a comma costs ~0.3 s, too much in a short slot


def trim(y, sr, top_db=38):
    a, b = librosa.effects.trim(y, top_db=top_db, frame_length=512, hop_length=128)[1]
    y = y[max(0, a - int(.01 * sr)):b + int(.03 * sr)].copy()
    keep, last = [], 0  # shorten pauses inside the line to 60 ms
    for a, b in librosa.effects.split(y, top_db=top_db, frame_length=512, hop_length=128):
        keep.append(y[max(last, a - int(.06 * sr)):b]); last = b
    y = np.concatenate(keep + [y[last:]])
    n = int(.005 * sr); y[:n] *= np.linspace(0, 1, n); n = int(.02 * sr); y[-n:] *= np.linspace(1, 0, n)
    return y


def gen(engine, n, only):
    out = TAKES / engine; out.mkdir(parents=True, exist_ok=True)
    lines = [l for l in LINES if not only or l["id"] in only]
    if engine == "voicevox":
        def call(path, data=None, **q):
            r = urllib.request.Request(f"http://127.0.0.1:50021/{path}?{urllib.parse.urlencode(q)}", data=data, headers={"Content-Type": "application/json"}, method="GET" if path == "speakers" else "POST")
            return urllib.request.urlopen(r).read()
        sid = next(s["id"] for c in json.loads(call("speakers")) if c["name"] == VOICEVOX_STYLE[0] for s in c["styles"] if s["name"] == VOICEVOX_STYLE[1])
        for l in lines:
            if l["lang"] != "ja": continue
            for k in range(n):
                q = json.loads(call("audio_query", b"", text=spoken(l), speaker=sid))
                q.update(speedScale=1.1 + .12 * k, intonationScale=1.6, pitchScale=.03)
                (out / f"{l['id']}_{k}.wav").write_bytes(call("synthesis", json.dumps(q).encode(), speaker=sid))
        return
    import torch
    from huggingface_hub import snapshot_download
    from qwen_tts import Qwen3TTSModel
    name = {"design": "VoiceDesign", "custom": "CustomVoice"}[engine]
    m = Qwen3TTSModel.from_pretrained(snapshot_download(f"Qwen/Qwen3-TTS-12Hz-1.7B-{name}"), device_map="cuda:0", dtype=torch.bfloat16, attn_implementation="sdpa")
    t0 = time.time()
    for l in lines:
        mood = MOOD.get(l["id"], "")
        ins = f"{VOICE} {mood}" if engine == "design" else f"Hysterically excited 1980s TV-shopping announcer, shouting, very fast. {mood}"
        # an English line is spoken by the Japanese announcer: k = katakana "say" text, e = plain English plus an accent instruction
        kinds = [("", spoken(l), LANG[l["lang"]], ins)] if l["lang"] != "en" else [("k", spoken(l), "Japanese", ins), ("e", l["text"], "English", f"{ins} {ACCENT}")]
        for tag, text, lang, ins in kinds:
            for b in range(0, n, 4):  # 4 at a time stays inside 8 GB
                c = min(4, n - b); torch.manual_seed(1000 + b + sum(map(ord, l["id"] + tag)))
                kw = dict(text=[text] * c, language=[lang] * c, instruct=[ins] * c, max_new_tokens=60)
                wavs, sr = m.generate_voice_design(**kw) if engine == "design" else m.generate_custom_voice(speaker=[SPEAKER[l["lang"]]] * c, **kw)
                for k, w in enumerate(wavs): sf.write(out / f"{l['id']}_{tag}{b + k}.wav", w, sr)
    print(f"{engine}: {time.time() - t0:.0f}s, peak VRAM allocated {torch.cuda.max_memory_allocated() / 2**30:.2f} GB, reserved {torch.cuda.max_memory_reserved() / 2**30:.2f} GB")


def reading(s, lang):
    """Text -> comparable sound string, so 百万/100万/ひゃくまん are equal."""
    if lang == "en": return re.sub(r"[^a-z ]", "", s.lower())
    s = re.sub(r"[%％]", "パーセント", s)
    s = re.sub(r"100万|1,?000,?000|百万", "ひゃくまん", s)
    s = re.sub(r"[\W_]", "", s)
    if lang == "ja":
        import pykakasi
        return "".join(x["hira"] for x in pykakasi.kakasi().convert(s))
    if lang.startswith("zh"):
        from pypinyin import lazy_pinyin, Style
        return " ".join(lazy_pinyin(s, style=Style.TONE3))
    return s


def pick(engines, force, device):
    import whisper
    w = whisper.load_model("large-v3-turbo", device=device)
    rows, cache_file = [], TAKES / "heard.json"
    cache = json.loads(cache_file.read_text(encoding="utf8")) if cache_file.exists() else {}
    for l in LINES:
        want = reading(l["text"] if l["lang"] == "en" else spoken(l), l["lang"])
        for f in sorted(p for e in engines for p in (TAKES / e).glob(f"{l['id']}_*.wav")):
            key = f"{f.parent.name}/{f.stem}@{f.stat().st_mtime_ns}@{spoken(l)}"
            if key in cache:
                rows.append(cache[key] | {"slot": round(slot(l), 3)}); continue
            y, sr = librosa.load(f, sr=None, mono=True); y = trim(y, sr)
            if len(y) / sr > slot(l) * MAX_TEMPO * 1.08: continue  # can never fit
            pad = np.pad(librosa.resample(y, orig_sr=sr, target_sr=16000), (4800, 8000)).astype("float32")
            r = w.transcribe(pad, language=l["lang"][:2], temperature=0, condition_on_previous_text=False)
            f0 = librosa.pyin(y, fmin=80, fmax=900, sr=sr)[0]; f0 = f0[~np.isnan(f0)]
            rows.append(dict(id=l["id"], take=f"{f.parent.name}/{f.stem}", dur=round(len(y) / sr, 3), slot=round(slot(l), 3), heard=r["text"].strip(),
                             match=round(difflib.SequenceMatcher(None, want, reading(r["text"], l["lang"])).ratio(), 2),
                             f0=round(float(np.median(f0))) if len(f0) else 0, range_st=round(float(12 * np.log2(np.percentile(f0, 95) / np.percentile(f0, 5))), 1) if len(f0) else 0))
            cache[key] = rows[-1]; cache_file.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf8")
    out = HERE / "out/voice"; out.mkdir(parents=True, exist_ok=True)
    # one narrator: prefer takes near the median pitch of the well-transcribed ones
    good = [r["f0"] for r in rows if r["match"] >= .9 and r["f0"]]
    centre = float(np.median(good)) if good else 0
    chosen = []
    for l in LINES:
        c = [r for r in rows if r["id"] == l["id"]]
        if not c:
            print(l["id"], "NO TAKE FITS: generate more or widen its slot"); continue
        for r in c:
            r["tempo"] = round(max(1, r["dur"] / (r["slot"] - .02)), 3)
            off = abs(12 * np.log2(r["f0"] / centre)) if r["f0"] and centre else 12
            r["score"] = round(r["match"] * 100 - 60 * max(0, r["tempo"] - 1) - (100 if r["tempo"] > MAX_TEMPO else 0) + .7 * min(r["range_st"], 16) - 1.5 * off, 1)
        want_take, _, speed = force.get(l["id"], "").partition("@")
        best = next((r for r in c if r["take"] == want_take), None) or max(c, key=lambda r: r["score"])
        y, sr = librosa.load(TAKES / f"{best['take']}.wav", sr=None, mono=True)
        tmp = out / "_trim.wav"; sf.write(tmp, trim(y, sr), sr)
        t = min(max(best["tempo"], float(speed or 1)), MAX_TEMPO)
        sp.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", (f"atempo={t}," if t > 1 else "") + "aresample=48000", out / f"{l['id']}.wav"], check=True); tmp.unlink()
        best["final_dur"] = round(sf.info(out / f"{l['id']}.wav").duration, 3); best["fits"] = best["final_dur"] <= best["slot"]
        chosen.append(best)
        print(l["id"], best["take"], repr(best["heard"]), "match", best["match"], "dur", best["dur"], "->", best["final_dur"], "/", best["slot"], "x", t, "f0", best["f0"], "" if best["fits"] else "OVERRUN")
    (HERE / "out/voice.json").write_text(json.dumps(dict(chosen=chosen, takes=rows), ensure_ascii=False, indent=1), encoding="utf8")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    p = argparse.ArgumentParser(); s = p.add_subparsers(dest="cmd", required=True)
    g = s.add_parser("gen"); g.add_argument("engine", choices=["design", "custom", "voicevox"]); g.add_argument("--takes", type=int, default=6); g.add_argument("--only", default="")
    k = s.add_parser("pick"); k.add_argument("--engine", default="custom"); k.add_argument("--force", default=""); k.add_argument("--device", default="cuda")
    a = p.parse_args()
    if a.cmd == "gen": gen(a.engine, a.takes, [x for x in a.only.split(",") if x])
    else: pick(a.engine.split(","), dict(x.split("=") for x in a.force.split(",") if x), a.device)
