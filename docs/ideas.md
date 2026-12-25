# Ideas to try later

## The ad that goes wrong (from the user, 2026-12-24)
A cheerful retro TV ad starts to break, as if something is happening behind it, and suddenly turns dark. The user's
reference is the reality-breaking "incursion" feeling of *Loki*: borrow the feeling, not Marvel's designs, names, sounds or music.

- **Ready now:** `productions/001-adventure/audio/tape.py --glitch` gives tearing, colour split and static. The user saw
  it on a still and called it "definitely usable" for this. It was left out of ad 001.
- **How it could build:** one wrong frame early on that is easy to miss; the clock stalls or runs backwards; the
  jingle drops in pitch; one line of text changes to a warning; colour drains; the sunburst turns into a dark rift; silence.
- **Good use:** the break is the cut into the main video, so the hype clip hands over to the real topic.
- **Watch for:** flashing stays at 3 per second or less, and any changed foreign text needs the language check too.

# After the Hindi ads (2026-12-24): ideas, nothing built yet
Best first. The user stopped this work to save the learnings first, so ask before building.

1. **Let the voice change inside one ad** (the user's main note after sharing real 1980s-90s ads). Whisper, sweet, sultry, big announcer, song.
   Today `"voice"` in `lines.json` is one setting for the whole ad. Let a line override it: its own guide clip, `exaggeration`, `cfg`, speed and echo.
   - Needs one synthetic guide clip per delivery. Whether Chatterbox copies a whisper from its guide clip is untested: try one line first.
   - Other path: Qwen3-TTS VoiceDesign writes a delivery from a description, but does not speak Hindi, so it can only supply the tone.
   - Cheap tricks that need no model: closer and drier sound for a whisper, music almost off under it, then a loud line right after.
   - Different characters can also carry the change: a child, a grandfather, a neighbour, then the announcer.
2. **Lock and back up approved recordings.** One command writes the chosen `take` into `lines.json` and saves small copies where git keeps them.
3. **One build command that redoes only what changed**, then prints one report: words heard, flashes, length, loudness, transitions sheet.
   A sound-only change should never render pictures again.
4. **Voice auditions in one step.** Several voices, two lines each, over the ad's real music. Three rounds were needed this time because the first samples had no music.
5. **Move the chorus steps into `kit/`** (sing with several spellings, separate, mix, rank) in place of `audio/song/` in ad 004.
6. **First-come graphics queue** in `scripts/gpu.sh`, which also clears the lock of a killed job. Same as item 1 of "Do first" below.
7. **Smaller final files.** They are 135-165 MB because the tape grain is stored at very high quality. Ad 001 capped them at 24 Mbit/s.
8. **An older look for `india-doordarshan`:** rougher ink, slightly misprinted colours, hand-painted backgrounds. Offered to the user, not answered yet.
9. **Scan for stray sounds in the finished mix**, sung parts included. Today only spoken takes are cleaned.

# Ways to speed up the pipeline
Brainstormed 2026-12-24, during ad 001. "Seen" means it cost time in this run; "guess" means untested.

## Where the time went (seen)
- **Waiting for the graphics card, not rendering.** Blender sat in the queue from 13:10 to at least 13:27 behind voice and
  music jobs. A full 2D render takes only 41 s, and the tape effect 20-60 s.
- **One-off setup.** Installing and testing voice, music, tape and analysis tools. Most of this is now paid for.
- **Comparing tools.** The video-analysis comparison took about 40 minutes. Its answer is now in the skill's log.
- **Late discoveries.** Small text failing under the tape look, and the walnut boulder, were found after the work was "done".

## Do first (small effort, large gain)
1. **Fair graphics-card queue.** `scripts/gpu.sh` lets whoever checks first go next. Make it first come, first served, with
   picture work ahead of extra sound takes, and a short maximum per job.
2. **Fewer takes, then more only if needed.** Make 2-3 voice takes and 2 music takes; add more only for lines that fail the
   transcript or length check. This run queued 8 takes per line and 12 music versions.
3. **Look test in the first 10 minutes.** Put one rough frame through the whole chain (3D, text, tape) and show it to the
   user before building all scenes. It catches unreadable text and wrong looks early.
4. **Reuse the finished parts.** Move the renderer, tape script, voice script, mixer, line checker and fonts from ad 001 into
   a shared `kit/` folder. A new ad then needs only its text, props and colours. Reuse the parts, not the look.

## Do next (medium effort)
5. **Prop library.** Save each Blender prop as its own file (hat, laptop, idol, satchel, map) and link it into new videos.
6. **Rough 3D first.** Low-res previews and tiny grey stand-ins until timing is approved, then one full render.
7. **Render only what changed.** Keep finished scenes; redo a scene only if its script, text or props changed.
8. **Skip 3D where it does not show.** After the tape look, real detail is only about 320 pixels wide. Flat or still props
   can be one 3D image moved in 2D. Rendering 3D at half size may look the same: test it on one shot. (guess)
9. **One command to build everything.** Text check, voices, 3D, 2D, tape, mix, final checks, in that order.
10. **Smaller agent jobs.** Give each agent one result and a time limit, and have it show its first picture early.

## Bigger bets (test before trusting)
11. **Run heavy jobs on Google Colab**. See the section below.
12. **Split sound and picture by time of day.** Make a bank of jingles, whooshes and announcer voices overnight, then pick.
13. **Batch several ads.** Load the voice model once and record lines for three or four ads together. (guess)
14. **Ad recipes.** Save scene types ("name slam", "big number", "chase", "end card") with timing, so a new ad is chosen from
    parts and then broken where it needs surprise.

## Do not cut
The language check, the user's approval of stills, viewing full-size frames, and listening to the sound. They are quick, and
each catches mistakes that would mean a full redo.

## How to tell if it worked
Note the start and end time of each stage for ad 002 in the skill's `kit-log.md`, and compare it with this run.

# Google Colab as a second graphics card (user's idea, 2026-12-24)
**Decided 2026-12-24:** Colab is the option for Blender when the laptop is on battery. Steps are in `docs/tools.md`.
**Original goal:** voice and music run on Colab while Blender uses the laptop, so nothing waits in one queue. Not tested.

## What we know
- Google AI Ultra includes 1,000 Colab compute units a month on the 5x tier and 2,000 on the 20x tier, with higher access to
  powerful graphics cards and longer runtimes ([plans page](https://one.google.com/about/google-ai-plans/)).
- Google has an official, Apache-2.0 [Colab MCP server](https://github.com/googlecolab/colab-mcp) that supports Claude Code.
  It links Claude to a Colab notebook open in the browser, where Claude can add and run cells
  ([announcement](https://developers.googleblog.com/announcing-the-colab-mcp-server-connect-any-ai-agent-to-google-colab/)).
- `colab-mcp` already shows as connected for this project (`.venv-colab/`). Sessions that were open before it was added may
  need a restart to see its tools.
- Colab limits remote control and skipping the notebook screen on free runtimes. Paid plans lift this while units remain
  ([FAQ](https://research.google.com/colaboratory/faq.html)). Our kinds of job are not named either way.
- Runtimes stop when idle and their machines are deleted, so results must be copied out at the end of each job.

## Best jobs to move, in order
| Job | Why | Catch |
|---|---|---|
| Music (ACE-Step) | Small text in, small audio out; a larger model than 8 GB allows becomes possible | Model downloads again on each new machine |
| Voices (Qwen3-TTS) | Same; many takes at once | Same |
| Blender final render | Frames can be split across machines | Tested: works, but slower than the laptop (see the result below). Scenes are code, so the upload is 28 KB |
| 2D render, tape look, mix | Do not move: about a minute each on the laptop | |

## Result of the first test (Blender on an L4, 2026-12-24)
Shots `s1` and `s8` of ad 001, 162 frames, through a script since replaced by `scripts/heavy.py`. The pictures match the laptop's.

| Stage | Colab L4 | Laptop |
|---|---|---|
| Set up Blender | 35 s | none |
| First still, mostly one-time GPU preparation | 137 s | not measured |
| `s1`, 48 frames | 88 s | 79 s |
| `s8`, 114 frames | 160 s | 130 s |

- **Not worth it as the default.** All 450 frames would take about 13-14 min (estimate), plus connecting and saving by hand. The laptop
  makes frames, voices and music one after another in about 14 min. A fair queue in `scripts/gpu.sh` is the better fix.
- **Still useful** on battery or the travel charger, or when a job does not fit in 8 GB (untested).
- Not measured: compute units used, faster cards, several machines at once.

## First test (one job, then decide)
1. Open a Colab notebook with a graphics card, start a fresh Claude session, and confirm it can run a cell.
2. Make the same two music takes on both machines. Time everything: start-up, downloads, making, copying back.
3. Keep it only if the total is clearly shorter, or if both machines working at once shortens the whole ad.
4. Write times and units used in the skill's `kit-log.md`.

## Rules
- Save models on Google Drive if repeated downloads turn out to be the slow part.
- Only upload what the job needs. No passwords, personal photos or unreleased client work without asking.
- Never depend on it: every job must still run on the laptop.


# Could After Effects or something else replace Blender? (2026-12-24)
"Measured" is from ad 001. "Judgement" is reasoning that nobody has tested here.

## Short answer
- **After Effects is not a replacement for Blender in this pipeline.** It is mainly for 2D motion and finishing. It would compete
  with our 2D renderer, which already takes about a minute for the whole ad (measured).
- **Faster?** Probably not for a script-driven ad. It could be faster for *you* making small changes by hand. (judgement)
- **Fewer tokens?** Not for building from nothing: Claude would still design every scene, through a bulkier tool. Possibly yes with a
  finished template, where Claude only changes words, colours and pictures. A template of our own code gives the same saving. (judgement)


## After Effects: for and against
| For | Against |
|---|---|
| You can see and drag things on a timeline | Project files are closed binary files: hard for Claude to read, compare or keep in git |
| Large choice of ready templates and effects | Paid, so it breaks the open-source goal and limits sharing the pipeline |
| Rendering can be scripted: `aerender`, or [nexrender](https://github.com/inlife/nexrender) for filling templates from data | Unattended rendering has unclear licence terms; check Adobe's before relying on it |
| Community tools let Claude control it, e.g. [mcp-aftereffects](https://github.com/kumoproductions/mcp-aftereffects) and [after-effects-mcp](https://github.com/a-y-ibrahim/after-effects-mcp) | None found from Adobe. They can run scripts on the computer, so read them first. Many small tool calls can use more tokens than one script |

**Best use here:** a finishing step. Claude builds the layers; you import them into After Effects or Resolve and adjust by hand.

## Alternatives to Blender for the 3D part
| Option | Speed | Tokens | Look | Verdict |
|---|---|---|---|---|
| **Blender, faster renderer (EEVEE)** instead of Cycles | Often several times faster in public tests, but not always | Almost none: a settings change plus fixing lights | Slightly less realistic; the tape look may hide it | **Test first** |
| **Blender, fewer pixels**: half size or fewer samples | Up to about 4x fewer pixels | Almost none | Tape look keeps only about 320 px of detail | **Test first** |
| **One 3D still, moved in 2D** | Seconds instead of minutes per scene | Fewer: no 3D animation to write | Fine for stands and pop-ins; not for the boulder or opening laptop | **Test second** |
| **three.js** (3D in the web page we already render) | Likely fast, and one tool for 2D and 3D | Unknown: props must be rebuilt or exported | Good product look needs work | Try on one prop |
| **Free ready-made 3D models** | Saves modelling time | Far fewer: modelling was most of the 3D work | Depends on the model; check each licence | Try for ordinary props |
| **DaVinci Resolve / Fusion** | Unknown | Unknown | Strong finishing and colour | Hand finishing |
| **Unity or Godot** | Real-time | More set-up code | Good | Too much for 15 s ads |
| **AI video or image models** | Slow on 8 GB; Colab may help | Few | Drifts between shots; text breaks | Backgrounds only |

# Next phase: make the pipeline cheaper and faster
The user wants this explored after ad 001 is delivered.

## Starting point (measured in ad 001)
| Job | Tokens reported by its agent | Time |
|---|---|---|
| 2D text and motion, with three rounds of fixes | 311,000 | about 30 min of work |
| Video analysis and tool comparison | 265,000 | about 40 min |
| Blender props and scenes | 218,000 | about 60 min, partly spent waiting for the graphics card |
| Language review and line checker | 98,000 | about 4 min |
| Skill tests, blind translation, web reading | about 253,000 | short |
| Voice, music and tape | 302,000 | about 87 min, partly spent waiting for the graphics card |

That is about 1.45 million tokens, not counting the main conversation. **Tokens go on designing, looking at pictures and
redoing work. Rendering uses none.** So a faster renderer saves time, while reuse and fewer review rounds save tokens.

## Experiments, best expected value first
1. **Render test:** boulder scene in Cycles, EEVEE, half size and fewer samples. Compare after the tape look. Saves time.
2. **Shared kit and scene recipes:** build a second ad by changing only `lines.json`, colours and props. Aim for under a quarter of
   the tokens of ad 001. Saves both.
3. **Style rules up front:** give agents the final tape look, safe areas and minimum text size at the start. Most 2D fix rounds came
   from learning these late. Saves tokens.
4. **Cheaper looking:** check one small contact sheet first, and open full-size frames only for scenes that changed. Saves tokens.
5. **Fewer, better-matched agents:** none for small jobs, and a smaller model for routine work such as takes, file checks and
   transcripts. Saves tokens.
6. **Skip settled comparisons:** use the skill's `kit-log.md` instead of testing tools again. Saves both.
7. **Colab for sound**, as described above. Saves time only.
8. **After Effects trial, only if hand editing matters to you:** rebuild one scene as a template and compare time and tokens.

## Fair test
Change one thing at a time. Record minutes, tokens, number of fix rounds, and whether the user can tell the results apart.
