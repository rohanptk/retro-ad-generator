"""Voice takes for every voiced line in lines.json. Run with .venv-tts:

  python kit/voice.py gen productions/<ad> [--takes N] [--only l6,l8]      -> audio/out/takes/custom/<line>_<n>.wav
  python kit/voice.py pick productions/<ad> [--device cpu]                 -> audio/out/voice/<line>.wav, audio/out/voice.json
  python kit/voice.py selftest

Hindi: run gen with .venv-hindi and pick with .venv-tts. Its guide clips and settings come from "voice" in the ad's lines.json.
The speaker comes from languages.json, the style from the vibe, the mood of a line from "mood" in lines.json.
"take": "l10_k10@1.12" on a line forces that take and speed.
Hindi characters: "style": "hero" on a line uses the settings under "hero" in the ad's "styles" in place of those in "voice".
Several characters in one ad: "speaker": "Ryan" on a line uses another ready-made voice, "design": "Old woman, dry" invents one from the description.
Lines that share a character must have exactly the same "speaker" or "design" text.
"""
import argparse, difflib, json, os, re, subprocess as sp, sys, time, unicodedata
import librosa, numpy as np, soundfile as sf
from ad import Ad, ROOT

os.environ.setdefault("HF_HOME", str(ROOT / "models"))
MAX_TEMPO = 1.15


def cast(l): return l.get("design") or l.get("speaker") or l.get("style") or ""   # who speaks this line; empty = the ad's narrator
def pitch_centres(rows, who):
    """Usual pitch of each character, from its well-transcribed takes, so a grandmother is not judged against the announcer."""
    good = {}
    for r in rows:
        if r["match"] >= .9 and r["f0"]: good.setdefault(who[r["id"]], []).append(r["f0"])
    return {k: float(np.median(v)) for k, v in good.items()}


def slot(l): return (l["end"] - l["start"]) / AD.fps
def spoken(l):
    t = l.get("say", l["text"])
    return t if slot(l) > 2 else t.replace("、", "")  # a comma costs ~0.3 s, too much in a short slot


def drop_blip(y, sr):
    """Voice models sometimes leave a short thump after the last word: cut a sound under 0.12 s that follows 0.15 s or more of quiet."""
    h = sr // 100; e = np.sqrt((y[:len(y) // h * h].reshape(-1, h) ** 2).mean(1)); on = np.flatnonzero(e > e.max() * .05)
    gaps = np.flatnonzero(np.diff(on) > 15)
    return y[:(on[gaps[-1]] + 4) * h] if len(gaps) and on[-1] - on[gaps[-1] + 1] < 12 else y


def trim(y, sr, top_db=38, pause=.06):
    y = drop_blip(y, sr)
    a, b = librosa.effects.trim(y, top_db=top_db, frame_length=512, hop_length=128)[1]
    y = y[max(0, a - int(.01 * sr)):b + int(.03 * sr)].copy()
    keep, last = [], 0  # shorten pauses inside the line to 60 ms, or to "pause" seconds in lines.json
    for a, b in librosa.effects.split(y, top_db=top_db, frame_length=512, hop_length=128):
        keep.append(y[max(last, a - int(pause * sr)):b]); last = b
    y = np.concatenate(keep + [y[last:]])
    n = int(.005 * sr); y[:n] *= np.linspace(0, 1, n); n = int(.02 * sr); y[-n:] *= np.linspace(1, 0, n)
    return y


def asks(l):
    """What to ask the voice model for one line: (tag, text, language, instruction)."""
    ins = f"{AD.vibe['voice']} {l.get('mood', '')}"
    if l["lang"] != "en": return [("", spoken(l), AD.langs[l["lang"]]["voice"]["language"], ins)]
    # an English line is spoken by the lead announcer: k = "say" text in the lead language's letters, e = plain English plus an accent instruction
    accent = f"Speaks English with {AD.lead['accent']}, like a proud retro {AD.lead['name']} TV announcer."
    return [("k", spoken(l), AD.lead["voice"]["language"], ins), ("e", l["text"], "English", f"{ins} {accent}")]


