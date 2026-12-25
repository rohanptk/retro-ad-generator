# Tool notes

What ad 001 used, how to run it, licences, and disk use. Measured 2026-12-24 on the RTX 5070 laptop (8 GB).
These are results, not rules: pick again per video.

| Job | Used | Compared with | Licence |
|---|---|---|---|
| Props and 3D shots | Blender 5.2, Cycles, headless | nothing yet: EEVEE and flat cut-outs are untested | GPL (the pictures you make are yours) |
| Type, borders, transitions | Canvas page + `comp/render.mjs`: 41 s for 420 frames | HyperFrames 0.10.68: 147 s, same picture | Fonts OFL, files in `comp/` |
| Tape look | ntsc-rs through `audio/tape.py` | ffmpeg filters: looked like plain grain | ISC, MIT and Apache-2.0 files in its repo |
| Voices | Qwen3-TTS 1.7B CustomVoice (Ono_Anna, Vivian, Sohee) | VoiceDesign: unclear male voice. VOICEVOX: Japanese only, needs a credit | Code and weights Apache-2.0 |
| Music | ACE-Step 1.5 turbo, seed 11 | numpy jingle in `synth.py`, kept as fallback | Code MIT, weights MIT. It asks users to say AI was used and to check originality |
| Checking speech | Whisper large-v3-turbo | `small`: misheard four lines | MIT |

**Ad 002, "Zero Bugs!"** (only what differs): flat pictures in code, no Blender (a 3D beetle went muddy under the tape look).
Voice Qwen3-TTS CustomVoice, Uncle_Fu. Music ACE-Step seed 33. Fonts Noto Serif SC and Noto Sans SC (OFL, licences in `kit/fonts/lic`).

**Ads 003 and 004 (Hindi)** (only what differs)

| Job | Used | Notes | Licence |
|---|---|---|---|
| Hindi voices | Chatterbox Multilingual Hindi 0.1.7, `.venv-hindi`, 4.2 GB GPU memory | Adds an inaudible AI watermark; its page says it is no longer maintained | MIT |
| Guide clips | Kokoro-82M (accent), Qwen3-TTS VoiceDesign (husky tone) | All synthetic, see `vibes/india-doordarshan/voices/README.md` | Apache-2.0 |
| Sung chorus | ACE-Step 1.5, `kit/music.py ... song` | Hindi singing works; consonants stay soft | MIT |
| Singers forward | Demucs 4.1.0 `htdemucs` | | Code MIT; no separate licence found for the weights |
| Fonts | Baloo 2, Rozha One | in `kit/fonts/lic` | OFL |

Hindi voices: `gen` runs in `.venv-hindi`, `pick` in `.venv-tts`.

Reference videos: `yt-dlp` 2026.12.12 (Unlicense) in `.venv-analysis`, run as `.venv-analysis/Scripts/python.exe -m yt_dlp`. Downloads go to `Sample AD/`, which git
ignores: study them, never reuse their sound or pictures.

## Commands
From the project root, with `D=productions/001-adventure`:
- Text check: `python scripts/check_lines.py $D/lines.json`
- Flash check: `py -3.11 scripts/check_flash.py <video>`
- Spoken lines in the final mix: `bash scripts/gpu.sh .venv-tts/Scripts/python scripts/check_voice.py $D/lines.json <video>`
- Both final videos: `bash $D/build.sh` (needs the 3D frames and `audio/out/mix.wav`)
- New ads: `kit/` holds the shared render, voice, music, mix, tape and 3D scripts; usage is at the top of each. Ad 001 keeps its own older copies in `$D/audio/`. GPU jobs go through `bash scripts/gpu.sh`.
- Voice and Whisper run in `.venv-tts`, music in `.venv-music`.

## Heavy work on battery: Google Colab, by itself
`bash scripts/gpu.sh <command>` is the one door. On a charger it runs here; on battery it asks Colab for an L4, then a T4 with high RAM, then a plain T4,
sends changed files, runs the same command, and brings results back. Scripts: `scripts/heavy.py` (laptop), `colab_remote.py` and `colab_setup.sh` (Colab side).
- Unplugged during a laptop job: it freezes until the charger is back. It keeps its graphics memory while frozen.
- Interrupted (sleep, Wi-Fi, closed window): run the same command again and it picks the job up.
- `gpu.sh status` shows power, job and machine. `gpu.sh stop` gives the machine back; an unused machine gives itself back after 20 min
  (3 h if a job is running or its results are waiting). `gpu.sh stop --drop` also throws away a running job.
  `POWER=battery bash scripts/gpu.sh ...` sends a job to Colab while plugged in.
- Two machines at once: `LANE=cpu bash scripts/gpu.sh ...` for drawing, tape and encodes (2 processors, 13 GB, 0.08 units an hour). Colab refused a second GPU machine next to the first (2026-12-25). Each lane has its own machine, queue, `status` and `stop`. Lanes must not write the same files.
- Sent: code git would track, the ad's `audio/out`, and its 3D frames if the command draws. A finished video is sent only if the command names it.
  `*.mov` and `*-taped.mp4` stay on Colab. Never sent: `.env`, other ads, models.
