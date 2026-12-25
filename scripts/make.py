"""Approved script -> finished videos, all heavy work on Google Colab. One light command that can be left alone:

  .venv-tts/Scripts/python scripts/make.py productions/<ad> [--from STAGE] [--only STAGE] [--keep]        or  --selftest
Stages: voices, music, sound, 3d, video, checks. A stage is skipped while everything it reads is unchanged, so the same command goes on where it stopped.
--from S: skip the stages before S and do S again even if nothing changed. --only S: do just S, again. --keep: do not give the Colab machine back at the end.
"take" on a line or on the music pins it: a pinned voice take is never remade or replaced; if a check doubts it, the report says so and the run goes on.
Other lines that are misheard in the mix or have a sound fault get new takes, 3 rounds at most, then the run stops: listen, pin a take, run again.
Needs in the ad folder: scenes.js, and for 3D a render3d.sh with LAST=([s1]=59 ...) like ad 005 v3. Shots missing from LAST have no 3D. A shot that has
empty frames on purpose: the comment "# blank ok: s7" in render3d.sh.
Result: productions/<ad>/out/<ad without its number>-captions.mp4 and -no-captions.mp4, and out/report.md. Notes and hashes: out/make/.
"""
import argparse, ast, difflib, hashlib, json, os, re, shutil, struct, subprocess as sp, sys, time, traceback, zlib
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "kit"))
from ad import read, script_id
STAGES = ["voices", "music", "sound", "3d", "video", "checks"]
TAKES, ROUNDS, HOURS, PAUSE = 8, 3, 3, 60
PY = ".venv-tts/Scripts/python"
say = lambda *a: print("[make]", *a, flush=True)
sha = lambda b: hashlib.sha256(b if isinstance(b, bytes) else json.dumps(b, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]
without = lambda d, *keys: {k: v for k, v in d.items() if k not in keys}


class Stop(Exception): "the run cannot go on; the text says why"


def gpu(*argv):
    """bash scripts/gpu.sh ..., always on Colab. Waits up to 3 h for a free machine or for the network. -> (exit code, output)"""
    env = {k: v for k, v in os.environ.items() if k != "HEAVY"} | {"POWER": "battery", "PYTHONIOENCODING": "utf-8"}; t = time.time()
    while True:   # the full path, because plain "bash" can be the Linux subsystem's on Windows
        p = sp.Popen([os.environ.get("GIT_BASH", r"C:\Program Files\Git\bin\bash.exe"), "scripts/gpu.sh", *argv], cwd=ROOT, env=env, stdout=sp.PIPE, stderr=sp.STDOUT, encoding="utf8", errors="replace"); out = ""
        for line in p.stdout: out += line; print(line, end="", flush=True)
        if not p.wait() or not re.search("gave no GPU|No contact with Colab", out): return p.returncode, out
        if time.time() - t > HOURS * 3600: raise Stop(f"Colab had no free machine or no contact for {HOURS} h. Run the same command later")
        say("Colab is not available, trying again"); time.sleep(PAUSE)


def blank(f):
    """One flat colour, or fully transparent."""
    if f.stat().st_size > 200_000: return False
    b, i, data = f.read_bytes(), 8, b""
    while i < len(b): n = struct.unpack(">I", b[i:i + 4])[0]; data += b[i + 8:i + 8 + n] * (b[i + 4:i + 8] == b"IDAT"); i += n + 12
    return np.count_nonzero(np.bincount(np.frombuffer(zlib.decompress(data), np.uint8))) <= 9   # 5 PNG row codes and one colour


def clear(l, heard):
    """Do at least half of the listens have every word of the line? A word counts with 60% of its letters: Whisper spells loanwords freely, so read the report too."""
    from voice import reading
    say_as = l["text"] if l["lang"] == "en" else l.get("say", l["text"]); flat = lambda s: reading(s, l["lang"]).replace(" ", "")
    words = [w for w in map(flat, say_as.split()) if w]; want = "".join(words); good = 0
    for text, n in heard.items():
        got = flat(text); hit = np.zeros(len(want))
        for a, _, size in difflib.SequenceMatcher(None, want, got, False).get_matching_blocks(): hit[a:a + size] = 1
        ends = np.cumsum([0] + [len(w) for w in words]); good += n * (min(hit[a:b].mean() for a, b in zip(ends, ends[1:])) >= .6 and 2 * hit.sum() / (len(want) + len(got)) >= .75)
    return good * 2 >= sum(heard.values())


class Make:
    def __init__(self, folder):
        self.dir = Path(folder).resolve(); self.rel = self.dir.relative_to(ROOT).as_posix(); self.doc = d = read(self.dir / "lines.json"); self.A = self.dir / "audio/out"; self.T = self.A / "takes/custom"; self.box = self.dir / "out/make"
        if d.get("approved") != script_id(d): raise SystemExit(f"STOP: the user has not approved this script. Show it with: python kit/ad.py show {folder}")
        self.box.mkdir(parents=True, exist_ok=True); f = self.box / "state.json"
        self.S = read(f) if f.exists() else {}
        for k in ("done", "made", "music", "rejected", "takes", "shots", "notes"): self.S.setdefault(k, {})
        self.voiced = [l for l in d["lines"] if l["voice"]]; self.pins = {l["id"]: l["take"].partition("@")[0] for l in self.voiced if l.get("take")}
        self.vibe = f"vibes/{d['vibe']}/vibe.json"; self.finals = {v: f"{self.rel}/out/{re.sub(r'^[0-9]+-', '', self.dir.name)}-{v}.mp4" for v in ("captions", "no-captions")}
        start = {}
        for l in d["lines"]: start[l["shot"]] = min(l["start"], start.get(l["shot"], 1e9))
        self.length = {s: min([x for x in start.values() if x > a], default=d["frames"]) - a for s, a in start.items()}
        self.force = False; self.times = {}

    def save(self): t = self.box / "state.part"; t.write_text(json.dumps(self.S, ensure_ascii=False, indent=1), "utf8"); os.replace(t, self.box / "state.json")
    def note(self, stage, text): say(text); self.S["notes"].setdefault(stage, []).append(text)

    def job(self, name, body, key):
        """One Colab job. Its file name holds what it was made from, so gpu.sh picks up an interrupted job only if nothing changed."""
        text = f'''set -eo pipefail
D={self.rel}; O=$D/out; V=$D/audio/out; export HF_HOME=models; mkdir -p $O/make
check() {{ n=$O/make/$1.txt; shift; "$@" > $n 2>&1 || echo "exit $?" >> $n; cat $n; }}   # a check that finds something does not end the job
{body}
'''
        f = self.box / f"{name}-{sha([text, key])}.sh"; f.write_text(text, "utf8", newline="\n"); code, out = gpu("bash", f.relative_to(ROOT).as_posix())
        if code: raise Stop(f"{name} failed with exit code {code}: " + " | ".join(out.strip().splitlines()[-4:])[-600:])
        f.unlink()

    def result(self, name):
        t = (self.box / f"{name}.txt").read_text("utf8", "replace")
        if "Traceback" in t: raise Stop(f"the check {name} crashed: " + t.strip().splitlines()[-1])
        return t

    # ---------- what each stage reads, and what must be there after it ----------
    def files(self, s):
        A = f"{self.rel}/audio/out"; base = ["kit/ad.py", "languages.json", self.vibe]
        if s == "voices": return base + ["kit/voice.py"] + [v for d in (self.doc.get("voice", {}), *self.doc.get("styles", {}).values()) for k, v in d.items() if k in ("guide", "tone")] + [f"{A}/takes/custom/{t}.wav" for t in self.pins.values()]
        if s == "music": return base + ["kit/music.py"]
        if s == "sound": return base + ["kit/mix.py", "kit/synth.py", "scripts/check_audio.py", "scripts/check_voice.py"] + [f"{A}/voice/{l['id']}.wav" for l in self.voiced] + [f"{A}/music/{t}.wav" for _, t, _ in self.pieces()]
        if s == "video": return base + [f"{self.rel}/scenes.js", f"{A}/mix.wav", "kit/tape.py"] + [f.relative_to(ROOT).as_posix() for d in ("kit", f"vibes/{self.doc['vibe']}") for f in (ROOT / d).rglob("*") if f.suffix in (".js", ".mjs", ".html", ".json", ".ttf")] + \
            [f.relative_to(ROOT).as_posix() for q in self.length for f in (ROOT / self.doc.get("seq", {}).get(q, f"{self.rel}/blender/out/{q}")).glob("????.png")]
        if s == "checks": return [*self.finals.values(), *(f"scripts/check_{n}.py" for n in ("flash", "voice", "audio"))]

    def inputs(self, s):
        if s == "3d": return {q: self.shot_key(q) for q in self.last()}
        d = self.doc; part = {"voices": [without(d, "music", "then", "song", "fx", "frames", "approved", "lines"), [without(l, "duck", "sub", "delay", "caption") for l in self.voiced]], "music": [k for _, _, k in self.pieces()]}.get(s, without(d, "approved"))
        return {"lines.json": sha(part)} | {f: sha((ROOT / f).read_bytes()) for f in self.files(s) if (ROOT / f).is_file()}

    def there(self, s):
        A = self.A
        if s == "3d": return all(not self.faulty(q) for q in self.last())
        return all(f.is_file() for f in {"voices": [A / "voice.json", *(A / f"voice/{l['id']}.wav" for l in self.voiced)], "music": [A / f"music/{t}.wav" for _, t, _ in self.pieces()],
                                         "sound": [A / f"{n}.wav" for n in ("mix", "stem_voice", "stem_music", "stem_fx")], "video": [ROOT / f for f in self.finals.values()], "checks": []}[s])

    # ---------- stages ----------
    def voices(self):
        if lost := [t for t in self.pins.values() if not (self.T / f"{t}.wav").exists()]: raise Stop(f"pinned takes are missing in {self.T}: {', '.join(lost)}")
        code = sha((ROOT / "kit/voice.py").read_bytes()); d = self.doc   # a new take is needed when the words, the voice or the maker changed; not for timing
        key = {l["id"]: sha([without(l, "take", "start", "end", "duck", "sub", "delay", "caption", "pause", "shot"), l["end"] - l["start"] > 2 * d["fps"], d.get("voice"), d.get("styles", {}).get(l.get("style")), code]) for l in self.voiced}
        todo = [i for i in key if i not in self.pins and (self.force or self.S["made"].get(i) != key[i] or not list(self.T.glob(f"{i}_*.wav")))]
        for i in todo:
            for f in self.T.glob(f"{i}_*.wav"): self.aside(f, "old")
            self.S["rejected"][i], self.S["takes"][i] = [], TAKES
        self.takes(todo); self.S["made"] |= {i: key[i] for i in todo}

    def aside(self, f, box): t = f.parents[1] / box / f.name; t.parent.mkdir(exist_ok=True); os.replace(f, t)

    def takes(self, ids):
        """New takes for these lines (none: only choose again). The voice model counts from 0 with fixed seeds, so rejected ones come back and are removed again."""
        venv = ".venv-hindi/Scripts/python" if read(ROOT / "languages.json")[self.doc["lang"]]["voice"]["engine"] == "chatterbox" else PY
        make = f"{venv} kit/voice.py gen $D --takes {max(self.S['takes'][i] for i in ids)} --only {','.join(ids)}\nrm -f {' '.join(f'$V/takes/custom/{t}.wav' for i in ids for t in self.S['rejected'][i])}\n" if ids else ""
        self.job("voices", make + f"{PY} kit/voice.py pick $D", self.inputs("voices"))

    def pieces(self):
        """(word for kit/music.py, take, what it is made from) for the music, the second piece and the sung chorus."""
        d = self.doc; made = lambda m: without(m, "take", "level", "stop", "shot", "from", "dt"); m = read(ROOT / self.vibe)["music"] | d.get("music", {})
        if "take" not in m: raise Stop('no music chosen: "music": {"take": "ace_11"} in lines.json')
        return [("", m["take"], made(m))] + [(w, d[w]["take"], [made(d[w]), [l["text"] for l in d["lines"] if l.get("sung")] if w == "song" else 0]) for w in ("then", "song") if "take" in d.get(w, {})]

    def music(self):
        code, run, keys = sha((ROOT / "kit/music.py").read_bytes()), [], {}
        for word, take, made in self.pieces():
            f = self.A / f"music/{take}.wav"; keys[word or "music"] = k = sha([take, made, code]); old = self.S["music"].get(word or "music"); seed = re.fullmatch(f"{word or 'ace'}_([0-9]+)", take)
            if f.exists() and (not seed or not self.force and old in (None, k)): continue   # chosen or cut by hand before this script came: keep
            if not seed: raise Stop(f"{f} is missing, and its name is not one that kit/music.py makes")
            if f.exists(): t = f.parent / "old" / f.name; t.parent.mkdir(exist_ok=True); os.replace(f, t)
            run.append(f".venv-music/Scripts/python kit/music.py $D {seed[1]} {word}")
        if run: self.job("music", "\n".join(run), self.inputs("music"))
        self.S["music"] |= keys

    def sound(self):
        ids = [l["id"] for l in self.voiced]
        for turn in range(1, ROUNDS + 1):
            chosen = {r["id"]: r for r in read(self.A / "voice.json")["chosen"]}; bad = {i: "no take fits its time slot" for i in ids if not chosen.get(i, {}).get("fits")}; other = []
            if not bad:
                self.job("sound", f"{PY} kit/mix.py $D\ncheck audio {PY} scripts/check_audio.py {' '.join(f'$V/voice/{i}.wav' for i in ids)} $V/stem_voice.wav $V/stem_music.wav $V/stem_fx.wav $V/mix.wav --lines $D/lines.json\ncheck voice {PY} scripts/check_voice.py $D/lines.json $V/mix.wav", self.inputs("sound"))
                bad = self.misheard("voice"); other = []
                for f, t, what in re.findall(r"^FAULT\s+(\S+)\s+([\d.]+)s\s+(.*)", self.result("audio"), re.M):
                    f = Path(f); i = f.stem if f.parent.name == "voice" else next((l["id"] for l in self.voiced if f.name == "stem_voice.wav" and l["start"] <= float(t) * self.doc["fps"] <= l["end"]), None)
                    if i: bad[i] = "; ".join([*([bad[i]] if i in bad else []), f"sound fault at {t}s: {what}"])
                    else: other.append(f"sound fault in {f.name} at {t}s: {what}")
            free = [i for i in bad if i not in self.pins]
            if not free: break
            say(f"round {turn}: " + "; ".join(f"{i} {bad[i]}" for i in free))
            if turn == ROUNDS: raise Stop(f"after {ROUNDS} rounds of takes these lines still fail: " + "; ".join(f"{i} ({chosen.get(i, {}).get('take', 'none')}): {bad[i]}" for i in free) + '. Listen, then pin the best with "take" in lines.json, or change "say"')
            for i in free:
                if i in chosen and (f := self.T / f"{chosen[i]['take']}.wav").exists(): self.S["rejected"].setdefault(i, []).append(f.stem); self.aside(f, "rejected")
                self.S["rejected"].setdefault(i, []); self.S["takes"][i] = self.S["takes"].get(i, TAKES) + TAKES
            self.save(); self.takes(free)
        for i in bad: self.note("sound", f"WARNING: {i} uses its pinned take {self.pins[i]}, but {bad[i]}")
        for t in other: self.note("sound", "WARNING: " + t)
        self.note("sound", f"round {turn}: takes " + ", ".join(f"{i}={chosen[i]['take']}" for i in ids))

    def misheard(self, name):
        text, bad = self.result(name), {}
        for l in self.voiced:
            m = re.search(rf"^{re.escape(l['id'])}\s.*?<- (\{{[^\n]*\}})$", text, re.M | re.S)   # a line's text can run over several rows
            if not m: raise Stop(f"check_voice gave no result for {l['id']}: " + text.strip()[-300:])
            heard = ast.literal_eval(m[1])
            if not clear(l, heard): bad[l["id"]] = "is heard as " + " / ".join(f"{k!r} x{n}" for k, n in heard.items())
        return bad

    def last(self):
        """Shot -> last 3D frame, from render3d.sh."""
        f = self.dir / "render3d.sh"
        if not f.exists():
            if (self.dir / "blender").exists(): raise Stop(f"{self.rel}/render3d.sh is missing")
            return {}
        m = re.search(r"LAST=\(([^)]*)\)", f.read_text("utf8"))
        if not m: raise Stop("render3d.sh has no LAST=([s1]=59 ...)")
        last = {s: int(n) for s, n in re.findall(r"\[(\w+)\]=(\d+)", m[1])}
        if wrong := [f"{s} ends at {n}, should be {self.length.get(s, 0) - 1}" for s, n in last.items() if n + 1 != self.length.get(s)]: raise Stop("render3d.sh does not match lines.json: " + "; ".join(wrong))
        return last

    def shot_key(self, s):
        """Everything a shot's frames depend on, with the Blender code of ads this one borrows from."""
        every, names = [d.name for d in (ROOT / "productions").iterdir() if d.is_dir()], [self.dir.name]; code = {"kit/b3d.py": sha((ROOT / "kit/b3d.py").read_bytes())}
        for n in names:
            for f in sorted((ROOT / "productions" / n / "blender").rglob("*")):
                if not f.is_file() or {"out", "__pycache__"} & set(f.relative_to(ROOT).parts[3:]): continue
                b = f.read_bytes(); code[f"{n}/{f.name}"] = sha(b)
                if f.suffix == ".py": names += [x for x in every if x not in names and re.search(rf"(?<![\w.-]){re.escape(x)}(?![\w.-])", b.decode("utf8", "replace"))]
        return sha([code, re.sub(r"LAST=\([^)]*\)", "", (self.dir / "render3d.sh").read_text("utf8")), self.length[s]])

    def faulty(self, s):
        """'' or what is wrong with a shot's frames."""
        ok = s in " ".join(re.findall(r"# blank ok: (.*)", (self.dir / "render3d.sh").read_text("utf8"))).split(); d = self.dir / "blender/out" / s; lost, empty = [], []
        for n in range(self.length[s]):
            f = d / f"{n:04d}.png"
            if not f.exists(): lost.append(n)
            elif not ok and blank(f): empty.append(n)
        return f"{s}: " + f"missing frames {lost[:9]} " * bool(lost) + f"blank frames {empty[:9]}" * bool(empty) if lost or empty else ""

    def three_d(self):
        for s in self.last():
            k = self.shot_key(s)
            if not self.force and self.S["shots"].get(s) == k and not self.faulty(s): say(f"3D {s}: up to date"); continue
            t = time.time(); self.S["shots"].pop(s, None); self.job(f"3d-{s}", f"bash {self.rel}/render3d.sh {s}", k)
            if why := self.faulty(s): raise Stop("3D " + why)
            self.S["shots"][s] = k; self.save(); say(f"3D {s}: {self.length[s]} frames in {time.time() - t:.0f} s")

    def video(self):   # the steps and encoder settings of ad 005 v3's build.sh
        self.job("video", f'''node kit/render.mjs $D --workers 4 --out $O/main.mp4
one() {{  # one <captions|no-captions> <layer> <final>
  node kit/render.mjs $D --layer $2 --workers 4 --out $O/$1.mov
  py -3.11 kit/tape.py $O/main.mp4 $O/$1-taped.mp4 --subs $O/$1.mov
  ffmpeg -v error -y -i $O/$1-taped.mp4 -i $V/mix.wav -map 0:v -map 1:a -c:v h264_nvenc -preset p7 -rc vbr -cq 19 -b:v 0 -maxrate 24M -bufsize 24M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart $3
}}
one captions subs {self.finals['captions']}; one no-captions nocaps {self.finals['no-captions']}''', self.inputs("video"))

    def checks(self):
        # full names, because gpu.sh sends a finished video only when the command names it
        self.job("checks", "\n".join(f'''check flash-{v} py -3.11 scripts/check_flash.py {f}
check voice-{v} {PY} scripts/check_voice.py $D/lines.json {f}
check audio-{v} {PY} scripts/check_audio.py {f} --lines $D/lines.json
check probe-{v} ffprobe -v error -show_entries stream=codec_type,nb_frames,duration,width,height -of json {f}
check loud-{v} ffmpeg -hide_banner -nostats -i {f} -vn -af ebur128=peak=true -f null -''' for v, f in self.finals.items()), self.inputs("checks"))
        fail = []; dur = self.doc["frames"] / self.doc["fps"]
        for v in self.finals:
            def row(what, ok, text): self.note("checks", f"{'ok  ' if ok else 'FAIL'} {v}, {what}: {text}"); fail.extend([] if ok else [f"{v} {what}"])
            t = self.result(f"flash-{v}"); m = re.search(r"worst second: (\d+)", t); row("flashing", m and int(m[1]) <= 3, t.strip()[:200])
            bad = self.misheard(f"voice-{v}"); free = [i for i in bad if i not in self.pins]; row("words", not free, "; ".join(f"{i}{' (pinned, please listen)' if i in self.pins else ''} {t}" for i, t in bad.items()) or "every line understood")
            t = self.result(f"audio-{v}"); row("sound faults", re.search("^(ok|planned) ", t, re.M) and "FAULT" not in t, "; ".join(re.findall(r"^FAULT\s+\S+\s+(.*)", t, re.M)) or "none")
            try: q = {x["codec_type"]: x for x in json.loads(self.result(f"probe-{v}"))["streams"]}; pic, snd = q["video"], q["audio"]
            except (ValueError, KeyError): row("length", False, "cannot read the video"); continue
            row("length", int(pic.get("nb_frames", 0)) == self.doc["frames"] and abs(float(snd["duration"]) - dur) < .1 and [pic["width"], pic["height"]] == [1080, 1920], f"{pic.get('nb_frames')} of {self.doc['frames']} frames, sound {float(snd['duration']):.2f} of {dur:.2f} s, {pic['width']}x{pic['height']}")
            t = self.result(f"loud-{v}"); t = t[t.rfind("Summary:"):]; I, P = re.search(r"I:\s+(-?[\d.]+) LUFS", t), re.search(r"Peak:\s+(-?[\d.]+) dBFS", t)
            row("loudness", I and P and abs(float(I[1]) + 14) <= 1 and float(P[1]) <= -1, f"{I[1]} LUFS, peak {P[1]} dB" if I and P else "not measured")
        if fail: raise Stop("the videos are made, but checks failed: " + ", ".join(fail))

    # ---------- the run ----------
    def run(self, first=None, only=None):
        todo = [only] if only else STAGES[STAGES.index(first or STAGES[0]):]
        if "music" in todo: self.pieces()
        if {"3d", "video"} & set(todo): self.last()   # find a mismatch before paying for anything
        if "video" in todo and not (self.dir / "scenes.js").exists(): raise Stop("scenes.js is missing")
        for s in todo:
            self.force = s in (first, only); t = time.time(); now = self.inputs(s)
            if not self.force and self.S["done"].get(s) == now and self.there(s): self.times[s] = "skipped, nothing changed"; say(f"{s}: {self.times[s]}"); continue
            say(f"{s}: start"); self.S["done"].pop(s, None)
            for x in STAGES[STAGES.index(s):]: self.S["notes"].pop(x, None)   # results of an older version
            try: {"3d": self.three_d}.get(s, getattr(self, s, None))()
            except BaseException: self.times[s] = f"FAILED after {(time.time() - t) / 60:.1f} min"; raise
            finally: self.save()
            if not self.there(s): raise Stop(f"{s} ended without an error, but its files are not here")
            # what the stage itself made counts as it is now; what a person may have changed meanwhile counts as it was
            self.S["done"][s] = now | {k: v for k, v in self.inputs(s).items() if "/out/" in k}; self.save(); self.times[s] = f"{(time.time() - t) / 60:.1f} min"; say(f"{s}: done in {self.times[s]}")

    def report(self, failed, before, after):
        v = self.A / "voice.json"; used = f"{before - after:.2f} (balance {before:.2f} -> {after:.2f})" if None not in (before, after) else "unknown"
        out = [f"# {self.dir.name}: {'FAILED' if failed else 'done'}", "", time.strftime("%Y-%m-%d %H:%M"), "", *([f"**Stopped because:** {failed}", ""] if failed else []), "## Stages (time includes waiting for a Colab machine)", *(f"- {s}: {self.times.get(s, 'not run')}" for s in STAGES), "", f"Colab units used: {used}", "", "## Takes",
               *(f"- {r['id']}: {r['take']}{' (pinned)' if r['id'] in self.pins else ''}, alone heard as {r.get('heard', '?')!r}" for r in (read(v)["chosen"] if v.exists() else [])), "", "## Results", *(f"- {t}" for s in STAGES for t in self.S["notes"].get(s, [])), "", "## Videos", *(f"- {f}" for f in self.finals.values() if (ROOT / f).exists())]
        (self.dir / "out/report.md").write_text("\n".join(out) + "\n", "utf8")


def units():
    m = re.search(r"Current balance: ([\d.]+)", gpu("status")[1]); return float(m[1]) if m else None


def main(argv):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("ad"); p.add_argument("--from", dest="first", choices=STAGES); p.add_argument("--only", choices=STAGES); p.add_argument("--keep", action="store_true"); a = p.parse_args(argv)
    if os.environ.get("HEAVY"): raise SystemExit("STOP: start make.py directly, not through gpu.sh. It is light and sends its own jobs to Colab")
    m = Make(a.ad); failed = before = after = None
    try: before = units(); m.run(a.first, a.only)
    except Stop as e: failed = str(e)
    except KeyboardInterrupt: failed = "interrupted from the keyboard"
    except Exception as e: traceback.print_exc(); failed = f"{type(e).__name__}: {e}"
    finally:
        try:
            # a job that was left running is dropped, because an unused machine costs units; a rerun makes it again
            if not a.keep and gpu("stop")[0] and gpu("stop", "--drop")[0]: say("WARNING: the Colab machine was NOT given back. Run: bash scripts/gpu.sh stop --drop")
            after = units()
        except Stop as e: say(f"WARNING: {e}")
        m.report(failed, before, after)
    say(f"STOP: {failed}" if failed else "done: " + ", ".join(m.finals.values())); say(f"report: {m.rel}/out/report.md"); return bool(failed)


# ---------- selftest: the real job scripts against pretend tools in a temporary project; nothing leaves the laptop ----------
FAKE = r'''
import json, os, re, struct, sys, zlib
from pathlib import Path
tool, a = sys.argv[1], sys.argv[2:]; C = json.loads(Path("control.json").read_text()); name = Path(a[0]).stem if a and a[0].endswith((".py", ".mjs")) else tool
if name == "tape" or a[:1] == ["-3.11"]: a = a[1:]; name = Path(a[0]).stem
open("log.txt", "a").write(" ".join([name, *a[1:]]) + "\n")
if name in C["fail"]: print("pretend failure"); sys.exit(1)
D = Path("productions/900-x"); V = D / "audio/out"; doc = json.loads((D / "lines.json").read_text("utf8")); lines = [l for l in doc["lines"] if l["voice"]]
def put(f, s): f = Path(f); f.parent.mkdir(parents=True, exist_ok=True); f.write_text(s)
if name == "voice" and a[1] == "gen":
    for i in a[a.index("--only") + 1].split(","):
        for k in range(int(a[a.index("--takes") + 1])): put(V / f"takes/custom/{i}_{k}.wav", f"{i}_{k}")
if name == "voice" and a[1] == "pick":
    chosen = []
    for l in lines:
        t = l.get("take") or min(V.glob(f"takes/custom/{l['id']}_*.wav"), key=lambda f: int(f.stem.split("_")[1])).stem; put(V / f"voice/{l['id']}.wav", t); chosen.append(dict(id=l["id"], take=t, fits=True, heard=""))
    put(V / "voice.json", json.dumps(dict(chosen=chosen)))
if name == "music": put(V / f"music/{'then' if 'then' in a else 'ace'}_{a[2]}.wav", str(C))
if name == "mix":
    for n in ("mix", "stem_voice", "stem_music", "stem_fx"): put(V / f"{n}.wav", "".join((V / f"voice/{l['id']}.wav").read_text() for l in lines) + str(doc["fx"]))
if name == "check_voice":
    for l in lines: wrong = (V / f"voice/{l['id']}.wav").read_text() in C["misheard"] or "all" in C["misheard"]; print(f"{l['id']:4} {l['text']}  <- { {'something else': 5, l['text']: 1} if wrong else {l['text'].replace(chr(10), ' '): 4, 'x': 2} }")
if name == "check_audio":
    hits = [f for f in a if f.endswith(".wav") and Path(f).read_text() in C["spike"]]; print("\n".join([f"FAULT    {f}  0.50s  click  20 dB" for f in hits] + [f"ok       {f}" for f in a if f.endswith(("wav", "mp4")) and f not in hits])); sys.exit(bool(hits))
if name == "check_flash": print("worst second: 1 flashes, from frame 0")
if name == "blender":
    n = 1080; row = lambda y: bytes([0]) + (bytes(4 * n) if a[0] in C["blank"] else bytes((x * y) % 251 for x in range(4 * n)))
    raw = zlib.compress(b"".join(row(y) for y in range(8))); part = lambda k, b: struct.pack(">I", len(b)) + k + b + bytes(4)
    for f in range(int(a[1]) + 1): t = D / f"blender/out/{a[0]}/{f:04d}.png"; t.parent.mkdir(parents=True, exist_ok=True); t.write_bytes(bytes(8) + part(b"IHDR", struct.pack(">II", n, 8) + bytes(5)) + part(b"IDAT", raw) + part(b"IEND", b""))
if name == "render": put(a[a.index("--out") + 1], "v")
if name == "tape": put(a[2], "v")
if name == "ffmpeg" and "ebur128=peak=true" in a: print("Summary:\n I: -14.0 LUFS\n Peak: -1.7 dBFS")
elif name == "ffmpeg": put(a[-1], (V / "mix.wav").read_text())
if name == "ffprobe": print(json.dumps(dict(streams=[dict(codec_type="video", nb_frames=str(doc["frames"]), width=1080, height=1920), dict(codec_type="audio", duration=str(doc["frames"] / 30))])))
'''
GPU = '''echo "gpu POWER=$POWER HEAVY=$HEAVY $*" >> log.txt
case "$1" in status) echo "Current balance: 50.25 compute units"; exit;; stop) exit;; esac
if [ -s busy ]; then sed -i 1d busy; echo "[heavy] STOP: Colab gave no GPU for 30 min."; exit 1; fi
PATH="$PWD/bin:$PATH" exec "$@"
'''


def selftest():
    global ROOT, PAUSE, HOURS
    import tempfile; real = Path(__file__).resolve().parents[1]; sys.dont_write_bytecode = True
    hi = lambda text, **k: dict(text=text, lang="hi") | k
    assert clear(hi("भैया!"), {"भईया": 6}) and clear(hi("पेश है,\nअसली घास!"), {"पेश है असली घास।": 3, "धन्यवाद": 3}) and clear(hi("फिर से प्रॉम्प्ट?"), {"फिर से प्राम्ट": 6})
    assert not clear(hi("बिल्कुल मुफ़्त, असली घास!"), {"बिल्कुल मुफ्त असली": 6}) and not clear(hi("घास"), {"खास": 6}) and not clear(hi("नहीं!"), {"नहीं": 2, "": 4})
    os.environ["HEAVY"] = "1"
    try: main(["x"]); raise AssertionError("must refuse inside gpu.sh")
    except SystemExit: del os.environ["HEAVY"]
    with tempfile.TemporaryDirectory() as d:
        ROOT = Path(d).resolve(); PAUSE = 0; ad = ROOT / "productions/900-x"
        def put(f, s): f = ROOT / f; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(s, "utf8", newline="\n")
        control = lambda **k: put("control.json", json.dumps(dict(fail=[], misheard=[], spike=[], blank=[]) | k)); log = lambda: (ROOT / "log.txt").read_text().splitlines()
        def go(*a):
            put("log.txt", ""); code = main([str(ad), *a]); l = log(); ran = [x for x in l if not x.startswith("gpu")]; assert all("POWER=battery HEAVY= " in x for x in l if x.startswith("gpu")); return code, ran, [x for x in l if "HEAVY= stop" in x], (ad / "out/report.md").read_text("utf8")
        def edit(f):
            doc = json.loads((ad / "lines.json").read_text("utf8")); f(doc); doc["approved"] = script_id(doc); put("productions/900-x/lines.json", json.dumps(doc))
        names = lambda ran: [x.split()[0] for x in ran]
        put("fake.py", FAKE); put("scripts/gpu.sh", GPU); control()
        for f, tool in {".venv-tts/Scripts/python": "tts", ".venv-hindi/Scripts/python": "hindi", ".venv-music/Scripts/python": "m", **{f"bin/{t}": t for t in ("node", "py", "ffmpeg", "ffprobe", "blender")}}.items(): put(f, f'#!/usr/bin/env bash\nexec "{Path(sys.executable).as_posix()}" fake.py {tool} "$@"\n'); (ROOT / f).chmod(0o755)
        for f in ("kit/ad.py", "kit/voice.py", "kit/music.py", "kit/mix.py", "kit/synth.py", "kit/tape.py", "kit/b3d.py", "kit/draw.js", "scripts/check_voice.py", "scripts/check_audio.py", "scripts/check_flash.py", "productions/900-x/scenes.js", "productions/900-x/blender/shots.py"): put(f, "1")
        put("languages.json", '{"hi": {"voice": {"engine": "chatterbox"}}}'); put("vibes/v/vibe.json", '{"music": {"bpm": 90, "caption": "c", "key": "D"}}')
        put("productions/900-x/render3d.sh", 'declare -A LAST=([s1]=2 [s2]=3)\nfor s in "$@"; do blender $s ${LAST[$s]}; done\n')
        put("productions/900-x/lines.json", json.dumps(dict(lang="hi", vibe="v", fps=30, frames=9, fx=[], music={"take": "ace_11"}, then={"take": "then_5", "shot": "s2", "caption": "sax"}, lines=[
            dict(id="l1", shot="s1", start=0, end=3, lang="hi", voice=True, text="पहला\nवाक्य", sub="1"), dict(id="l2", shot="s2", start=3, end=7, lang="hi", voice=True, text="दूसरा वाक्य", sub="2"), dict(id="l3", shot="s3", start=7, end=9, lang="hi", voice=False, text="x", sub="3")])))
        try: main([str(ad)]); raise AssertionError("must refuse an unapproved script")
        except SystemExit: pass
        edit(lambda doc: None)
        # everything, with a busy Colab first and a Blender that fails: stops there, machine given back
        control(fail=["blender"]); put("busy", "1\n1\n"); code, ran, stops, report = go()
        assert code and names(ran) == ["voice", "voice", "music", "music", "mix", "check_audio", "check_voice", "blender"] and len(stops) == 1 and "3d-s1 failed" in report and "music productions/900-x 5 then" in ran, (ran, report)
        # the same command goes on at the failed shot, then a rerun does nothing
        control(); code, ran, stops, report = go(); assert not code and names(ran)[:2] == ["blender", "blender"] and names(ran).count("render") == 3 and names(ran).count("check_flash") == 2 and "voice" not in names(ran) and len(stops) == 1, (ran, report)
        code, ran, stops, report = go(); assert not code and not ran and len(stops) == 1 and "0.00 (balance 50.25" in report, ran
        # an input changed: a new effect remakes the sound and what follows, not voices, music or 3D; one lost frame remakes one shot
        edit(lambda doc: doc["fx"].append({"snd": "ding"})); code, ran, *_ = go(); assert not code and not {"voice", "music", "blender"} & set(names(ran)) and names(ran)[0] == "mix" and "render" in names(ran), ran
        (ad / "blender/out/s2/0001.png").unlink(); code, ran, stops, _ = go("--keep"); assert not code and not stops and [x for x in ran if x.startswith("blender")] == ["blender 3"], ran
        # a misheard take and a take with a click are replaced; the others stay
        control(misheard=["l1_0"], spike=["l1_1"]); code, ran, _, report = go("--from", "sound"); assert not code and "l1: l1_2" in report and "l2: l2_0" in report and [x for x in ran if "gen" in x] == [f"voice gen productions/900-x --takes {n} --only l1" for n in (16, 24)], (ran, report)
        assert not (ad / "audio/out/takes/custom/l1_0.wav").exists() and (ad / "audio/out/takes/rejected/l1_0.wav").exists()
        # never right: three rounds, stop, nothing after it runs
        control(misheard=["all"]); code, ran, stops, report = go("--from", "sound"); assert code and names(ran).count("mix") == 3 and "render" not in names(ran) and "after 3 rounds" in report and len(stops) == 1, (ran, report)
        # pinned takes: never remade, a doubt becomes a warning
        control(); go(); edit(lambda doc: [l.update(take=f"{l['id']}_4") for l in doc["lines"] if l["voice"]]); control(misheard=["all"]); code, ran, _, report = go(); assert not code and not [x for x in ran if "gen" in x] and "l1: l1_4 (pinned)" in report and "WARNING: l1 uses its pinned take" in report and "please listen" in report, (ran, report)
        # blank frames are a fault, unless render3d.sh says so
        control(blank=["s1"]); code, ran, stops, report = go("--only", "3d"); assert code and "s1: blank frames [0, 1, 2]" in report and len(stops) == 1, report
        put("productions/900-x/render3d.sh", (ad / "render3d.sh").read_text() + "# blank ok: s1\n"); assert not go("--only", "3d")[0]
        # no machine for too long
        put("busy", "1\n"); HOURS = 0; control(); code, _, stops, report = go("--only", "voices"); assert code and "no free machine" in report and len(stops) == 1
    print("selftest passed")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8", errors="replace"); sys.exit(selftest() if sys.argv[1:] == ["--selftest"] else main(sys.argv[1:]))