def gen(n, only):
    TAKES.mkdir(parents=True, exist_ok=True)
    lines = [l for l in LINES if not only or l["id"] in only]
    who = {l["id"]: (AD.lead if l["lang"] == "en" else AD.langs[l["lang"]])["voice"] for l in lines}
    if {w["engine"] for w in who.values()} == {"chatterbox"}: return gen_chatterbox(n, lines)
    bad = [i for i, w in who.items() if w["engine"] != "qwen"]
    if bad: raise SystemExit(f"no voice engine here for {bad}")
    import torch
    from huggingface_hub import snapshot_download
    from qwen_tts import Qwen3TTSModel
    t0 = time.time(); m, kind = None, None
    for l in sorted(lines, key=lambda l: "design" in l):   # one model at a time fits in 8 GB
        need = "VoiceDesign" if "design" in l else "CustomVoice"
        if need != kind:
            m = None; torch.cuda.empty_cache(); kind = need
            m = Qwen3TTSModel.from_pretrained(snapshot_download(f"Qwen/Qwen3-TTS-12Hz-1.7B-{kind}"), device_map="cuda:0", dtype=torch.bfloat16, attn_implementation="sdpa")
        for tag, text, lang, ins in asks(l):
            for b in range(0, n, 4):  # 4 at a time stays inside 8 GB
                c = min(4, n - b); torch.manual_seed(1000 + b + sum(map(ord, l["id"] + tag)))
                if kind == "VoiceDesign": wavs, sr = m.generate_voice_design(text=[text] * c, language=[lang] * c, instruct=[f"{l['design']} {l.get('mood', '')}"] * c, max_new_tokens=60)
                else: wavs, sr = m.generate_custom_voice(speaker=[l.get("speaker") or who[l["id"]]["speaker"]] * c, text=[text] * c, language=[lang] * c, instruct=[ins] * c, max_new_tokens=60)
                for k, w in enumerate(wavs): sf.write(TAKES / f"{l['id']}_{tag}{b + k}.wav", w, sr)
    print(f"{time.time() - t0:.0f}s, peak VRAM allocated {torch.cuda.max_memory_allocated() / 2**30:.2f} GB")


def gen_chatterbox(n, lines):
    """"voice" in lines.json: guide (accent and rhythm), tone (sound, may be the same clip), blend (0-1, how much of tone's identity), exaggeration, cfg."""
    import torch
    from huggingface_hub import hf_hub_download as hub
    from safetensors.torch import load_file
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS, Conditionals, MTLTokenizer, S3Gen, T3, T3Cond, T3Config, VoiceEncoder
    HI, BASE, dev = "ResembleAI/Chatterbox-Multilingual-hi", "ResembleAI/chatterbox", "cuda"
    ve = VoiceEncoder(); ve.load_state_dict(torch.load(hub(BASE, "ve.pt"), weights_only=True))
    t3 = T3(T3Config.multilingual()); t3.load_state_dict(load_file(hub(HI, "t3_hi.safetensors")))
    s3 = S3Gen(); left = s3.load_state_dict(torch.load(hub(HI, "s3gen_v3.pt"), weights_only=True), strict=False)
    assert not left.unexpected_keys and set(left.missing_keys) <= {"tokenizer._mel_filters", "tokenizer.window"}, left   # these two are computed, not learned
    m = ChatterboxMultilingualTTS(t3.to(dev).eval(), s3.to(dev).eval(), ve.to(dev).eval(), MTLTokenizer(hub(HI, "grapheme_mtl_merged_expanded_v1.json")), dev)
    def clip(f): m.prepare_conditionals(ROOT / f); return m.conds
    clips = {}
    for l in lines:
        v = AD.doc["voice"] | (AD.doc["styles"][l["style"]] if "style" in l else {})
        for f in (v["guide"], v["tone"]): clips[f] = clips.get(f) or clip(f)
        g, t, b = clips[v["guide"]], clips[v["tone"]], v.get("blend", 0)
        cond = T3Cond(speaker_emb=b * t.t3.speaker_emb + (1 - b) * g.t3.speaker_emb, cond_prompt_speech_tokens=g.t3.cond_prompt_speech_tokens, emotion_adv=g.t3.emotion_adv).to(device=dev)
        for k in range(n):
            m.conds = Conditionals(cond, t.gen); torch.manual_seed(1000 + k + sum(map(ord, l["id"])))
            sf.write(TAKES / f"{l['id']}_{k}.wav", m.generate(spoken(l), l["lang"], exaggeration=v["exaggeration"], cfg_weight=v["cfg"])[0].numpy(), m.sr)
        print(l["id"], "done", flush=True)


