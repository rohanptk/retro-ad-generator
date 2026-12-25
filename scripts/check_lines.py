"""Check a production's lines.json before voicing or rendering.

python scripts/check_lines.py <lines.json> [lang=font.ttf ...]    e.g. ja=C:/Windows/Fonts/YuGothB.ttc
python scripts/check_lines.py --selftest
"""
import copy
import itertools
import json
import re
import sys
from pathlib import Path

HOME_VIBE = {k: v.get("vibe") for k, v in json.loads((Path(__file__).resolve().parents[1] / "languages.json").read_text(encoding="utf-8")).items()}
LANGS = set(HOME_VIBE)
MAX_VOICE_OVERLAP = 6  # frames
HANGUL = re.compile("[\uac00-\ud7a3]")
DEVANAGARI = re.compile("[\u0904-\u0939]")
KANA_OR_KANJI = re.compile("[\u3041-\u30fa\u3400-\u9fff]")


def not_in_big5(text):
    # shortcut: misses simplified forms that are also valid traditional (后, 里, 台) and flags rare traditional; use OpenCC if that bites
    return [c for c in text if not c.encode("big5", "ignore")]


def not_in_gb2312(text):
    # shortcut: flags rare simplified characters too; use OpenCC if that bites
    return [c for c in text if not c.encode("gb2312", "ignore")]


def check_mix(data):
    """One language per ad with its home vibe, plus at most one English slogan, unless "mix" records the user's request."""
    lead, vibe = data.get("lang"), data.get("vibe")
    if lead not in LANGS - {"en"}:
        return [f"lang must be one of {sorted(LANGS - {'en'})}, got {lead!r}"]
    if str(data.get("mix") or "").strip():
        return []
    errors = []
    if vibe != HOME_VIBE[lead]:
        errors.append(f"vibe {vibe!r} does not belong to {lead} (expected {HOME_VIBE[lead]!r}); needs \"mix\"")
    others = sorted({l.get("lang") for l in data["lines"]} - {lead, "en"} - {None, ""})
    if others:
        errors.append(f"second language {others}; needs \"mix\"")
    if sum(l.get("lang") == "en" for l in data["lines"]) > 1:
        errors.append("more than one English line; needs \"mix\"")
    return errors


def check(data, charsets=()):
    """charsets: (lang, name, set of codepoints) per font. Returns a list of error messages."""
    errors, seen, voiced = check_mix(data), set(), []
    for i, line in enumerate(data["lines"]):
        name = line.get("id") or f"line #{i + 1}"
        if name in seen:
            errors.append(f"{name}: duplicate id")
        seen.add(name)
        wordless = line.get("wordless") and not line.get("voice")   # holds the place of a shot with no words
        for key in ("id", "lang") if wordless else ("id", "text", "sub", "lang"):
            if not str(line.get(key) or "").strip():
                errors.append(f"{name}: missing or empty {key}")
        text, lang = line.get("text") or "", line.get("lang")
        if lang and lang not in LANGS:
            errors.append(f"{name}: unknown lang {lang!r}, expected one of {sorted(LANGS)}")

        start, end = line.get("start"), line.get("end")
        if type(start) is not int or type(end) is not int:
            errors.append(f"{name}: start and end must be whole frame numbers")
        elif not 0 <= start < end <= data["frames"]:
            errors.append(f"{name}: bad timing {start}-{end}, must be start < end within 0-{data['frames']}")
        elif line.get("voice"):
            voiced.append((name, start, end))

        if wordless:
            if text: errors.append(f"{name}: wordless line has text")
            continue
        if lang == "ko" and not HANGUL.search(text):
            errors.append(f"{name}: Korean line has no Hangul")
        if lang == "ja" and not KANA_OR_KANJI.search(text):
            errors.append(f"{name}: Japanese line has no kana or kanji")
        if lang == "hi" and not DEVANAGARI.search(text):
            errors.append(f"{name}: Hindi line has no Devanagari")
        if lang == "zh-Hant" and not_in_big5(text):
            errors.append(f"{name}: probably not Traditional Chinese (not in Big5): {''.join(not_in_big5(text))}")
        if lang == "zh-Hans" and not_in_gb2312(text):
            errors.append(f"{name}: probably not Simplified Chinese (not in GB2312): {''.join(not_in_gb2312(text))}")
        for font_lang, font, chars in charsets:
            missing = [c for c in text if font_lang == lang and not c.isspace() and ord(c) not in chars]
            if missing:
                errors.append(f"{name}: {font} has no glyph for {''.join(missing)}")

    for (a, a_start, a_end), (b, b_start, b_end) in itertools.combinations(voiced, 2):
        overlap = min(a_end, b_end) - max(a_start, b_start)
        if overlap > MAX_VOICE_OVERLAP:
            errors.append(f"{a} and {b}: voices overlap by {overlap} frames (max {MAX_VOICE_OVERLAP})")
    return errors


