# Retro Asian TV-ad hype clips

Short, loud, old-school Asian TV-ad style clips that hype viewers before a main Instagram reel.
Explain every foreign line in plain English. The workflow is in `.claude/skills/retro-ad/SKILL.md`, the look in
`docs/style-bible.md`, and tool notes in `docs/tools.md`.

## Always
- Check every non-English line before voicing it: reading, literal meaning, a blind back-translation
  by a fresh agent, and a naturalness review. Give the user a plain-English sheet with confidence per
  line, and say these are AI checks. Flag lines worth showing a native speaker.
- **Script check by the user:** after the language checks, show the script (joke, shots, every line in plain English) and stop. No voices,
  music, stills or renders until the user says yes; then run `python kit/ad.py approve productions/<ad>`. Never approve on their behalf.
- `lines.json` in each production is the single source for text, voice, subtitles and timing.
- No real person's likeness, and no copied music, logos or film assets. Homage is fine.
- No "unofficial parody" text box in the video (user decision, 2026-12-24). If a real brand appears, suggest saying it in the post caption instead.
- Record the source and licence of every tool, model, font and asset used.
- Look at rendered frames, at full size, before calling anything done.
- No full-screen flashing faster than 3 times a second.

## Defaults (change them when the video calls for it, and say why in `brief.md`)
- 1080x1920, 30 fps, 12-15 s, about -14 LUFS.
- One lead language with short bursts of others; small retro English subtitles.
- New idea every 1-2.5 s; text lands with the voice.
- Tools: pick per video. Compare at least two options for the shots that matter; do not reuse the last
  video's stack, palette or scene order out of habit. Blender is for depth and physical props, 2D for type.

## This laptop
- All heavy work (3D, voices, music, mix, drawing, tape, encodes, speech checks) goes through `bash scripts/gpu.sh <command>`, run in the background.
  It checks the power: on a charger it runs here, one job at a time; on battery it runs on Google Colab by itself. No need to ask the user.
  Run `bash scripts/gpu.sh stop` when an ad is finished. Details: `docs/tools.md`.
- Blender: `C:\Program Files\Blender Foundation\Blender 5.2\blender.exe` (not on PATH).
- Python 3.11 has CUDA torch and Whisper. Set `PYTHONIOENCODING=utf-8` when printing CJK text.
- Keep installs inside the project (`tools/`, `.venv-*`). Read third-party skills before installing them.
- Work is local. Push only when the user asks.
