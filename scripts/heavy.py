"""Runs a heavy command where the power is. Use it through: bash scripts/gpu.sh <command...>

Plugged in: on the laptop, one job at a time; unplugging freezes the job until the charger is back.
On battery: on Google Colab (L4, else T4 with high RAM, else T4). Changed files go up, results come back, the exit code is the job's own.
Interrupted (sleep, lost Wi-Fi, closed window)? The same command picks the running job up again.
  gpu.sh status     what is running       gpu.sh stop     give the Colab machine back (do this when an ad is finished)
                                               gpu.sh stop --drop     the same, and throw away a job that is still recorded
  .venv-colab-cli/Scripts/python scripts/heavy.py selftest
Second machine at once: LANE=cpu bash scripts/gpu.sh ... (also for status and stop), for drawing, tape and encodes. It has no GPU: Colab refuses a second GPU machine on this account (2026-12-25).
Each lane (cpu, cpu2 ...) has its own machine and queue; do not let two lanes write the same files.
First time on a new laptop: scripts/colab_login.py. Everything Colab needs to look like this laptop is in scripts/colab_setup.sh.
"""
import hashlib, json, os, re, shutil, subprocess as sp, sys, time, uuid, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import psutil
ROOT = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT / "kit"), str(ROOT / "scripts")]
import colab_remote as R, power
LANE = re.sub(r"\W", "", os.environ.get("LANE", ""))   # LANE=cpu: a second Colab machine beside the first, with its own queue
BOX = ROOT / ".colab" / LANE; STATE = BOX / "state.json"; NAME = "retro-ad" + ("-" + LANE if LANE else "")
KINDS = [[]] if LANE.startswith("cpu") else [["--gpu", "L4"], ["--gpu", "T4", "--high-mem"], ["--gpu", "T4"]]
CODE = ["kit", "scripts", "vibes", "languages.json"]
say = lambda *a: print("[heavy]", *a, flush=True)


class Lost(Exception): "the Colab machine is gone"
class NoContact(Exception): "Colab cannot be reached"


# ---------- laptop ----------
class Lock:
    """One job at a time. A lock whose owner no longer runs is cleared."""
    def __init__(self, path): self.path = Path(path)
    def holder(self):
        """The live process that has the lock, or None."""
        try: owner = int((self.path / "pid").read_text())
        except (OSError, ValueError): return None
        return owner if psutil.pid_exists(owner) else None
    def __enter__(self):
        told = False
        while True:
            try: self.path.mkdir(parents=True); (self.path / "pid").write_text(str(os.getpid())); return self
            except FileExistsError: pass
            try: owner = int((self.path / "pid").read_text())
            except (OSError, ValueError): owner = None
            if owner and not psutil.pid_exists(owner): shutil.rmtree(self.path, ignore_errors=True); continue
            if not told: say(f"waiting for the job in front (process {owner})"); told = True
            time.sleep(3)
    def __exit__(self, *a): shutil.rmtree(self.path, ignore_errors=True)


def run_local(argv, state=power.state, every=3):
    import win32api, win32con, win32job
    env = {k: v for k, v in os.environ.items() if k != "MSYS_NO_PATHCONV"} | {"HEAVY": "1"}
    box = win32job.CreateJobObject(None, "")     # Windows' own process group: catches every child, and ends them if this script dies
    info = win32job.QueryInformationJobObject(box, win32job.JobObjectExtendedLimitInformation)
    info["BasicLimitInformation"]["LimitFlags"] = win32job.JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
    win32job.SetInformationJobObject(box, win32job.JobObjectExtendedLimitInformation, info)
    p = sp.Popen([os.environ["GIT_BASH"], R.script(BOX / f"run-{os.getpid()}.sh", argv)], env=env, creationflags=4)   # 4: starts frozen, so no child can slip out of the group
    win32job.AssignProcessToJobObject(box, win32api.OpenProcess(win32con.PROCESS_ALL_ACCESS, False, p.pid)); psutil.Process(p.pid).resume()
    frozen = {}
    def freeze():
        while new := set(win32job.QueryInformationJobObject(box, win32job.JobObjectBasicProcessIdList)) - set(frozen):   # again until no new child appears
            for pid in new:
                try: frozen[pid] = psutil.Process(pid); frozen[pid].suspend()
                except psutil.Error: frozen[pid] = None
    while True:
        try: code = p.wait(every); (BOX / f"run-{os.getpid()}.sh").unlink(); return code
        except sp.TimeoutExpired: pass
        on_battery = state() == "battery"
        if on_battery and not frozen: freeze(); say("unplugged: job PAUSED until the charger is back")
        elif frozen and not on_battery:
            for q in frozen.values():
                try: q and q.resume()
                except psutil.Error: pass
            frozen.clear(); say("charger is back: job continues")


