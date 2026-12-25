# 001: Claude limit reached, time to adventure

- **Joke:** the usage limit runs out, so a frantic TV ad sells you an actual adventure.
- **Hero:** a chunky cream retro laptop with a face-free screen; gains a brown fedora and satchel. An original
  adventurer spoof: no actor likeness, film logo, film music or official Claude logo.
- **Lead language:** Japanese. Bursts: Traditional Chinese, Korean. Subtitles: English, except on the end card: the English slogan is spoken
  in a Japanese accent, never shown (user request, 2026-12-24).
- **Format:** 1080x1920, 30 fps, 450 frames (15 s). Keep key content inside x 80-1000, y 260-1500; English captions sit lower, near y 1580 (user request).

## Shots (frames are 0-based, end exclusive)
| Shot | Frames | Picture | Palette | Transition out |
|---|---|---|---|---|
| s1 limit | 0-48 | Laptop on sunburst, red warning pops on screen | red | hard cut |
| s2 wilt | 48-84 | Laptop droops, sweat drops | blue | iris |
| s3 hat | 84-132 | Fedora drops onto laptop, sparkle | orange | blinds |
| s4 temple | 132-180 | Hat laptop swapped for golden idol on pedestal | green | page spin |
| s5 boulder | 180-240 | Boulder chases laptop towards camera | brown/yellow | hard cut |
| s6 counter | 240-288 | Flip counter to 1,000,000% | red/gold | mosaic |
| s7 map | 288-336 | Red line crosses an old map | sky blue | iris |
| s8 hero | 336-450 | Hat laptop hero pose, confetti, end card | red/orange | end |

## Layers
Blender gives transparent RGBA PNG sequences at `blender/out/<shot>/0000.png` (frame 0 = start of shot).
The 2D comp adds sunburst, borders, type and transitions. Then tape look, then subtitles, then audio.

## Finish (user request: glitchy and low-res, like the reference)
- Whole picture is genuinely reduced to a low-res tape signal, then scaled back up to 1080x1920: soft detail,
  colour bleed, noise, slight horizontal wobble, tape clock overlay.
- No glitch bursts in this ad: the user saw them and preferred the plain tape look. Saved for `docs/ideas.md`.
- Headlines must still read. English subtitles get a lighter version of the effect. No fast full-screen flashing.

## Tool choices
Tests and licences are in `docs/tools.md`.

| Job | Picked | Why for this ad |
|---|---|---|
| Laptop, boulder, idol, map | Blender | The boulder chase and hat drop need real depth and weight |
| Flying type, transitions | Canvas page | Same picture as HyperFrames in under a third of the time |
| Tape look | ntsc-rs | Real colour smear, close to the reference |
| Voices | Qwen3-TTS CustomVoice | One tool for Japanese, Chinese, Korean and the accented English |
| Music | ACE-Step, seed 11 | Lands on the 150 BPM grid that the cuts follow |

- **Slogan:** take `l10_k10` at 1.12x with the music 15 dB down. Whisper heard it correctly in 6 of 6 listens ("Cloud" for "Claude").
- **User verdict, 2026-12-24:** the accented slogan "sounds great".
- **Still needs a person:** No native speaker has checked the lines.
