"""The Colab side of scripts/heavy.py, standard library only. heavy.py uploads it and calls its functions; the file helpers are used on both sides."""
import hashlib, json, os, shlex, subprocess as sp, sys, threading, time, zipfile
from pathlib import Path
ROOT = Path(os.environ.get("REMOTE_ROOT", "/content/ad")); BOX = ROOT.parent / "box"   # box: parcels, logs, exit codes
PART = 40 * 2 ** 20
STAY = (".mov", "-taped.mp4", ".pyc", ".part")   # big in-between files stay where they were made
jobs, seen = {}, {"t": time.time(), "waiting": False}


def sha(f):
    with open(f, "rb") as h: return hashlib.file_digest(h, "sha256").hexdigest()


def script(f, argv):
    """The command as a small file: quotes inside arguments do not survive the trip from Windows to Git Bash."""
    f.parent.mkdir(parents=True, exist_ok=True); f.write_text(shlex.join(argv) + "\n", "utf8", newline="\n"); return f.as_posix()


def pack(root, names, out):
    """Files -> parcel parts [[file, checksum], ...]."""
    out = Path(out); out.parent.mkdir(parents=True, exist_ok=True); whole = out.with_suffix(".zip")
    with zipfile.ZipFile(whole, "w", zipfile.ZIP_STORED) as z:
        for n in names: z.write(Path(root) / n, n)
    parts = []
    with open(whole, "rb") as h:
        while b := h.read(PART):
            p = out.with_name(f"{out.name}.{len(parts):03d}"); p.write_bytes(b); parts.append([str(p), hashlib.sha256(b).hexdigest()])
    whole.unlink(); return parts


def join(parts, whole):
    """Checked parts -> one zip."""
    with open(whole, "wb") as o:
        for p, want in parts:
            b = Path(p).read_bytes()
            if hashlib.sha256(b).hexdigest() != want: raise OSError(f"{p} arrived damaged")
            o.write(b)
    return whole


# ---------- called on the Colab machine ----------
def hello(): return dict(gpu=sp.run("nvidia-smi --query-gpu=name --format=csv,noheader || true", shell=True, capture_output=True, text=True).stdout.strip(), ram_gb=round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 2 ** 30))


def files(folders):
    return {f.relative_to(ROOT).as_posix(): sha(f) for d in folders for f in ([ROOT / d] if (ROOT / d).is_file() else (ROOT / d).rglob("*")) if f.is_file() and not f.name.endswith(STAY)}


def receive(parts, delete):
    ROOT.mkdir(parents=True, exist_ok=True)
    for n in delete: (ROOT / n).unlink(missing_ok=True)
    if parts and Path(parts[0][0]).exists():   # parcels go last and in order: the first one gone means all was unpacked, and only the answer got lost
        z = join(parts, BOX / "in.zip")
        with zipfile.ZipFile(z) as a: a.extractall(ROOT)
        z.unlink()
    for p, _ in parts: Path(p).unlink(missing_ok=True)


def start(job, argv, cwd):
    if job in jobs or (BOX / f"{job}.log").exists(): return   # asked twice after a lost answer
    BOX.mkdir(parents=True, exist_ok=True); log = open(BOX / f"{job}.log", "wb")
    jobs[job] = sp.Popen([os.environ.get("GIT_BASH", "bash"), script(BOX / f"{job}.sh", argv)], cwd=ROOT / cwd, stdout=log, stderr=sp.STDOUT, stdin=sp.DEVNULL,
                         env={k: v for k, v in os.environ.items() if k not in ("MPLBACKEND", "PYTHONPATH")} | {"HEAVY": "1", "PYTHONIOENCODING": "utf-8", "PYTHONUNBUFFERED": "1"}, start_new_session=True)
    seen["waiting"] = True


def poll(job, at):
    f = BOX / f"{job}.log"
    if not f.exists(): return dict(lost=True)
    code = jobs[job].poll() if job in jobs else -1            # read before the log, so the last lines are never missed
    with open(f, "rb") as h: h.seek(at); b = h.read(20000)
    return dict(code=code, text=b.decode("utf8", "replace"), at=at + len(b), more=len(b) == 20000)


def collect(folders, had):
    """Parcel of everything the job made or changed."""
    new = [n for n, s in files(folders).items() if had.get(n) != s]
    return dict(names=new, parts=pack(ROOT, new, BOX / "out") if new else [])


def collected():
    seen["waiting"] = False
    for p in BOX.glob("out.*"): p.unlink()


def call(name, args):
    seen["t"] = time.time(); r = globals()[name](*args); seen["t"] = time.time(); print("\n@@" + json.dumps(r))


def guard():
    """Give the machine back when nobody uses it: 20 min after the last contact, or 3 h when a job runs (it may hang) or its results still wait for the laptop."""
    while True:
        time.sleep(30)
        if time.time() - seen["t"] > (10800 if seen["waiting"] else 1200):   # waiting: from start to collected
            from google.colab import runtime; runtime.unassign(); return


def watch(): threading.Thread(target=guard, daemon=True).start()
