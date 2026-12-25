# Video analysis comparison

Tested 24 Dec 2026 on `Sample AD/Video-86688.mp4` (23.8 s, scenes mostly 1-2.5 s).
Nothing was uploaded and no API key was used.

**Use our own `scripts/analyse.py`.** It is the only option that gives frame-exact times, and it shows the frames around
each cut. The on-screen text, read from the sheets, must correct the transcript.

| | claude-video (`/watch`) 0.3.2 | claude-video-vision 1.4.0 | `scripts/analyse.py` |
|---|---|---|---|
| Known changes found (14, within 0.2 s) | 13, missed 16.6 | 13, missed 16.6 | 14 |
| False cuts | none; 5 wipes counted twice | none; 5 wipes counted twice | 1 (f38, a big character landing) |
| Times shown | Whole seconds | Whole seconds | Time and frame number |
| Frames for this clip | 20, taken at the changes | 48, at 2 a second | 107 on sheets, plus 8 around each cut |
| Scene coverage | Never shows 全家大小, 攏會曉用 or the end card; many frames are mid-wipe | Every scene, but wipes and type entrances are mostly missed | Every scene and wipe |
| Local transcript | Works through WhisperX, installed by hand here; one block for the whole clip | Works, but timing is lost: see below | Works, with word times |
| Loudness | No | Yes | Yes |
| Setup | ffmpeg only for frames; WhisperX and its small model took about 3 min and over 0.5 GB | npm install and build, 186 MB | Small project environment; reuses system PyTorch and Whisper |
| Licence | MIT | MIT | Ours; PySceneDetect is BSD-3-Clause, Whisper is MIT |

Our threshold was chosen on this same clip, so 14 of 14 is a best case. Check `cut_sheet_*.jpg` on each new video.

## Transcript against the on-screen text
| On screen | Whisper large-v3-turbo (ours, and claude-video-vision) | WhisperX small (`/watch` default) |
|---|---|---|
| 克勞德五點六, 來了啦, 寫文章 | Correct | Correct |
| 寫程式 | Correct | 寫城市, wrong |
| 一百萬個, 隨便你讀 | Correct | Correct |
| 鬆餅動畫 | 松柄, wrong | Correct |
| 免打電話, 打字就通, 全家大小 | Correct | Correct |
| 攏會曉用 (Hokkien) | 都會驕傲, wrong | 龍也飄勇, wrong |
| 厝內有這台 (Hokkien) | 出來有這台, wrong | 促來武器呆, wrong |
| 代誌免煩惱 (Hokkien) | 台事不用還樂, wrong | 呆幾輪還樂, wrong |

Turbo writes Simplified characters here; they were converted before comparing. Neither model handles Taiwanese Hokkien.

## What went wrong
- **claude-video-vision loses speech timing on the Python Whisper route.** It expects JSON from Whisper's screen output, but
  Whisper prints plain text. The whole transcript came back as one entry at 00:00:00.
- **Both repos round times down to whole seconds**, so several changes share one timestamp. Their detectors do find exact
  times internally; the user never sees them.
- **Large cached Whisper file was incomplete or damaged.** Its checksum failed, so Whisper downloaded it again (1.5 GB) into
  `~/.cache/whisper`.
- PySceneDetect's default adaptive detector found only 6 changes. The content detector at 22 worked better.

## Not tested
- Cloud modes (Gemini, Groq, OpenAI) of either repo: they need a key and upload media.
- claude-video-vision's default whisper.cpp route: `whisper-cli` is not installed. Its functions were called directly from a
  small script, not through Claude's plugin system.
- `/watch` was run from its script, not installed as a skill.

Both repos remain useful: `/watch` for long videos from a URL, and claude-video-vision for a quick 2-frames-a-second look.
Read at commits `03ceb42` and `4a4f990`; copies are in `tools/analysis/`, which git ignores.