# Whisper writes loanwords in either script
LOAN = {"prompting": "प्रॉम्प्टिंग", "prompt": "प्रॉम्प्ट", "wi-fi": "वाईफाई", "wifi": "वाईफाई", "battery": "बैटरी", "limit": "लिमिट", "computer": "कंप्यूटर", "25": "पच्चीस"}


def reading(s, lang):
    """Text -> comparable sound string, so 百万/100万/ひゃくまん are equal."""
    if lang == "en": return re.sub(r"[^a-z ]", "", s.lower())
    if lang == "hi":  # keep vowel signs: \W would delete them. Dots under letters and the two nasal marks vary in spelling, so level them
        s = s.lower()
        for k, v in LOAN.items(): s = s.replace(k, v)
        s = unicodedata.normalize("NFD", s).replace("\u093c", "").replace("\u0901", "\u0902")
        return re.sub(r"[^\u0900-\u0963\u0966-\u096f0-9a-z]", "", s)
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


def selftest():
    tone = lambda d: np.sin(np.arange(round(d * 24000)) * .06); gap = lambda d: np.zeros(round(d * 24000))
    assert len(drop_blip(np.concatenate([tone(1), gap(.25), tone(.08)]), 24000)) < 1.1 * 24000   # stray thump goes
    for y in (np.concatenate([tone(1), gap(.07), tone(.04)]), np.concatenate([tone(1), gap(.25), tone(.4)])): assert len(drop_blip(y, 24000)) == len(y)   # a final "t" and a real word stay
    y = np.concatenate([tone(1), gap(.5), tone(.5)]); assert 1.5 < len(trim(y, 24000)) / 24000 < 1.62 and 1.75 < len(trim(y, 24000, pause=.3)) / 24000 < 1.86
    assert reading("न Wi-Fi, न battery!", "hi") == reading("न वाई-फ़ाई न बैटरी।", "hi")
    assert reading("Prompting", "hi") == reading("प्रॉम्प्टिंग", "hi")
    assert reading("25 साल बाद", "hi") == reading("पच्चीस साल बाद…", "hi")
    assert reading("घास", "hi") != reading("घूस", "hi")
    rows = [dict(id=i, match=m, f0=f) for i, m, f in (("a", 1, 200), ("b", 1, 220), ("g", 1, 120), ("g", .3, 400))]
    assert pitch_centres(rows, {"a": "", "b": "", "g": "gran"}) == {"": 210, "gran": 120}   # characters stay apart, misheard takes do not count
    print("selftest passed")


