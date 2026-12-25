# Retro Ad Generator

A mostly local pipeline, driven with [Claude Code](https://claude.com/claude-code), that makes short (12-20 s), vertical, loud, retro Asian TV-ad style clips. Each ad is one `lines.json` file, which sets the words, voices, captions, sound effects and timing, plus a `scenes.js` file that draws the pictures. The shared engine turns those into a 1080x1920 video with synthetic voices, generated music, animated lettering, optional Blender 3D and an old-tape finish. A person has to approve the script before any voice, music or mix is made.

![Stills from five ads, left to right: a laptop wearing a fedora on a red and orange sunburst with Japanese lettering; a "Zero BUG Award" certificate with a ladybird on a flat blue screen with Chinese lettering; a pack of grass in a garden with Hindi lettering; three cartoon people dancing in grass under a sunburst with Hindi lettering; and a noodle creature in a pot beside a ramen pack under big red 3D Korean letters.](docs/images/ads.jpg)

*Left to right: ads 001 v2, 002, 003, 004 and 005 v2.*

## Contents

- [What it does and does not do](#what-it-does-and-does-not-do)
- [How it works](#how-it-works)
- [Gallery](#gallery)
- [Repo map](#repo-map)
- [Requirements](#requirements)
- [Setup](#setup)
- [Make a new ad](#make-a-new-ad)
- [lines.json reference](#linesjson-reference)
- [Vibes and languages](#vibes-and-languages)
- [Writing scenes.js](#writing-scenesjs)
- [Optional 3D with Blender](#optional-3d-with-blender)
- [Kinetic typography](#kinetic-typography)
- [Sound](#sound)
- [The tape finish](#the-tape-finish)
- [Quality checks](#quality-checks)
- [Heavy work, battery and Google Colab](#heavy-work-battery-and-google-colab)
- [Troubleshooting](#troubleshooting)
- [Known limits](#known-limits)
- [Tools and licences](#tools-and-licences)
- [Responsible use](#responsible-use)
- [Licence](#licence)

## What it does and does not do

It does:

- keep the words, voices, captions, effects and timing of an ad in one file;
- make several voice takes per line, transcribe each one and choose the best fit;
- make instrumental music, and sung choruses with some hand work;
- draw every frame in a headless browser, with lettering timed to the frame;
- render 3D props in Blender when an ad needs them;
- write two finished versions, with and without English captions;
- check timing, scripts, flashing, loudness and whether the speech can still be understood in the mix.

It does not:

- **Turn a prompt into a video.** Someone, usually Claude Code, writes each ad's `scenes.js`.
- **Install itself.** There is no one-command installer. See [Setup](#setup).
- **Guarantee the language.** The language checks are done by AI, not by native speakers.
- **Include finished videos,** voice takes, music, 3D frames, models or reference footage. Git ignores all of them.
- **Post anything.** Output is a local file.

## How it works

```mermaid
flowchart TD
    B["brief.md: joke, shots, tools"] --> L["lines.json: words, voices, captions, timing"]
    L --> C["scripts/check_lines.py and AI language checks"]
    C --> G{"Person approves the script?"}
    G -- "no: reword" --> L
    G -- "yes: kit/ad.py approve" --> V["kit/voice.py: takes, then pick"]
    G -- yes --> M["kit/music.py: music takes"]
    G -- yes --> D["blender/shots.py: optional 3D frames"]
    G -- yes --> S["scenes.js and the vibe's vibe.js"]
    V --> X["kit/mix.py: voice, music, effects"]
    M --> X
    D --> R["kit/render.mjs: picture and caption layers"]
    S --> R
    R --> T["kit/tape.py: old-tape finish"]
    T --> F["ffmpeg joins picture and sound"]
    X --> F
    F --> Q["Final checks: flashes, speech, frames"]
```

1. **One source.** Each script reads `lines.json`. Move a line there and its voice slot, caption, effects and lettering move with it.
2. **Settings are layered.** `languages.json` sets the font and voice for each language. A vibe sets the look and the default music. The ad can override the music settings.
3. **Every frame is a pure function of its number.** There is no playback state, so any frame can be drawn alone and several browsers can draw in parallel.
4. **The picture has layers.** The main picture, the captions and the 3D props are separate, so captions can get a lighter tape effect and stay readable.
5. **The approval gate is in code.** `kit/ad.py` stores a fingerprint of the approved wording. Voice, music and mix stop if the wording no longer matches it.

The full working method for Claude Code is in [SKILL.md](.claude/skills/retro-ad/SKILL.md), and the project rules are in [CLAUDE.md](CLAUDE.md).

## Gallery

Finished videos are not in this repo. Each folder has the script, the drawing code and a brief.

| Ad | Joke in plain English | Language | Look | How it was made |
|---|---|---|---|---|
| [001 Adventure](productions/001-adventure/brief.md) | The AI chatbot's usage limit runs out, so a frantic ad sells you a real adventure instead. | Japanese lead, with Chinese and Korean bursts and a spoken English slogan | Red and orange sunburst, chasing bulbs, tape clock | Blender props under 2D type. Made before the shared kit, so it has its own older scripts. 15 s |
| [001 v2](productions/001-adventure-v2/brief.md) | The same. | Japanese, with the English slogan in a Japanese accent | The same | Moved to the shared kit. Reuses v1's 3D frames. 15 s |
| [002 Zero Bugs!](productions/002-zero-bugs/brief.md) | A factory swears its software has no bugs while insects take over the ad. It gives up: want to see bugs? Go outdoors. | Mandarin (mainland), one spoken English slogan | Flat-blue state-TV factory advert | Flat drawing in code. 16.5 s |
| [003 Asli Ghaas](productions/003-asli-ghaas/brief.md) | "Real Grass" is sold as the miracle cure for prompting: no Wi-Fi, no battery, no limit. | Hindi | Bright 1980s-90s Indian product advert | Flat drawing in code. 16.8 s |
| [004 Janhit Mein Jaari](productions/004-janhit-mein-jaari/brief.md) | A grave public health warning about prompting loses its composure and becomes a song about going outside. | Hindi | Grainy black and white, then colour | Flat drawing and a sung chorus. 19.5 s |
| [005 Bul-Jja-Jja](productions/005-bul-jja-jja/brief.md) | Everyone swears the noodles are not spicy while their bodies say otherwise. Tiny grandma finds them bland. | Korean | Sunny 1980s cut-paper commercial | Flat drawing, led by moving type. 18 s |
| [005 v2](productions/005-bul-jja-jja-v2/brief.md) | Add water, get fire: a sleeping noodle block wakes up as a fire creature. The Korean words for water and fire differ by two small strokes, which become its horns. | Korean | Glossy 3D toys on flat colours | Blender 3D with 2D type. 18 s |
| [005 v3](productions/005-bul-jja-jja-v3/brief.md) | A tragic breakup in the rain. Egg is not heartbroken; it is eating spicy noodles. | Korean | Fake K-drama, noodles in a leather jacket | Blender 3D, with words as objects in the scene. 18 s |

## Repo map

| Path | What is there |
|---|---|
| [CLAUDE.md](CLAUDE.md) | Project rules that Claude Code reads |
| [.claude/skills/retro-ad/SKILL.md](.claude/skills/retro-ad/SKILL.md) | The step-by-step method for a new ad |
| [languages.json](languages.json) | Font, voice and home vibe for each language |
| [kit/](kit) | Shared engine: settings and approval (`ad.py`), voices (`voice.py`), music (`music.py`), effects (`synth.py`), mix (`mix.py`), drawing (`draw.js`, `index.html`), frame renderer (`render.mjs`), Blender helpers (`b3d.py`), tape finish (`tape.py`), power check (`power.py`), fonts |
| [vibes/](vibes) | One folder per look: `vibe.js` draws, `vibe.json` sets the voice style and music, and all but `taiwan-hype` have a `guide.md` |
| [productions/](productions) | One folder per ad: `brief.md`, `lines.json`, `scenes.js`, and sometimes `blender/`, `audio/` and build scripts |
| [scripts/](scripts) | Checks (`check_lines.py`, `check_flash.py`, `check_voice.py`), reference-video analysis (`analyse.py`), heavy-job runner (`gpu.sh`, `heavy.py`, `colab_*`) |
| [scripts/colab-packages/](scripts/colab-packages) | Exact Python package versions for three environments |
| [docs/style-bible.md](docs/style-bible.md) | Measurements of the genre: pacing, colours, type motion, tape effects |
| [docs/tools.md](docs/tools.md) | Tools tried, commands, licences, disk use |
| [docs/learnings.md](docs/learnings.md) | What went wrong with the Hindi ads and what fixed it |
| [docs/vibe-research.md](docs/vibe-research.md) | Research behind each look, with guesses marked |
| [docs/analysis-bakeoff.md](docs/analysis-bakeoff.md) | Comparison of video-analysis tools |
| [docs/ideas.md](docs/ideas.md) | Ideas not built yet |

Git ignores everything generated: every `out/` folder, `tools/`, `models/`, `.venv*/`, `.colab/`, and WAV, MP4 and MOV files.

## Requirements

It was built on one machine: Windows 11, an NVIDIA laptop GPU with 8 GB and 32 GB of RAM. Nothing else has been tested as the main machine. Google Colab's Linux machines run the heavy steps through a compatibility layer.

| Need | Version in the repo | Used for |
|---|---|---|
| Git for Windows (Git Bash) | not recorded | All `.sh` scripts |
| NVIDIA GPU with CUDA | 8 GB was enough: voices peaked at 5.1 GB, music at 5.8 GB | Voices, music, Whisper, Blender |
| ffmpeg and ffprobe on `PATH` | not recorded | Encoding, loudness, tape |
| Python launcher with 3.11, plus `python` on `PATH` | 3.11 | Tape, flash check, small scripts. Needs `numpy` |
| Node.js | v24.14.1 | Drawing frames |
| Headless Chromium | 159.0.8154.6 on Colab | Drawing frames |
| Blender | 5.2 (5.2.3 on Colab) | Only for ads with 3D |
| ntsc-rs, standalone build | 0.9.7 | Tape look |

Recorded disk use: 4.2 GB for the Qwen voice model, 9.4 GB for the music model, and 5.0 and 6.2 GB for the voice and music environments.

### Windows-specific parts

| Where | What it assumes |
|---|---|
| All documented commands | Python environments use `Scripts/python`, not `bin/python` |
| `scripts/gpu.sh`, `scripts/heavy.py` | Git Bash (`pwd -W`, `cygpath`) and Windows process control (`pywin32`) |
| `kit/tape.py` | `tools/ntsc-rs/app/ntsc-rs-windows-standalone/bin/ntsc-rs-cli.exe` |
| `kit/render.mjs` | Chromium under `%LOCALAPPDATA%\ms-playwright`. `CHROME` overrides the browser, but the `LOCALAPPDATA` variable must be set either way |
| Build and Blender scripts in `productions/` | `py -3.11`, and Blender at `C:\Program Files\Blender Foundation\Blender 5.2\blender.exe` |
| `productions/005-bul-jja-jja-v2/build.sh` | PowerShell, a CPU mask for one 24-thread processor, and NVIDIA's `h264_nvenc` encoder |

## Setup

There is **no one-command installer**, and the original Windows install commands were not written down. The closest record is [scripts/colab_setup.sh](scripts/colab_setup.sh), which rebuilds the same setup on Linux with the same versions. The steps below say what must exist and what is recorded.

### 1. Python environments

Create these in the project root. The names matter, because scripts and documented commands use them.

| Folder | Python | Main packages | Package list |
|---|---|---|---|
| `.venv-tts` | 3.12 | Qwen3-TTS, Whisper, librosa; torch 2.9.1+cu128 | [tts.txt](scripts/colab-packages/tts.txt) |
| `.venv-music` | 3.12 | ACE-Step's packages; torch 2.7.1+cu128 | [music.txt](scripts/colab-packages/music.txt) |
| `.venv-hindi` | 3.11 | Chatterbox, Demucs, Kokoro; torch 2.9.1+cu128. Only for Hindi and for separating singers | [hindi.txt](scripts/colab-packages/hindi.txt) |
| `.venv-colab-cli` | not recorded | `google-colab-cli` 0.8.1, `psutil`, `pywin32`. Needed by `scripts/gpu.sh`, even when plugged in | none |
| `.venv-analysis` | not recorded | OpenCV, PySceneDetect, Whisper, yt-dlp 2026.12.12. Only for studying reference videos | none |

This is how the Colab script fills an environment (Linux paths, shown for `tts`). It has not been recorded as tested on Windows:

```bash
uv venv -q --clear --python 3.12 $T/tts
uv pip install -q --python $T/tts/bin/python --index-strategy unsafe-best-match --extra-index-url https://download.pytorch.org/whl/cu128 torch==2.9.1+cu128 torchaudio==2.9.1+cu128
uv pip install -q --python $T/tts/bin/python --index-strategy unsafe-best-match --extra-index-url https://download.pytorch.org/whl/cu128 --no-deps -r $AD/scripts/colab-packages/tts.txt
```

The Colab script also installs `sox` for the voice environment. The repo does not say whether Windows needs it.

### 2. Frame renderer

```bash
npm i --prefix tools/hyperframes hyperframes@0.10.68
```

This brings in `puppeteer-core`, the only part the renderer uses. You also need a Playwright headless Chromium. The command used to download it is not recorded. To use another headless Chromium, set `CHROME` to its path.

### 3. Tape look

Get the ntsc-rs 0.9.7 standalone build from its [GitHub releases](https://github.com/valadaptive/ntsc-rs/releases). Unpack it so that the command-line program is at `tools/ntsc-rs/app/ntsc-rs-windows-standalone/bin/ntsc-rs-cli.exe`.

### 4. Music model

`kit/music.py` expects the ACE-Step 1.5 code in `tools/music/ACE-Step-1.5`. The Colab script uses this version:

```bash
git clone https://github.com/ACE-Step/ACE-Step-1.5 tools/music/ACE-Step-1.5
git -C tools/music/ACE-Step-1.5 checkout 2e59c9d00d62c86ddb3d3b779203a20663f001f7
```

Its weights go in `models/acestep`.

### 5. Voice models

`kit/voice.py` downloads Qwen3-TTS and Chatterbox from Hugging Face into `models/` when first used, unless you set `HF_HOME`. Whisper `large-v3-turbo` downloads itself.

### 6. Blender and Colab, both optional

- Install Blender 5.2 in its default folder if the ad has 3D.
- For heavy jobs on battery, sign in to Google Colab once from a real terminal window. The number is which signed-in browser account to use; the default is 0, the first one.

  ```bash
  .venv-colab-cli/Scripts/python scripts/colab_login.py 0
  ```

### 7. Test what you can

These checks need no models (the flash check needs `numpy`):

```bash
python scripts/check_lines.py --selftest
py -3.11 scripts/check_flash.py --selftest
python scripts/check_lines.py productions/002-zero-bugs/lines.json
python kit/ad.py show productions/002-zero-bugs
```

`.venv-tts/Scripts/python kit/voice.py selftest` tests the voice helpers, and `.venv-colab-cli/Scripts/python scripts/heavy.py selftest` tests the job runner against a pretend Colab.

## Make a new ad

With Claude Code, open the repo and ask for one, for example "make another ad about X". The [retro-ad skill](.claude/skills/retro-ad/SKILL.md) then leads the work. The same steps by hand, from the project root in Git Bash:

```bash
export PYTHONIOENCODING=utf-8
D=productions/006-my-ad
O=$D/out
```

**1. Write the brief.** Create `$D/brief.md`: the joke in one line, the hero object, the language, a shot table with frame numbers, and a tool choice for each job. [Ad 002's brief](productions/002-zero-bugs/brief.md) is a good short model.

**2. Write the lines.** Create `$D/lines.json` (see the [reference](#linesjson-reference)) and check it. Font arguments are optional, need `fontTools`, and report missing characters.

```bash
python scripts/check_lines.py $D/lines.json
python scripts/check_lines.py $D/lines.json ko=kit/fonts/BlackHanSans-Regular.ttf
```

**3. Check the language.** For every non-English line, the project asks for its reading, its literal meaning, a blind back-translation by a fresh agent and a naturalness review.

**4. Get approval.** Print the script and show it to the person who decides:

```bash
python kit/ad.py show $D
```

Only after a clear yes to exactly that script:

```bash
python kit/ad.py approve $D
```

This writes an `approved` code into `lines.json`. It covers each line's `id`, `lang`, `text`, `say`, `sub` and `voice`. If any of those change, voice, music and mix refuse to run until the script is approved again. Timing changes do not need a new approval.

> The code does not stop `kit/render.mjs` or Blender before approval, and the code does not cover sung `lyrics`, `design` descriptions or text typed directly into `scenes.js`. The project rule still applies to all of them.

**5. Make the voices.** The default is six takes a line.

```bash
bash scripts/gpu.sh .venv-tts/Scripts/python kit/voice.py gen $D --takes 6
bash scripts/gpu.sh .venv-tts/Scripts/python kit/voice.py pick $D
```

For Hindi, run `gen` with `.venv-hindi/Scripts/python` and `pick` with `.venv-tts/Scripts/python`. Add `--only l2,l5` to `gen` to redo single lines.

**6. Make the music.** The numbers are seeds.

```bash
bash scripts/gpu.sh .venv-music/Scripts/python kit/music.py $D 11,22
```

Listen to the results in `$D/audio/out/music/`, then name your choice in `lines.json`, for example `"music": {"take": "ace_11"}`.

**7. Mix.**

```bash
bash scripts/gpu.sh .venv-tts/Scripts/python kit/mix.py $D
```

**8. Draw stills first.** Write `$D/scenes.js`, then look at a few full-size frames with the tape look on:

```bash
bash scripts/gpu.sh node kit/render.mjs $D --frames 26,60 --out $O/stills
bash scripts/gpu.sh py -3.11 kit/tape.py $O/stills/0026.png $O/stills/0026-tape.png
```

**9. Build both finals.** Only some ads have a build script. Copy [ad 005's build.sh](productions/005-bul-jja-jja/build.sh) into your folder and change `D` and the output file name. It mixes the sound, draws the picture, draws each caption layer, adds the tape look and joins everything. Then:

```bash
bash scripts/gpu.sh bash $D/build.sh
```

**10. Check the finished files,** not the parts:

```bash
py -3.11 scripts/check_flash.py $O/my-ad-captions.mp4
bash scripts/gpu.sh .venv-tts/Scripts/python scripts/check_voice.py $D/lines.json $O/my-ad-captions.mp4
```

Watch it, listen to it, and step through every transition. When the ad is finished, give back any Colab machine with `bash scripts/gpu.sh stop`.

### Renderer options

`node kit/render.mjs productions/<ad>` accepts:

| Option | Meaning | Default |
|---|---|---|
| `--layer main\|subs\|nocaps` | Picture, caption layer, or the on-screen `note` box only | `main` |
| `--range 0-47` | First and last frame | whole ad |
| `--frames 26,60` | Only these frames | none |
| `--out` | A folder for PNG files, an `.mp4`, or an `.mov` that keeps transparency | `out/<layer>` in the ad |
| `--workers 4` | Browsers drawing in parallel | 4 |
| `--scale 1` | Size of a video output | 1 |

It also reads three environment variables: `CHROME` (browser path), `GPU` (use the graphics card for drawing) and `SEQ_DIR` (another folder of 3D frames).

## lines.json reference

A small, valid example. Its Korean lines come from ad 005 v2.

```json
{
  "lang": "ko",
  "vibe": "korea-cm-song",
  "fps": 30,
  "frames": 180,
  "voice": {"clear": true},
  "music": {"take": "ace_11", "level": 0.13},
  "fx": [
    {"snd": "whoosh", "shot": "s2", "dt": -0.1, "gain": 0.3, "pan": 0.3},
    {"snd": "stamp", "shot": "s2", "dt": 0.4, "gain": 0.35}
  ],
  "lines": [
    {"id": "l1", "shot": "s1", "start": 0, "end": 75, "lang": "ko", "voice": true, "mood": "Grave, urgent warning.", "text": "절대\n물 붓지 마세요!", "say": "절대 물 붓지 마세요!", "sub": "Whatever you do, don't add water!"},
    {"id": "w1", "shot": "s2", "start": 75, "end": 180, "lang": "ko", "voice": false, "caption": false, "text": "물", "sub": "Water (big word on screen)"},
    {"id": "l2", "shot": "s2", "start": 85, "end": 160, "lang": "ko", "voice": true, "mood": "Sudden, bossy, gleeful order.", "text": "물 올려!", "sub": "Put the water on!"}
  ]
}
```

It passes `check_lines.py` as it is. The mix also needs a file `audio/out/music/ace_11.wav`, which step 6 makes.

### Top level

| Key | Needed | Meaning |
|---|---|---|
| `lang` | yes | Lead language: `ja`, `ko`, `zh-Hant`, `zh-Hans` or `hi` |
| `vibe` | yes | Folder name in `vibes/`. It must be the language's home vibe unless `mix` is set |
| `fps` | yes | Use 30. The renderer, Blender helper, clock and flash check all assume it |
| `frames` | yes | Total length in frames |
| `lines` | yes | The lines, with shots in playing order. The first shot must start at frame 0 |
| `approved` | written by `ad.py` | Code of the approved wording. Do not edit it |
| `mix` | no | Reason for breaking the one-language rule. Any text allows a second language, another vibe or more than one English line |
| `voice` | Hindi only | Voice settings, below |
| `music` | for the mix | Music settings, below |
| `song` | no | Sung part, below |
| `fx` | no | List of sound effects, below |
| `seq` | no | Where a shot's 3D frames are, from the project root: `{"s1": "productions/001-adventure/blender/out/s1"}` |

### Each line

| Key | Needed | Meaning |
|---|---|---|
| `id` | yes | Unique name, also used for voice files |
| `shot` | yes | Shot name. A shot starts at its earliest line and lasts until the next shot starts |
| `start`, `end` | yes | Whole frame numbers. `end` is exclusive |
| `lang` | yes | Any language in `languages.json`, including `en` |
| `voice` | yes | `true` if it is spoken, `false` for a sign or on-screen text |
| `text` | yes | On-screen words. `\n` starts a new row |
| `sub` | yes | Plain English: the caption, and the meaning shown for approval |
| `say` | no | What the voice reads, if different from `text` |
| `mood` | no | Delivery note for the Qwen voices. Chatterbox ignores it |
| `take` | no | Force one take, with an optional speed: `"l3_7@1.0"`. Speed-up is limited to 1.15 |
| `speaker` | no | Another ready-made Qwen voice for this line |
| `design` | no | Invent a voice from a description (Qwen VoiceDesign). Lines by the same character need exactly the same text |
| `delay` | no | Start the voice this many seconds into the line |
| `duck` | no | How many dB the music drops under this voice. Default 8. Effects drop 4 dB less |
| `sung` | no | `true` if the words are sung in the music. `music.py ... song` uses its text as lyrics |
| `caption` | no | `false` hides the English caption |
| `screen` | no | `false` keeps the line out of the caption layer. Your `scenes.js` must also leave its text undrawn |
| `note` | no | Draws `text` as a small notice box. An older feature that no current ad needs |

`check_lines.py` does not check that `shot` and `voice` are present, but the other scripts need both on every line.

### `voice`

| Key | Meaning |
|---|---|
| `clear` | `true` keeps the voice out of the old-TV filter and makes it warmer and less nasal |
| `room` | Adds a public-hall echo, for example `0.5` |
| `guide` | Hindi: clip that gives accent and rhythm |
| `tone` | Hindi: clip that gives the sound of the voice. It can be the same clip |
| `blend` | Hindi: 0 to 1, how much of the tone clip's identity is mixed in. Default 0 |
| `exaggeration`, `cfg` | Hindi: passed to Chatterbox. Ad 003 uses 0.9 and 0.4; ad 004 uses 0.45 and 0.4 |

For Hindi, `guide`, `tone`, `exaggeration` and `cfg` are required.

### `music`

Values here override the vibe's.

| Key | Meaning |
|---|---|
| `take` | File name in `audio/out/music`, without `.wav`. The mix needs it |
| `caption`, `bpm`, `key` | What to ask the music model for. The mix also uses `bpm` and `key` to line up beats and tune the closing chord |
| `level` | Loudness of the music. Default 0.16 |
| `stop` | `{"shot": "s7", "dt": 0.33}` silences the music from there until the closing chord |

### `song`

| Key | Meaning |
|---|---|
| `caption`, `bpm`, `key` | Required to make sung takes |
| `lyrics` | Words to sing. If missing, the lines marked `sung` are used |
| `take` | Chosen file. It replaces the music from `shot` to the end, and removes the closing chord |
| `shot` | Where the song starts. Required with `take` |
| `from` | Seconds to skip at the start of the file |

### `fx`

| Key | Meaning |
|---|---|
| `snd` | Function name in [kit/synth.py](kit/synth.py): `alarm`, `birds`, `buzz`, `cheer`, `clink`, `crickets`, `ding`, `droop`, `fanfare`, `hatpop`, `rumble`, `sparkle`, `splash`, `stamp`, `steam`, `ticks`, `typing`, `unplug`, `whoosh` |
| `gain` | Loudness. Required |
| `shot` | The effect is timed from the start of this shot. Without it, from the last beat |
| `dt` | Seconds before (negative) or after that point |
| `pan` | -1 left to 1 right |

## Vibes and languages

| Vibe | Look | Home language |
|---|---|---|
| [taiwan-hype](vibes/taiwan-hype/vibe.js) | Turning sunburst, chasing bulbs, fat outlined type | `zh-Hant`, Taiwan Chinese |
| [china-state-tv](vibes/china-state-tv/guide.md) | Flat blue, stiff layout, typed serif lettering | `zh-Hans`, mainland Chinese |
| [india-doordarshan](vibes/india-doordarshan/guide.md) | Inked cartoon on painted sets, or a grey printed notice | `hi`, Hindi |
| [korea-cm-song](vibes/korea-cm-song/guide.md) | Sunny cut-paper shapes, fat lettering that acts | `ko`, Korean |

`languages.json` also names `japan-showa` as the home vibe for Japanese, but **that vibe has not been built**. A Japanese ad needs another vibe and a `mix` note, as in ad 001 v2.

An ad normally uses one language, its home vibe and at most one English line. `check_lines.py` enforces this unless `mix` is set.

### Add a vibe

1. Create `vibes/<name>/vibe.json` with `voice` (a style sentence) and `music` (`caption`, `bpm`, `key`).
2. Create `vibes/<name>/vibe.js`. It sets `window.VIBE = K => ({ ... })` and returns:

   | Key | Meaning |
   |---|---|
   | `c` | Colours `ACC`, `PAPER` and `MAIN` |
   | `STY` | Named lettering styles. The kit's own type needs `fills`, `in`, `out` and `ext` |
   | `PAL` | Named background palettes |
   | `CONF` | Confetti colours. The kit cycles through six |
   | `background(x, o, f)` | Draws behind each shot |
   | `frame(x, f)` | Optional border on top |
   | `load()` | Optional extra fonts |
   | `clock` | `false` removes the tape clock |

   Anything else you return, such as drawing helpers, reaches the ad as `V.<name>`.
3. Add a `guide.md` with the feel, the colours, what to avoid, and what is only a guess.

### Add a language

1. Put a font in `kit/fonts/` and its licence in `kit/fonts/lic/`. Variable fonts need `VF` in the file name.
2. Add an entry to [languages.json](languages.json):

   | Key | Meaning |
   |---|---|
   | `name`, `accent` | Used in voice instructions, including the accent for an English slogan |
   | `vibe` | Home vibe |
   | `font`, `ref` | Font file, and a sample character for measuring height and loading the font |
   | `voice` | `engine` is `qwen` (with `speaker` and `language`) or `chatterbox` (Hindi model only) |
   | `whisper` | Language code for sung music. The speech checks use the first two letters of the language key instead |
   | `full` | Full-width characters with tight punctuation |
   | `unit` | `"word"` animates whole words, for scripts whose letters join |
   | `open`, `cornerMarks`, `markShift`, `tall`, `gap` | Fine adjustments to lettering: open small counters, move punctuation, taller letter boxes, letter spacing |
3. Add a script test to `scripts/check_lines.py`, and a text clean-up branch to `reading()` in `kit/voice.py` if spelling varies.

## Writing scenes.js

`scenes.js` returns `SHOTS` (settings) and `DRAW` (one function per shot). The engine draws the background, calls your function, then draws the frame, transition and clock. This minimal file fits the example above:

```js
window.SCENES = (K, V) => {
const { W, H } = K, { C, lay, type, slam } = V;
const SHOTS = { s1: { pal: 'none' }, s2: { pal: 'none', into: 'iris' } };
const fill = (x, colour) => { x.fillStyle = colour; x.fillRect(0, 0, W, H); };
// one row of lettering, each syllable landing 4 frames after the last
const row = (x, f, text, y, size, style, t0 = 0) =>
  type(x, lay(x, text, 540, y, size).map((a, i) => slam(a, f, t0 + i * 4)), style);

const DRAW = {
  s1(x, f, [l]) { fill(x, C.SKY); l.text.split('\n').forEach((t, i) => row(x, f, t, 700 + i * 260, 230, 'sun', i * 10)); },
  s2(x, f, [sign, l]) { fill(x, C.LEMON); row(x, f, sign.text, 620, 520, 'water'); row(x, f, l.text, 1150, 230, 'hot', 10); },
};
return { SHOTS, DRAW };
};
```

- `x` is a 1080x1920 canvas context, `f` is the frame number **inside the shot**, and the third argument is the shot's lines.
- Read words from the lines rather than typing them again, so they always match the voice.
- Avoid `Math.random` and stored state. `K.rnd(n)` gives repeatable random numbers.
- Keep key content inside x 80-1000 and y 260-1500. Captions sit near y 1580.

| `SHOTS` key | Meaning |
|---|---|
| `pal` | Palette name from the vibe |
| `into` | Transition into the shot: `iris`, `blinds`, `spin` (7 frames each) or `mosaic` (5). Leave out for a hard cut |
| `hero` | Scale, x shift and y shift of the 3D layer |
| `line` | Width of the white sticker outline round 3D. Default 9 |
| `cy` | Background centre height |
| `ground`, `floor` | Height of the object's feet, and `'shadow'` or `'podium'` under them |
| `frame` | `false` hides the vibe's border |

The kit passes helpers in `K`, including `hero` (3D layer), `headline` and `stack` (flying type), `counter`, `confetti`, `burst`, `sparkle`, `badge`, `ribbon` and `speedLines`. Flying type has four entry styles: `zoom`, `drop`, `slide` and `spin`. The Korean vibe uses its own type functions (`lay`, `slam`, `type`), as in the example, and its styles do not work with `K.headline` or `K.stack`.

## Optional 3D with Blender

An ad with 3D has `blender/shots.py`. Each shot function builds its scene and returns a `pose(f)` function and its best still frame. [kit/b3d.py](kit/b3d.py) supplies materials, mesh helpers, easing, camera, lights and rendering. A minimal sketch:

```python
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../kit'))
import b3d as B

def s1():
    B.stage('D8281C')
    box = B.obj('box', B.boxes([((0, 0, .5), (1, 1, 1))]), B.mat('red', 'D61E0A', .3, coat=1), bevel=.05)
    def pose(f): box.rotation_euler = (0, 0, B.rad(4 * f))
    return pose, 10

B.run(__file__, dict(s1=s1))
```

```bash
BL="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
bash scripts/gpu.sh "$BL" -b --python-exit-code 1 -P $D/blender/shots.py -- --shot s1 --still 20 --scale 50 --samples 24
bash scripts/gpu.sh "$BL" -b --python-exit-code 1 -P $D/blender/shots.py -- --shot s1 --frames 0-74 --samples 48
```

- Frames go to `blender/out/<shot>/0000.png` with a transparent background. The renderer uses a shot's frames only when all of them exist. Until then it prints a message and draws a placeholder wherever `K.hero` is called.
- Rendering uses Cycles and stops if there is no NVIDIA OptiX GPU.
- In ad 005 v2, a full-size frame at 48 samples took 1.2-1.5 s.
- Render small first. Ad 005 v2's [preview.sh](productions/005-bul-jja-jja-v2/preview.sh) makes quick moving previews, [stills.sh](productions/005-bul-jja-jja-v2/stills.sh) makes test stills, and [render3d.sh](productions/005-bul-jja-jja-v2/render3d.sh) makes the final frames.

Many ads do not need 3D. Flat drawing won the comparisons in ads 002, 003 and 005 v1, because the 3D test frames went muddy under the tape look or did not match.

## Kinetic typography

The words are part of the acting: they slam, shiver, swell, drip or fly off in time with the voice. An **echo trail** draws the same word again at earlier moments, faded and shifted in colour, behind the crisp word.

![Six echo-trail tests, three frames each, with Korean words. 1: rainbow copies stacked above the word. 2: red and blue outlines rushing out from one giant syllable. 3: pale blue copies dripping down from the word. 4: red outlines trailing a swinging word. 5: brown wavy ribbons hanging from the word like noodles. 6: coloured copies circling, then snapping into one yellow word.](docs/images/echo-type.jpg)

| No. | Variation | What the copies do |
|---|---|---|
| 1 | Rising stack | The word slams down and rainbow copies stay stacked above it |
| 2 | Crash tunnel | One syllable per zoom, with outlines rushing at the viewer |
| 3 | Weeping drips | Copies run down like wet paint, each syllable at its own speed |
| 4 | Neon swing | The word swings from side to side and red afterimages lag behind |
| 5 | Noodle ribbons | Copies pile into dark ribbons that wriggle |
| 6 | Orbit and snap | Copies circle, then snap into the word on the hit |

The code is in [type-test/scenes.js](productions/005-bul-jja-jja-v3/type-test/scenes.js). Each variation is one 60-frame shot. To draw them all:

```bash
bash scripts/gpu.sh node kit/render.mjs productions/005-bul-jja-jja-v3/type-test --out productions/005-bul-jja-jja-v3/type-test/out/main.mp4
```

This is a drawing test, not an ad. Its lines have no English meanings, so `check_lines.py` fails it.

Rules that came from making the ads:

- Hold each word still for at least 10 frames so it can be read.
- Draw all outlines first, then all fills, so no letter cuts into its neighbour.
- Animate whole words in Hindi, because the letters join.
- Keep one background colour behind full-screen syllables. Changing colours plus a large slam measured 8 flashes a second.

Measured slam timings are in the [style bible](docs/style-bible.md).

## Sound

- **Voices.** Qwen3-TTS speaks Japanese, Korean, Chinese and English; Chatterbox Multilingual Hindi speaks Hindi. `pick` trims each take, transcribes it with Whisper, and scores it on words, length, pitch range and distance from the character's usual pitch. `take` overrides the choice, because the score cannot hear charm.
- **English slogans** are spoken in the lead language's accent. Two kinds of take are made: `k` reads `say`, which you can spell in the lead language's letters; `e` reads the English text with an accent instruction.
- **Music.** ACE-Step 1.5 makes 20 s takes at the vibe's tempo and key. The mixer lines up the beat, cuts the track and adds its own closing chord.
- **Singing.** Add the word `song` to make sung takes: `kit/music.py $D 11,22 song`. A very short sung line often comes out unsung, so repeat it in `lyrics` and cut out one good pass. Bringing the singers forward was done with one-off scripts: [ad 004's three steps](productions/004-janhit-mein-jaari/audio/song) and [ad 005's ending.py](productions/005-bul-jja-jja/audio/ending.py).
- **Effects** are made from numbers in [kit/synth.py](kit/synth.py), not from recordings.
- **Mix.** `kit/mix.py` writes `mix.wav`, with an old-TV tone of about 130-4300 Hz, and `mix_full.wav`, with the full range. Both are at about -14 LUFS with peaks below -1 dBTP. It also saves separate music, effects and voice files.

The Hindi guide clips in [vibes/india-doordarshan/voices](vibes/india-doordarshan/voices/README.md) are synthetic. No real person was recorded.

## The tape finish

`kit/tape.py` shrinks the picture to a 360x640 signal, runs it through ntsc-rs, then scales it back to 1080x1920. It adds slight sideways jitter, a slow vertical weave, a soft glow, a noisy strip along the bottom edge and a pale one-frame scratch every 47 frames. The settings come from measuring a reference clip.

```bash
py -3.11 kit/tape.py in.mp4 out.mp4 --subs subs.mov
py -3.11 kit/tape.py in.png out.png --glitch 0
```

| Option | Meaning |
|---|---|
| `--subs` | Transparent caption layer (MOV, PNG or a PNG pattern). It gets a much lighter effect so it stays readable |
| `--glitch 84,180:0.4` | Three-frame tearing bursts at these frames, with optional strength. Kept for later: the owner preferred the plain look |
| `--lines 640` | Height of the tape signal |
| `--fps 30` | Frame rate |

Small or thin details vanish at this resolution, so judge every design with the tape look on.

## Quality checks

| Check | What it shows | What it does not show |
|---|---|---|
| `scripts/check_lines.py` | Required text, frame timing, voice overlap of 6 frames at most, right writing system, one-language rule, missing glyphs if you name a font | That the words are correct, natural or funny |
| AI language review | Another AI reads the same meaning and finds the line natural | What a native speaker would say. **No native speaker has checked the published scripts** |
| `kit/ad.py show` | Whether the current wording is the approved wording | Who approved it |
| `kit/voice.py pick` | Whisper's transcript, pitch and length of each take | Accent quality, dullness, stray thumps or charm |
| `scripts/check_voice.py` | What Whisper hears in the finished mix, six listens a line | Reliable results for singing or invented names |
| `scripts/check_flash.py` | Fails above 3 flashes in any second | Red-only flashes or exact WCAG areas. It is not a certified broadcast test |
| `kit/mix.py` | Exact length, about -14 LUFS, peak below -1 dBTP | Whether the balance sounds good |
| Looking at full-size frames | Small faults that contact sheets hide | Anything, if skipped |

Example: [ad 001's language review](productions/001-adventure/language-review.md) gives a reading, literal meaning and confidence for each line, and lists lines to show a native speaker.

## Heavy work, battery and Google Colab

`scripts/gpu.sh` runs any heavy command where there is power:

| Situation | What happens |
|---|---|
| Plugged in | Runs on the laptop, one job at a time |
| Weak charger | Runs, with a warning that the battery is draining |
| Unplugged during a laptop job | The job pauses until the charger is back |
| On battery at the start | Runs on Google Colab: an L4 GPU, else a T4 with high RAM, else a plain T4 |
| No Colab GPU free | Tries again every 5 minutes for 30 minutes, then stops. If the charger returns, it runs locally |
| Connection lost | Run the same command again and it picks the job up |

```bash
bash scripts/gpu.sh status
bash scripts/gpu.sh stop
POWER=battery bash scripts/gpu.sh node kit/render.mjs productions/002-zero-bugs
```

`status` shows power and jobs, `stop` gives back the Colab machine, and `POWER=battery` sends a job to Colab while plugged in. An unused machine gives itself back after 20 minutes, or 3 hours if a job is running or its results are waiting. `stop --drop` also throws away a running job. Colab use may consume your compute units.

Always name the ad's folder (`productions/...`) in the command. Otherwise its files are not sent and no results come back.

Heavy scripts refuse to start directly on battery. When plugged in, they also run without `gpu.sh`, but you lose the queue and the pause.

**What is uploaded to Google:**

- `kit/`, `scripts/`, `vibes/` and `languages.json`;
- the named ad's files that Git tracks or would track, so **any new file you put in that folder and do not ignore**;
- the ad's `audio/out`, and its 3D frames if the command draws, including frames from another ad named in `seq`;
- a finished video or picture in `out/`, only if the command names it.

Files named `.env`, models, and other ads the command does not use are not sent. `.mov` and `-taped.mp4` files stay on the machine that made them. Only files under `productions/` come back. If a file also changed on the laptop, Colab's copy is saved beside it with `.colab` in the name.

## Troubleshooting

| Problem | Cause and fix |
|---|---|
| `STOP: the user has not approved this script` | The wording is new or changed. Run `kit/ad.py show`, get a yes, then `approve` |
| `STOP: on battery` | Use `bash scripts/gpu.sh <command>`, or plug in |
| `Colab sign-in needed` | Run `scripts/colab_login.py` in a real terminal window |
| Python fails printing Asian text | Set `PYTHONIOENCODING=utf-8` |
| `NO TAKE FITS` | Every take is too long. Make more takes, shorten the line or widen its slot |
| `OVERRUN` | The chosen take is longer than its slot and hides the next line. Choose another |
| Voice is clear alone but lost in the mix | Lower `music.level`, raise the line's `duck`, or choose the take inside the mix |
| Voice sounds muffled or nasal | Set `"voice": {"clear": true}` |
| Hindi has an English accent | The guide clip is English. Use a Hindi clip for `guide` and the other one for `tone` |
| Sung word loses its last consonant | Spell it with a vowel in the lyrics: "promp-tah". Keep the on-screen word |
| A character's invented voice changes between lines | `design` voices drift. Use the narrator or a ready-made `speaker` for a character with several lines |
| `3D s1: 20/48 frames, using the placeholder` | Some Blender frames are missing. Render the whole shot |
| Preview of a later shot fails | The renderer always draws frame 0 first, so `s1` must exist |
| Too many flashes | Keep one background colour behind big type and use smaller slams |
| Black Han Sans becomes a block in 3D | Its strokes fill in when extruded. Build large 3D letters from strokes, as in ad 005 v2 |
| Outline swallows a small 3D object | Lower `line` for that shot |
| Voice generation runs out of GPU memory | A batch of 4 fits in 8 GB and a batch of 8 does not. Close other GPU programs |
| Windows error 3221225794 when starting ffmpeg | Too many builds and checks at once. Run them one after another |

More detail: [docs/learnings.md](docs/learnings.md) and [docs/tools.md](docs/tools.md).

## Known limits

- **You cannot rebuild the exact finished ads from this repo.** The approved voice takes, music and 3D frames are not included. New ones will differ, and the notes say one take in ad 003 cannot be remade by the kit.
- Ads 001 v2, 002, 003 and 004 have no build script of their own.
- Ad 005 v2 expects music made for v1 (`ace_11`, `ending-A`) in its own `audio/out/music`. No script copies it there.
- Ad 001 v1 uses its own older scripts, not the kit.
- The pipeline is fixed at 1080x1920 and, in practice, 30 fps.
- The `japan-showa` vibe is missing.
- Most looks rest on web research, and many details are marked as guesses. Video was studied only for the Taiwanese look (one modern sample ad) and the Indian look (a compilation, after ads 003 and 004 were made).
- One voice setting covers a whole Hindi ad, so its delivery cannot change from line to line.
- `scripts/gpu.sh` queues jobs, but not strictly first come, first served.
- The skill refers to a separate personal skill, `recreate-viral-video`, that is not in this repo. The steps above work without it.

## Tools and licences

These notes come from [docs/tools.md](docs/tools.md) and are not legal advice. Check each project's current terms before you rely on them.

| Tool | Used for | Licence noted in this repo |
|---|---|---|
| Blender 5.2 | 3D | GPL. The pictures you make are yours |
| ntsc-rs 0.9.7 | Tape look | ISC, MIT and Apache-2.0 files |
| Qwen3-TTS 1.7B | Voices | Apache-2.0, code and weights |
| Chatterbox Multilingual Hindi | Hindi voices | MIT. Adds an inaudible AI watermark |
| Kokoro-82M | Hindi guide clips | Apache-2.0 |
| ACE-Step 1.5 | Music and singing | MIT, code and weights. Asks users to say AI was used and to check originality |
| Demucs 4.1.0 | Separating singers | MIT code. No separate licence was found for the weights |
| Whisper large-v3-turbo | Speech checks | MIT |
| google-colab-cli, psutil, pywin32 | Colab and job control | Apache-2.0, BSD, PSF |
| yt-dlp, PySceneDetect | Studying reference videos | Unlicense, BSD-3-Clause |
| ffmpeg, Node.js, Chromium, puppeteer-core, HyperFrames | Encoding and drawing | Not recorded here |

**Fonts**, all under the SIL Open Font License 1.1, with licence texts in [kit/fonts/lic](kit/fonts/lic): Dela Gothic One, Noto Sans TC, Noto Sans SC, Noto Serif SC, Black Han Sans, Baloo 2, Rozha One, Anton, Archivo Black and Barlow Semi Condensed.

## Responsible use

- **No real person's likeness,** in pictures or voice. Characters here are invented and all voices are synthetic. Do not use this to clone a real voice.
- **No copied music, logos or film assets.** Homage to a genre is fine. Study reference ads, but never reuse their sound or pictures.
- **Real names need care.** Ad 001 mentions Claude and Indiana Jones in its words. This is an independent, unofficial project, not affiliated with or endorsed by Anthropic, Lucasfilm, Disney, or by any broadcaster whose era inspired a look. If your ad names a real brand, say in the post that it is a parody.
- **Say that AI was used** for voices and music.
- **Ask a native speaker** before publishing anything where a mistake would matter.
- **Mind flashing.** Keep it to 3 full-screen flashes a second or fewer, and do not treat the bundled check as medical or broadcast clearance.

## Licence

**No licence has been chosen for this project yet.** The code is public to read, but it is not open source by default: without a licence, normal copyright applies and you have no general permission to reuse, change or redistribute it. Ask the owner first.

The bundled fonts are separate and keep their own SIL Open Font License, in [kit/fonts/lic](kit/fonts/lic). Third-party tools and models keep their own licences too.