def load_font(arg):
    lang, _, path = arg.partition("=")
    if lang not in LANGS or not path:
        sys.exit(f"Font must be lang=path with lang one of {sorted(LANGS)}, got: {arg}")
    from fontTools.ttLib import TTFont  # only needed when fonts are given
    return lang, path, set(TTFont(path, fontNumber=0, lazy=True).getBestCmap())


def selftest():
    good = {"frames": 100, "lang": "ja", "vibe": "taiwan-hype", "mix": "test", "lines": [
        {"id": "a", "start": 0, "end": 40, "lang": "ja", "voice": True, "text": "逃げろ！", "sub": "Run!"},
        {"id": "b", "start": 34, "end": 70, "lang": "ko", "voice": True, "text": "빨리빨리!", "sub": "Hurry!"},
        {"id": "c", "start": 70, "end": 100, "lang": "zh-Hant", "voice": True, "text": "出發！", "sub": "Go!"},
    ]}
    font = [("ja", "test font", {ord(c) for c in "逃げろ！"})]
    assert check(good, font) == [], check(good, font)
    bad = [
        (0, "text", "", "empty text"), (0, "sub", None, "empty sub"), (0, "lang", "", "empty lang"),
        (0, "lang", "jp", "unknown lang"), (1, "id", "a", "duplicate id"),
        (0, "end", 0, "bad timing"), (0, "start", -1, "bad timing"), (2, "end", 101, "bad timing"),
        (0, "start", None, "whole frame"), (1, "start", 33, "overlap by 7"),
        (1, "text", "ppalli!", "no Hangul"), (0, "text", "Run!", "no kana or kanji"),
        (2, "text", "出发！", "not Traditional"), (0, "text", "走れ！", "no glyph for 走れ"),
    ]
    for i, key, value, expected in bad:
        data = copy.deepcopy(good)
        data["lines"][i][key] = value
        errors = check(data, font)
        assert any(expected in e for e in errors), (key, value, expected, errors)
    single = {"frames": 100, "lang": "zh-Hans", "vibe": "china-state-tv", "lines": [
        {"id": "a", "start": 0, "end": 40, "lang": "zh-Hans", "voice": True, "text": "软件！", "sub": "Software!"},
        {"id": "b", "start": 40, "end": 80, "lang": "en", "voice": True, "text": "Go!", "sub": "Go!"},
    ]}
    assert check(single) == [], check(single)
    rules = [
        (lambda d: d.update(vibe="japan-showa"), "does not belong"), (lambda d: d["lines"][1].update(lang="ko", text="빨리"), "second language"),
        (lambda d: d["lines"][0].update(lang="en"), "more than one English"),
    ]
    for change, expected in rules:
        data = copy.deepcopy(single)
        change(data)
        assert any(expected in e for e in check(data)), (expected, check(data))
        data["mix"] = "user asked"
        assert check(data) == [], check(data)
    for change, expected in [(lambda d: d["lines"][0].update(text="軟件！"), "not Simplified"), (lambda d: d.pop("lang"), "lang must be")]:
        data = copy.deepcopy(single)
        change(data)
        assert any(expected in e for e in check(data)), (expected, check(data))
    hindi = {"frames": 100, "lang": "hi", "vibe": "india-doordarshan", "lines": [
        {"id": "a", "start": 0, "end": 40, "lang": "hi", "voice": True, "text": "असली घास!", "sub": "Real grass!"}]}
    assert check(hindi) == [], check(hindi)
    quiet = {"id": "q", "start": 40, "end": 60, "lang": "hi", "voice": False, "wordless": True, "text": "", "sub": ""}
    assert check(hindi | {"lines": hindi["lines"] + [quiet]}) == []
    for change in ({"voice": True}, {"text": "घास"}): assert check(hindi | {"lines": hindi["lines"] + [quiet | change]}), change
    hindi["lines"][0]["text"] = "Asli ghaas!"
    assert any("no Devanagari" in e for e in check(hindi)), check(hindi)
    print(f"selftest passed: good samples clean, {len(bad) + len(rules) + 3} bad samples caught")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    if sys.argv[1] == "--selftest":
        selftest()
    else:
        with open(sys.argv[1], encoding="utf-8") as f:
            data = json.load(f)
        problems = check(data, [load_font(a) for a in sys.argv[2:]])
        for p in problems:
            print("FAIL", p)
        if problems:
            sys.exit(1)
        print(f"OK: {len(data['lines'])} lines")