def pick(device):
    import whisper
    w = whisper.load_model("large-v3-turbo", device=device)
    rows, cache_file = [], TAKES.parent / "heard.json"
    cache = json.loads(cache_file.read_text(encoding="utf8")) if cache_file.exists() else {}
    for l in LINES:
        want = reading(l["text"] if l["lang"] == "en" else spoken(l), l["lang"])
        for f in sorted(TAKES.glob(f"{l['id']}_*.wav")):
            key = f"{f.parent.name}/{f.stem}@{f.stat().st_mtime_ns}@{spoken(l)}" + (f"@{l['pause']}" if "pause" in l else "")
            if key in cache:
                rows.append(cache[key] | {"take": f.stem, "slot": round(slot(l), 3)}); continue
            y, sr = librosa.load(f, sr=None, mono=True); y = trim(y, sr, pause=l.get("pause", .06))
            if len(y) / sr > slot(l) * MAX_TEMPO * 1.08: continue  # can never fit
            pad = np.pad(librosa.resample(y, orig_sr=sr, target_sr=16000), (4800, 8000)).astype("float32")
            r = w.transcribe(pad, language=l["lang"][:2], temperature=0, condition_on_previous_text=False)
            f0 = librosa.pyin(y, fmin=80, fmax=900, sr=sr)[0]; f0 = f0[~np.isnan(f0)]
            rows.append(dict(id=l["id"], take=f.stem, dur=round(len(y) / sr, 3), slot=round(slot(l), 3), heard=r["text"].strip(),
                             match=round(difflib.SequenceMatcher(None, want, reading(r["text"], l["lang"])).ratio(), 2),
                             f0=round(float(np.median(f0))) if len(f0) else 0, range_st=round(float(12 * np.log2(np.percentile(f0, 95) / np.percentile(f0, 5))), 1) if len(f0) else 0))
            cache[key] = rows[-1]; cache_file.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf8")
    out = AD.out / "voice"; out.mkdir(parents=True, exist_ok=True)
    # prefer takes near the character's usual pitch
    centres = pitch_centres(rows, {l["id"]: cast(l) for l in LINES})
    chosen = []
    for l in LINES:
        c = [r for r in rows if r["id"] == l["id"]]
        if not c:
            print(l["id"], "NO TAKE FITS: generate more or widen its slot"); continue
        centre = centres.get(cast(l), 0)
        for r in c:
            r["tempo"] = round(max(1, r["dur"] / (r["slot"] - .02)), 3)
            off = abs(12 * np.log2(r["f0"] / centre)) if r["f0"] and centre else 12
            r["score"] = round(r["match"] * 100 - 60 * max(0, r["tempo"] - 1) - (100 if r["tempo"] > MAX_TEMPO else 0) + .7 * min(r["range_st"], 16) - 1.5 * off, 1)
        want_take, _, speed = l.get("take", "").partition("@")
        if want_take and all(r["take"] != want_take for r in c): raise SystemExit(f"{l['id']}: take {want_take} is missing or does not fit its slot")
        best = next((r for r in c if r["take"] == want_take), None) or max(c, key=lambda r: r["score"])
        y, sr = librosa.load(TAKES / f"{best['take']}.wav", sr=None, mono=True)
        tmp = out / "_trim.wav"; sf.write(tmp, trim(y, sr, pause=l.get("pause", .06)), sr)
        t = min(max(best["tempo"], float(speed or 1)), MAX_TEMPO)
        sp.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", (f"atempo={t}," if t > 1 else "") + "aresample=48000", out / f"{l['id']}.wav"], check=True); tmp.unlink()
        best["final_dur"] = round(sf.info(out / f"{l['id']}.wav").duration, 3); best["fits"] = best["final_dur"] <= best["slot"]
        chosen.append(best)
        print(l["id"], best["take"], repr(best["heard"]), "match", best["match"], "dur", best["dur"], "->", best["final_dur"], "/", best["slot"], "x", t, "f0", best["f0"], "" if best["fits"] else "OVERRUN")
    (AD.out / "voice.json").write_text(json.dumps(dict(chosen=chosen, takes=rows), ensure_ascii=False, indent=1), encoding="utf8")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    if sys.argv[1:] == ["selftest"]: raise SystemExit(selftest())
    p = argparse.ArgumentParser(); p.add_argument("cmd", choices=["gen", "pick"]); p.add_argument("ad")
    p.add_argument("--takes", type=int, default=6); p.add_argument("--only", default=""); p.add_argument("--device", default="cuda")
    a = p.parse_args(); AD = Ad(a.ad); LINES = [l for l in AD.lines if l["voice"]]; TAKES = AD.out / "takes/custom"
    if a.cmd == "gen": gen(a.takes, [x for x in a.only.split(",") if x])
    else: pick(a.device)
