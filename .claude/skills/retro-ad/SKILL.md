---
name: retro-ad
description: Use when making a new retro Asian TV-ad style hype clip in this project, or changing an existing one in productions/. Triggers include "make another ad", "new hype clip", "same style but about X".
---

# Retro ad

Make a loud, funny TV-ad clip about a new subject. Keep the genre (`docs/style-bible.md`), choose the rest again.
Follow the user-level `recreate-viral-video` skill for general steps and checks. This file holds what is specific here.

1. **Brief.** First ask, in one message with a default for each: subject details (photos if it is personal), the main reel this
   leads into, length, languages. Then write `productions/NNN-name/brief.md` with: joke in one line, hero object, languages, shot table
   (frames, picture, line, palette, transition), last shot and how it hands over to the main reel, finish, tool table.
   Decide the joke structure, hero, palettes and transitions from the subject. For anything the same as an earlier ad, write why it
   suits this one too.
2. **Tools.** Fill the tool table from the `recreate-viral-video` skill. `docs/tools.md` has past results; cite one only when the job is
   the same. For the shots that carry this ad, compare two options with one frame each. Not every ad needs 3D: flat cut-outs,
   or 3D stills moved in 2D, may do (see `docs/ideas.md`).
3. **Lines.** Write `lines.json` first. Everything reads from it. Run `scripts/check_lines.py`, then the language checks in `CLAUDE.md`.
   Write short lines: a line that needs speeding up will be hard to understand.
   **STOP: script check.** Show the user the joke, the shot order and every spoken or on-screen line in plain English with its confidence
   (`python kit/ad.py show productions/<ad>` prints the lines). Wait for a clear yes; approving the idea or the plan does not count.
   Then run `python kit/ad.py approve productions/<ad>`. Voice, music and mix refuse to run without it. If any wording changes later, ask again.
4. **Stills.** Show 2-3 full-size frames with the tape look already on, and the language sheet. Wait for the user.
5. **Build.** Sound sets the timing. Reuse earlier scripts for the mechanics (rendering, tape, mix, checks), not their scenes.
   Run every heavy step as `bash scripts/gpu.sh <command>`; on battery it moves to Google Colab by itself (`docs/tools.md`).
   Name the ad's folder (`productions/NNN-name`) in the command, so its files travel. When the ad is finished: `bash scripts/gpu.sh stop`.
6. **Check the final files**, not the parts: `scripts/check_flash.py`, loudness, length, every transition frame by frame,
   and each spoken line inside the mix with `scripts/check_voice.py`.
7. **Record** new results in `docs/tools.md` and the personal skill's `kit-log.md`, with minutes and tokens.

## Layout
Key content inside x 80-1000, y 260-1500. English captions near y 1580.

## The user's taste so far
- Likes the soft tape look. Glitch bursts are for a future "fun ad turns dark" idea.
- English captions small and low. No English text boxes that look added on: if the English matters, speak it in the accent. An English line is optional.
- Loved the heavy Japanese-accented English slogan in ad 001: Qwen CustomVoice, Ono_Anna, katakana text, music 15 dB down.
- Explain every foreign line in plain English.