# ---------- talking to Colab ----------
def cli(*a, stdin=None, timeout=400):
    try: r = sp.run([sys.executable, "-m", "colab_cli.cli", "--config", str(BOX / "sessions.json"), *a], input=stdin or "", capture_output=True, encoding="utf8", errors="replace", timeout=timeout,
                    env=os.environ | {"PYTHONIOENCODING": "utf-8", "COLAB_CLI_ASSIGN_RETRIES": "0"})
    except sp.TimeoutExpired: return 1, "timed out"
    return r.returncode, r.stdout + r.stderr


def patient(what, *a, **k):
    """A CLI call that rides out short network trouble."""
    for wait in (5, 15, 30, 60, 120, 300, 0):
        code, out = cli(*a, **k)
        if code == 0: return out
        if f"'{NAME}' not found" in out: raise Lost("it no longer exists")
        if "authorization code" in out: raise SystemExit("[heavy] Colab sign-in needed: .venv-colab-cli/Scripts/python scripts/colab_login.py")
        say(f"{what} failed, trying again: {out.strip()[-200:]}"); time.sleep(wait)
    raise NoContact(what)


def ask(name, *args):
    """Call a function of colab_remote.py on the machine."""
    code = f"import sys, json; sys.path.insert(0, '/content')\nimport colab_remote as R\nR.call({name!r}, json.loads({json.dumps(args)!r}))"
    out = patient(name, "exec", "-s", NAME, "--timeout", "300", stdin=code)
    if "@@" not in out:
        if "ModuleNotFoundError" in out: raise Lost("helper missing")
        raise RuntimeError(f"{name} on Colab: {out[-1500:]}")
    return json.loads(out.rsplit("@@", 1)[1].splitlines()[0])


