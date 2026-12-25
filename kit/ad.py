"""Settings for one ad: its lines.json on top of its vibe and languages. The ad folder is always the first command-line argument.

  python kit/ad.py show productions/<ad>       the script to show the user
  python kit/ad.py approve productions/<ad>    only after the user has said yes to exactly this script
Voice, music and mix refuse to run until the current wording is approved. Changing words needs a new approval; changing timing does not.
"""
import hashlib, json, re, sys
from pathlib import Path
from power import gate
ROOT = Path(__file__).resolve().parents[1]
read = lambda p: json.loads(Path(p).read_text(encoding="utf8"))


def script_id(doc):
    words = [[l.get(k) for k in ("id", "lang", "text", "say", "sub", "voice")] for l in doc["lines"]]
    return hashlib.sha256(json.dumps(words, ensure_ascii=False).encode()).hexdigest()[:12]


class Ad:
    def __init__(self, folder):
        gate(); self.dir = Path(folder).resolve(); self.out = self.dir / "audio/out"
        self.doc = read(self.dir / "lines.json"); self.lines = self.doc["lines"]
        if self.doc.get("approved") != script_id(self.doc): raise SystemExit("STOP: the user has not approved this script. Show it with: python kit/ad.py show " + str(folder))
        self.fps = self.doc["fps"]
        self.langs = read(ROOT / "languages.json"); self.lead = self.langs[self.doc["lang"]]
        self.vibe = read(ROOT / "vibes" / self.doc["vibe"] / "vibe.json")
        self.music = self.vibe["music"] | self.doc.get("music", {})      # an ad can override any music setting
        self.shots = {}                                                  # shot -> first frame
        for l in self.lines: self.shots[l["shot"]] = min(l["start"], self.shots.get(l["shot"], 10 ** 9))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    cmd, folder = sys.argv[1:]; f = Path(folder) / "lines.json"; doc = read(f)
    if cmd == "show":
        for l in doc["lines"]: print(f"{l['shot']}  {l['start'] / doc['fps']:5.1f}-{l['end'] / doc['fps']:4.1f}s  {'SPOKEN' if l['voice'] else 'sign  '}  {l['sub']}   [{l['text'].replace(chr(10), ' ')}]")
        print("approved" if doc.get("approved") == script_id(doc) else "NOT APPROVED")
    elif cmd == "approve":
        s = re.sub(r'^  "approved": .*\n', "", f.read_text(encoding="utf8"), flags=re.M)
        s = s.replace("{\n", '{\n  "approved": "%s",\n' % script_id(doc), 1); assert json.loads(s)["approved"] == script_id(doc)
        f.write_text(s, encoding="utf8", newline="\n"); print("approved", script_id(doc))
    else: raise SystemExit(__doc__)