- L4 has one memory size; only the T4 has a high-RAM choice (50 GB).
- Tool: `google-colab-cli` 0.8.1 (Apache-2.0) in `.venv-colab-cli`, with `psutil` (BSD) and `pywin32` (PSF). Windows is not officially supported, but works.
  Pinned: version 1.0 will need a new sign-in and a Google Cloud project. Sign in again with `scripts/colab_login.py`.
- After changing a Python environment here, refresh its list in `scripts/colab-packages/`.

## Learned the hard way
The Hindi ads have their own file: `docs/learnings.md`.
- **An English guide clip gives Hindi an English accent.** Take accent from a Hindi clip and only the tone from the other one (`guide` and `tone` in `lines.json`).
- **The old-TV filter makes a voice sound muffled and nasal.** Filter the music only (`"clear": true`).
- **A singer drops the end of "prompt".** Spell it with a vowel to land on ("promp-tah"); the on-screen word stays the same.
- **Judge voice lines inside the finished mix.** Clear takes got lost under music and effects. Listen with Whisper at a few
  start points: one pass can be lucky or unlucky.
- **Speeding a line up hurts it, and so does a loud backing.** `duck` on a line in `lines.json` sets how far the music drops (default 8 dB).
- **Choose a take inside the mix, not alone.** Ad 002's `l1_3` was perfect alone and right in 1 of 16 listens in the mix; `l1_5` got 16 of 16.
  Among equal takes, choose the pitch nearest the narrator's other lines.
- **A take longer than its slot hides the next line.** `voice.py pick` prints OVERRUN.
- Voice in batches of 4 peaks at 5.1 GB; a batch of 8 does not fit. Music peaks at 5.8 GB.
- Thick outlines swallow small objects. Use `line` in `SHOTS` (`draw.js`) to thin them.
- Ad 001's boulder (`rock_mesh`) gets a new shape every time Blender starts. Render that shot in one run, or fix its noise before reusing it.
- `gpu.sh` is one at a time but not first come, first served: a chain of short jobs can starve a long render.

## Disk use (GB)
| Item | Size | Needed again? |
|---|---|---|
| Qwen CustomVoice model | 4.2 | Yes |
| ACE-Step model | 9.4 | Yes. 3.5 of it is a language model our script does not seem to use (removal untested) |
| `.venv-tts`, `.venv-music` | 5.0 + 6.2 | Yes |
| 3D frames for ad 001 | 0.5 | Only to re-edit without rendering again |
| Final videos and in-between files | 0.3 | Finals yes (0.09); the rest can be rebuilt |

Deleted on 2026-12-24 after testing: Qwen VoiceDesign, VOICEVOX and WhisperX. `voice.py gen design` downloads its model again (4.2 GB);
`gen voicevox` needs VOICEVOX installed and running.

## Ad 005, Korean (2026-12-25)
- Voices: Qwen3-TTS VoiceDesign (Apache-2.0), one described voice per character through `"design"` in `lines.json`. All lines were heard correctly by Whisper; the invented name "불짜짜" was heard exactly in only 3 of 24 takes.
- Music and sung name: ACE-Step 1.5 (MIT), `ace_11` and `song_44`. One short sung word gives no singing in most takes: repeat the line in `"lyrics"`, then cut one pass (2 of 8 takes were usable). Singers brought forward with Demucs (`.venv-hindi`), see `productions/005-bul-jja-jja/audio/ending.py`.
- Font: Black Han Sans (OFL). Pictures: own drawing code. New sounds in `kit/synth.py`: `steam`, `clink`, `splash`.
- Blender noodle still against flat drawing: flat won, because the 3D frame looked like another ad.
- **v2, all 3D** (`005-bul-jja-jja-v2`): Blender 5.2 Cycles, 48 samples, 1.2-1.5 s a frame at 1080x1920. Noodles are curve strands worked out again each frame (`Strands`, `Creature` in `blender/props.py`), so a dry block can unravel into a creature. Glossy near-black survived the tape look with a rim light, bright sets and the sticker outline.
- Black Han Sans turns into a solid block when extruded, and its 짜 reads as 파: draw big 3D letters from strokes (`word` in `props.py`).
- Invented voices (`"design"`) drift between lines (134, 269 and 413 Hz for one announcer): use the ad's narrator for a character with several lines. Very short lines ("더 줘") need about 12 takes and more than one Whisper model to choose.
- `"delay": 0.4` on a line starts its voice later (`kit/mix.py`). `preview.sh` renders all shots small in about a minute: do this before full quality.
- **v3, fake K-drama** (`005-bul-jja-jja-v3`): test voices inside the mix, not alone. Four lines that were clear alone were misheard under rain, thunder and the ballad. `audio/try.py l8=take1,take2` swaps takes into the real mix and counts what Whisper hears. Fixes that worked: effects under a line at 0.1 gain or less, `"duck": 16`, and cutting the music dead before the last line.
- A ready-made Qwen speaker (Uncle_Fu) gave a natural deep voice where a described one pitched down was misheard. `draft.sh` makes the whole ad small with sound in about two minutes.
- New sounds in `kit/synth.py`: `rain`, `sting` (soap-opera "dun!"), `slurp`.