def machine(state=power.state, pause=300):
    """Use the live machine or get a new one. None: the charger came back while waiting."""
    if (BOX / "sessions.json").exists() and f"'{NAME}' not found" not in cli("status", "-s", NAME)[1]:
        try: ask("hello"); return True
        except (Lost, RuntimeError): cli("stop", "-s", NAME)
    for turn in range(7):
        for kind in KINDS:
            t = time.time(); code, out = cli("new", "-s", NAME, *kind)
            if "authorization code" in out: raise SystemExit("[heavy] Colab sign-in needed: .venv-colab-cli/Scripts/python scripts/colab_login.py")
            if code == 0:
                patient("upload", "upload", "-s", NAME, R.__file__, "content/colab_remote.py")
                patient("start", "exec", "-s", NAME, stdin="import sys; sys.path.insert(0, '/content')\nimport colab_remote as R; R.watch()")
                h = ask("hello"); say(f"Colab machine ready in {time.time() - t:.0f}s: {h['gpu']}, {h['ram_gb']} GB RAM"); return True
            say(f"no {' '.join(kind[1:])}: {out.strip().splitlines()[-1][:160] if out.strip() else code}")
        if turn == 6: break
        say("no graphics machine free, trying again in 5 min")
        for _ in range(max(1, pause // 5)):
            time.sleep(min(5, pause))
            if state() != "battery": return None
    raise SystemExit("[heavy] STOP: Colab gave no GPU for 30 min. Nothing ran on battery. Plug in, or run the same command later.")


# ---------- files ----------
def scope(argv, cwd):
    """Which ads a command touches and what it reads: the command itself, the shell scripts it names, and the ones those name."""
    blob, done = " ".join(argv) + "\n" + Path(cwd).as_posix(), set()
    while True:
        ads = sorted(a for a in set(re.findall(r"productions/([\w.-]+)", blob)) if (ROOT / "productions" / a).is_dir())
        # by name only, because scripts write paths as $X/build.sh; a namesake in another of these folders costs at most some extra upload
        new = {f for n in set(re.findall(r"[\w.-]+\.sh\b", blob)) for d in (Path(cwd), ROOT / "scripts", *(ROOT / "productions" / a for a in ads)) for f in [d / n] if f.is_file()} | {f for a in argv if a.endswith(".sh") for f in [Path(cwd) / a] if f.is_file()}
        if not (new := {f.resolve() for f in new} - done): break
        done |= new; blob += "\n" + "\n".join(f.read_text("utf8", "replace") for f in new)
    return ads, blob, "render.mjs" in blob


def tracked(folders):
    """What git tracks or would track: no secrets, models or renders."""
    out = sp.run(["git", "ls-files", "-coz", "--exclude-standard", "--", *folders], cwd=ROOT, capture_output=True, check=True).stdout.decode("utf8")
    return {n for n in out.split("\0") if n and (ROOT / n).is_file() and Path(n).name != ".env"}


def borrowed(ads):
    """Other ads named in these ads' code, and in the code of those: a new version may import from the one before."""
    every, found = {d.name for d in (ROOT / "productions").glob("*") if d.is_dir()}, list(ads)
    for a in found:   # grows on the way, so chains are followed
        for n in tracked([f"productions/{a}"]):
            if n.endswith((".py", ".js", ".sh")): found += every.intersection(re.findall(r"[\w.-]+", (ROOT / n).read_text("utf8", "replace"))) - set(found)
    return [f"productions/{a}" for a in found[len(ads):]]


def wanted(argv, cwd):
    """(files to have on the machine, folders this list fully describes, the ads worked on, ads only read from)."""
    ads, blob, draws = scope(argv, cwd); own = [f"productions/{a}" for a in ads]; lent = borrowed(ads); full = [f"{d}/audio/out" for d in own]
    if draws:
        full += [f"{d}/blender/out" for d in own]
        full += [s for d in own if (ROOT / d / "lines.json").exists() for s in json.loads((ROOT / d / "lines.json").read_text("utf8")).get("seq", {}).values()]
    names = tracked(CODE + own + lent) | {f.relative_to(ROOT).as_posix() for d in full for f in (ROOT / d).rglob("*") if f.is_file() and not f.name.endswith(R.STAY)}
    # finished or in-between videos and pictures: only when the command names them
    names |= {f.relative_to(ROOT).as_posix() for d in own for f in (ROOT / d / "out").rglob("*") if f.is_file() and f.relative_to(ROOT).as_posix() in blob}
    return names, CODE + full, own, lent


def stamp(own): return {f.relative_to(ROOT).as_posix(): [f.stat().st_size, f.stat().st_mtime_ns] for d in own for f in (ROOT / d).rglob("*") if f.is_file()}


def move(parts, up):
    with ThreadPoolExecutor(3) as pool:
        for f in [pool.submit(patient, "upload" if up else "download", "upload" if up else "download", "-s", NAME, a, b, timeout=900) for a, b in parts]: f.result()


def send(argv, cwd):
    names, full, own, lent = wanted(argv, cwd); there = ask("files", CODE + own + lent + [f for f in full if f not in CODE])
    ours = {n: R.sha(ROOT / n) for n in names}; new = sorted(n for n in ours if there.get(n) != ours[n])
    gone = [n for n in there if n not in ours and any(n == f or n.startswith(f + "/") for f in full)]
    parts = R.pack(ROOT, new, BOX / "in") if new else []
    if parts: say(f"sending {len(new)} files, {sum(Path(p).stat().st_size for p, _ in parts) / 2 ** 20:.0f} MB")
    far = [[f"/content/box/{Path(p).name}", s] for p, s in parts]
    if parts: ask("receive", [], []); patient("box", "exec", "-s", NAME, stdin="import os; os.makedirs('/content/box', exist_ok=True)"); move([(p, f[0].lstrip("/")) for (p, _), f in zip(parts, far)], True)
    if parts or gone: ask("receive", far, gone)
    for p, _ in parts: Path(p).unlink()
    return own, {**{n: s for n, s in there.items() if n not in gone}, **ours}


def unpack(whole, before):
    """Put results in place. A file the laptop changed meanwhile is kept, and Colab's copy goes beside it."""
    both = []
    with zipfile.ZipFile(whole) as z:
        for n in z.namelist():
            f = (ROOT / n).resolve()
            if not f.is_relative_to(ROOT / "productions"): raise RuntimeError(f"unexpected file from Colab: {n}")
            data = z.read(n); f.parent.mkdir(parents=True, exist_ok=True)
            now = [f.stat().st_size, f.stat().st_mtime_ns] if f.exists() else None
            if now != before.get(n) and now and hashlib.sha256(data).digest() != hashlib.sha256(f.read_bytes()).digest(): f = f.with_name(f"{f.stem}.colab{f.suffix}"); both.append(n)
            t = f.with_name(f.name + ".part"); t.write_bytes(data); os.replace(t, f)
    for n in both: say(f"CONFLICT: {n} also changed on the laptop. Colab's version is beside it, with .colab in the name")


def finish(job):
    """Follow a started job to its end and bring the results home."""
    at, waits = job.get("at", 0), iter([3, 5, 10, 20, 40])
    while True:
        r = ask("poll", job["id"], at)
        if r.get("lost") or r["code"] == -1: raise Lost("the machine restarted")
        sys.stdout.write(r["text"]); sys.stdout.flush(); at = job["at"] = r["at"]; save(job)
        if r["more"]: continue
        if r["code"] is not None: break
        time.sleep(next(waits, 60))
    c = ask("collect", job["own"], job["had"])
    if c["parts"]:
        near = [[str(BOX / Path(p).name), s] for p, s in c["parts"]]; move([(p.lstrip("/"), n) for (p, _), (n, _) in zip(c["parts"], near)], False)
        z = R.join(near, BOX / "back.zip"); say(f"received {len(c['names'])} files, {z.stat().st_size / 2 ** 20:.0f} MB"); unpack(z, job["before"]); z.unlink()
        for n, _ in near: Path(n).unlink()
    ask("collected"); save(None); return r["code"]


def save(job):
    BOX.mkdir(parents=True, exist_ok=True); t = STATE.with_suffix(".part"); t.write_text(json.dumps(job), "utf8"); os.replace(t, STATE)
def load(): return json.loads(STATE.read_text("utf8")) if STATE.exists() else None


def remote_args(argv):
    """The project's own path, however it is written, becomes the machine's."""
    here = str(ROOT).replace("\\", "/"); forms = [str(ROOT), here, "/" + here[0].lower() + here[2:]]
    return [re.sub("|".join(map(re.escape, forms)), "/content/ad", a, flags=re.I) for a in argv]


def run_colab(argv, cwd):
    rel = Path(cwd).resolve().relative_to(ROOT).as_posix()
    with Lock(BOX / "lock"):
        for attempt in (1, 2):
            try:
                job = load()
                if job:
                    same = [job["argv"], job["cwd"]] == [argv, rel]; say("picking up " + ("this job again" if same else "an earlier job first: " + " ".join(job["argv"])))
                    code = finish(job)
                    if same: return code
                if machine() is None: return None
                own, had = send(argv, cwd); patient("setup", "exec", "-s", NAME, "--timeout", "120", stdin="import subprocess; subprocess.run(['bash', '/content/ad/scripts/colab_setup.sh', 'links'], check=True)")
                if not own: say("WARNING: the command names no productions/<ad>, so no results will come back")
                job = dict(id=uuid.uuid4().hex[:8], argv=argv, cwd=rel, own=own, had=had, before=stamp(own)); save(job)
                ask("start", job["id"], remote_args(argv), rel); say("running on Colab"); return finish(job)
            except Lost as e:
                save(None); say(f"Colab machine lost ({e})." + (" Starting again on a new one." if attempt == 1 else ""))
            except NoContact as e: raise SystemExit(f"[heavy] No contact with Colab ({e}). The job may still be running: the same command picks it up again.")
        raise SystemExit("[heavy] STOP: lost two Colab machines in a row.")


def main(argv):
    if argv == ["selftest"]: return selftest()
    if argv == ["status"]:
        job = load(); print("power:", power.state(True)); print("Colab job:", " ".join(job["argv"]) if job else "none"); print(cli("sessions")[1], cli("usage")[1]); return 0
    if argv == ["stop", "--drop"]:
        lock = Lock(BOX / "lock")
        if pid := lock.holder(): say(f"process {pid} is following a job and would start it again on a new machine; press Ctrl+C there first, then run this again"); return 1
        with lock: save(None); print(cli("stop", "-s", NAME)[1], cli("sessions")[1]); return 0
    if argv == ["stop"]:
        if load(): say("a job's results were not collected yet; run its command again first, or drop them: bash scripts/gpu.sh stop --drop"); return 1
        print(cli("stop", "-s", NAME)[1], cli("sessions")[1]); return 0
    if not argv: raise SystemExit(__doc__)
    cwd = Path.cwd(); job = load()
    if power.state() == "battery" or job and job["argv"] == argv:
        code = run_colab(argv, cwd)
        if code is not None: return code
        say("charger is back: running here")
    with Lock(ROOT / ".gpu.lock"):
        if power.state() != "battery":
            if power.state(True) == "weak": say("WARNING: weak charger, the battery is draining")
            return run_local(argv)
    return main(argv)   # unplugged while queueing


# ---------- selftest: a pretend Colab in a temporary folder, nothing leaves the laptop ----------
def selftest():
    global ROOT, BOX, STATE, cli, KINDS
    import io, contextlib, tempfile; from types import SimpleNamespace as Fake
    os.environ.setdefault("GIT_BASH", r"C:\Program Files\Git\bin\bash.exe"); py = Path(sys.executable).as_posix()
    # freeze and continue: a counter must not move while "unplugged"
    with tempfile.TemporaryDirectory() as d:
        log = Path(d) / "n"; t0 = time.time(); fake = lambda: "battery" if 2 < time.time() - t0 < 5 else "mains"
        code = run_local(["bash", "-c", f"'{py}' -c \"import time\nfor i in range(30): open(r'{log.as_posix()}','a').write(str(time.time())+chr(10)); time.sleep(.1)\"; exit 7"], fake, .2)
        t = [float(x) for x in log.read_text().split()]; gap = max(b - a for a, b in zip(t, t[1:]))
        assert code == 7 and len(t) == 30 and 2.4 < gap < 4, (code, len(t), gap)
    with tempfile.TemporaryDirectory() as d:
        d = Path(d).resolve(); ROOT = d / "lap"; BOX = ROOT / ".colab"; STATE = BOX / "state.json"; ad = ROOT / "productions/900-x"; far = d / "far/ad"; R.ROOT, R.BOX = far, d / "far/box"; R.PART = 1000
        for n, s in {"kit/a.py": "1", ".env": "SECRET", "productions/900-x/.env": "SECRET", "productions/901-y/lines.json": "{}", "productions/900-x/lines.json": "{}", ".gitignore": "**/out/\n.env\n.colab/\n",
                     "productions/900-x/audio/out/v.txt": "voice" * 999, "productions/900-x/audio/out/old.txt": "1", "productions/900-x/blender/out/s1/0000.png": "p", "productions/900-x/out/main.mp4": "m", "productions/900-x/out/x.mov": "big"}.items():
            (ROOT / n).parent.mkdir(parents=True, exist_ok=True); (ROOT / n).write_text(s)
        sp.run(["git", "init", "-q"], cwd=ROOT, check=True)
        names = wanted(["bash", "x"], ad)[0]; assert names == {"kit/a.py", "productions/900-x/lines.json", "productions/900-x/audio/out/v.txt", "productions/900-x/audio/out/old.txt"}, names
        assert "productions/900-x/blender/out/s1/0000.png" in wanted(["node", "kit/render.mjs", "productions/900-x"], ROOT)[0]
        (ad / "a.sh").write_text("X=productions/900-x; bash $X/b.sh"); (ad / "b.sh").write_text("node kit/render.mjs $1")
        assert "productions/900-x/blender/out/s1/0000.png" in wanted(["bash", "productions/900-x/a.sh"], ROOT)[0], "a script called by a script"
        (ad / "a.sh").unlink(); (ad / "b.sh").unlink()
        assert "productions/900-x/out/main.mp4" in wanted(["py", "productions/900-x/out/main.mp4"], ROOT)[0]
        assert remote_args([str(ROOT) + "\\kit", "/" + ROOT.as_posix()[0].lower() + ROOT.as_posix()[2:] + "/kit"]) == ["/content/ad\\kit", "/content/ad/kit"]
        # 900-x borrows from 901-y, which borrows from 902-z; "901" is only the start of a name
        for n, s in {"900-x/blender/cast.py": "'../../901-y/blender'", "901-y/blender/props.py": "import x  # 902-z", "902-z/a.sh": "", "901/a.py": "", "901-y/audio/out/v.txt": "", "901-y/blender/out/s1/0000.png": ""}.items():
            (ROOT / "productions" / n).parent.mkdir(parents=True, exist_ok=True); (ROOT / "productions" / n).write_text(s)
        more = wanted(["node", "kit/render.mjs", "productions/900-x"], ROOT); extra = {n for n in more[0] if n.startswith("productions/90") and "900-x" not in n}
        assert extra == {"productions/901-y/lines.json", "productions/901-y/blender/props.py", "productions/902-z/a.sh"} and more[2] == ["productions/900-x"], more
        live, calls, drop = {}, [], {"n": 0}
        def cli(*a, stdin=None, timeout=0):
            calls.append(a); where = lambda p: d / "far" / p.replace("content/", "", 1).lstrip("/")
            if a[0] == "new":
                if "L4" in a: return 1, "503"
                live["on"] = a; (BOX / "sessions.json").write_text("{}"); return 0, ""
            if a[0] in ("status", "exec", "upload", "download") and not live: return 1, f"Session '{NAME}' not found."
            if a[0] == "upload":
                f = where(a[4]); f.parent.mkdir(parents=True, exist_ok=True); shutil.copy(a[3], f)
            if a[0] == "download": shutil.copy(where(a[3]) if not Path(a[3]).is_absolute() else a[3], a[4])
            if a[0] == "exec" and "R.call" in stdin:
                if "'poll'" in stdin and drop["n"]: drop["n"] -= 1; raise KeyboardInterrupt
                name, args = re.search(r"R\.call\('(\w+)', json\.loads\((.*)\)\)", stdin).groups(); args = json.loads(eval(args))
                if name == "receive": args[0] = [[str(where(p.lstrip("/"))), s] for p, s in args[0]]
                if name == "hello": return 0, "@@" + json.dumps(dict(gpu="fake", ram_gb=1))
                b = io.StringIO()
                with contextlib.redirect_stdout(b): R.call(name, args)
                return 0, b.getvalue()
            return 0, ""
        BOX.mkdir()
        job = ["bash", "-c", "cat audio/out/v.txt | wc -c; echo new > audio/out/n.txt; echo far > lines.json; test ! -e audio/out/old.txt && echo mirrored; echo b > out.mov; exit 3"]
        assert run_colab(["bash", "-c", "true"], ad) == 0
        sent = len([a for a in calls if a[0] == "upload"]); assert (far / "productions/901-y/blender/props.py").exists()
        assert run_colab(["bash", "-c", "echo far > ../901-y/new.txt"], ad) == 0 and not (ROOT / "productions/901-y/new.txt").exists(), "nothing comes back for a borrowed ad"
        assert len([a for a in calls if a[0] == "upload"]) == sent, "unchanged files are not sent again"
        assert [a[3:] for a in calls if a[0] == "new"] == [("--gpu", "L4"), ("--gpu", "T4", "--high-mem")], "GPU order"
        (ad / "audio/out/old.txt").unlink(); drop["n"] = 1; log = io.StringIO()
        try: run_colab(job, ad); raise AssertionError("should have been interrupted")
        except KeyboardInterrupt: pass
        (ad / "lines.json").write_text("laptop edit"); starts = len(R.jobs)
        with contextlib.redirect_stdout(log): assert run_colab(job, ad) == 3
        assert len(R.jobs) == starts and "4995" in log.getvalue() and "mirrored" in log.getvalue(), log.getvalue()
        assert (ad / "audio/out/n.txt").read_text().strip() == "new" and not (ad / "out.mov").exists()
        assert (ad / "lines.json").read_text() == "laptop edit" and (ad / "lines.colab.json").read_text().strip() == "far"
        assert load() is None and not list(BOX.glob("*.0*"))
        live.clear(); assert run_colab(["bash", "-c", "exit 0"], ad) == 0, "a lost machine is replaced"
        # a second "receive" after a lost answer, also with only some parcels deleted; damage must still be noticed
        (d / "big").write_text("voice" * 999); send_box = lambda: R.pack(d, ["big"], d / "p/in"); box = send_box(); assert len(box) > 2
        R.receive(box, []); assert (far / "big").exists() and not list((d / "p").iterdir()); R.receive(box, [])
        box = send_box(); Path(box[0][0]).unlink(); R.receive(box, []); assert not list((d / "p").iterdir())
        for harm in (lambda p: p.write_bytes(bytes(1000)), Path.unlink):
            box = send_box(); harm(Path(box[1][0]))
            try: R.receive(box, []); raise AssertionError("damage went unnoticed")
            except OSError: assert Path(box[0][0]).exists()
        # guard: seconds without contact, a job not collected yet -> machine given back or not. The job in it never ends
        class Awake(Exception): pass
        def freed(quiet, waiting):
            naps, gave = iter([0]), []; R.seen.update(t=0, waiting=waiting); sys.modules["google.colab"] = Fake(runtime=Fake(unassign=lambda: gave.append(1)))
            def sleep(s):
                if next(naps, None) is None: raise Awake
            R.time = Fake(time=lambda: quiet, sleep=sleep)
            try: R.guard()
            except Awake: pass
            finally: R.time = time; del sys.modules["google.colab"]
            return bool(gave)
        R.jobs["hung"] = Fake(poll=lambda: None); assert [freed(10700, True), freed(10900, True), freed(1100, False), freed(1300, False)] == [False, True, False, True]
        del R.jobs["hung"]; R.seen["waiting"] = False
        R.start("w", ["true"], "."); assert R.seen["waiting"]; R.jobs["w"].wait(); R.poll("w", 0); R.collect([], {}); assert R.seen["waiting"]; R.collected(); assert not R.seen["waiting"]
        # stop: refuses with a job recorded; --drop refuses only while someone follows the job
        stops = lambda: len([a for a in calls if a[0] == "stop"]); n = stops(); save({"argv": ["x"]}); log = io.StringIO()
        with contextlib.redirect_stdout(log):
            assert main(["stop"]) == 1 and "stop --drop" in log.getvalue()
            with Lock(BOX / "lock"): assert main(["stop", "--drop"]) == 1 and "Ctrl+C" in log.getvalue()
            assert load() and stops() == n
            (BOX / "lock").mkdir(); (BOX / "lock/pid").write_text("999999999")   # left behind by a process that is gone
            assert main(["stop", "--drop"]) == 0 and load() is None and stops() == n + 1 and not (BOX / "lock").exists()
        live.clear(); KINDS = [["--gpu", "L4"]]; assert machine(lambda: "mains", 1) is None, "charger back while waiting"
    print("selftest passed"); return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8", errors="replace"); sys.exit(main(sys.argv[1:]))
