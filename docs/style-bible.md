# Style bible: retro Asian TV ad

Ingredients taken from `Sample AD/Video-86688.mp4` (720x1280, 30 fps, 715 frames, 23.8 s). Pick what suits the
video, change it, or leave it out. This is not a template, and the order below is not a running order.

**M** = measured from full-size 30 fps frames. **E** = estimated by eye. Frame numbers start at 0. Pixel sizes are for
the 720-wide reference: **multiply by 1.5 for 1080x1920**.

## Structure and pacing
- Reference order: name shouted twice, hero on a stage, four benefits, "whole family", reassurance, name shouted
  over changing colours, end card. Each scene has one idea, one prop and one short line.
- Scene lengths in frames (M): 66, 63, 43, 48, 55, 98, 26, 26, 76, 69, then a 60-frame colour run and an 85-frame
  end card. Typical is 45-75. Two 26-frame scenes in a row make a "quick, quick" beat.
- Something new lands every 15-30 frames inside a scene: title, then prop, then slam or banner, then sparkle (E).
- The 98-frame scene stays alive by adding parts: 15 min, strike-out, 4 min, then three "快!" bursts.
- The end card stays put for its last 70 frames; only colour cycling, confetti and a slow prop sway move.

## Palettes (M, main colour clusters after the tape look; start slightly more saturated)
| Mood | Dark ray | Light ray | Accent |
|---|---|---|---|
| Opening red | #741418 | #A7191D | #D5362F |
| Hero blue | #2355AF | #4B8ACA | #DE4023 banner, #FEE56F stage |
| Orange | #F97912 | #FA9A27 | #FDBD3D centre |
| Green | #157549 | #4A9C55 | #7EBF65 centre, #F6B913 type |
| Red and orange | #D5181F | #E85629 | #F3972B centre, #424A7C counter |
| Sky | #2E96C4 | #7EB8BF | #DADBB8 centre, #D34944 type |
| Yellow | #F6AC0E | #F8C542 | #FCE073 centre, #E74542 type |
| Pink | #F74359 | #F9797E | #F9A49D centre |
- Neighbouring scenes change hue family, so each cut reads even without sound.
- White is never pure: #F6EFDE to #CFC8B9.

## Background and border
- Two-tone sunburst, about 10-12 ray pairs, lighter at the centre, turning slowly (E).
- Bulb border: dots about 10 px wide, about 36 px apart, 13 px from the edge. One in three is lit, and the lit one
  moves about every 2-3 frames (M). Dim bulbs are brown-orange.
- Thin green and pink "laser" lines sweep through the centre in shout scenes. Small confetti after each hit.

## Type
- Heavy rounded sans for shouts, brush or clerical script for the "traditional" lines. Mix them between scenes.
- Layers: flat fill, thick contrasting outline, solid offset shadow down and right. Pairs seen: yellow/red,
  white/blue, red/white, blue/white.
- Shout characters are about 140 px tall (20% of width); titles about 85-100 px (E).
- **Slam** (M, f11-f16): once solid, a character is 3.3x size, then 2.4, 1.7, 1.3, 1.07 and 1.0 on successive
  frames. Before that it fades in, even larger, over 1-2 frames (E). The next character starts 3-4 frames later, so three
  characters take about 15 frames. Easing is a fast ease-out with no bounce; a small tilt straightens as it lands.
- **Swing-in title** (M, f70-f86): characters grow from a point near the centre along an arc, about 1 frame apart,
  each settling in 8-10 frames.
- **Slide-in title** (M, f132-f140): characters arrive from both sides with ghosts and settle in about 8 frames.
- **Drop-in title** (M, f221-f232): characters fall from above, about 1 frame apart.
- **Echo trail:** 3-5 older copies at falling opacity, gone 2-4 frames after landing (E). In the colour run, 8 or more
  tinted copies stack upwards (f585-f601), then downwards (f602-f629), growing with distance.
- **Colour cycling** (M): after landing, a highlight moves along the characters every 4-5 frames (about 7 a second).
  This is small-area only. Orange, yellow and white for warm type; white and #4BB8E8-like cyan (E) for cool type.
- **Banner:** opens from its centre in about 4 frames (f97-f100), then the characters slam in 2-3 frames apart.

## Props
- Clean, slightly glossy cut-out object with a 3-4 px off-white outline, on a stage disc or floating.
- Pop-in (M, f630-f637): 0.35, 0.75, 1.0, 1.1, 1.12, 1.06, 1.02, 1.0 of final size.
- Spin-in: about 1.5 turns in 12 frames (E, f67-f79). At rest: sway of a few degrees and slight breathing (E).
- Four-point sparkles on corners. Starburst stickers for tiny interjections. Counter digits roll, then lock left to right.

## Transitions (M)
| Type | Example | Frames |
|---|---|---|
| Mosaic, about 80 px tiles in random order | f66-f69, f501-f504 | 4 |
| Circle iris out from centre | f129-f134 | 6 |
| Horizontal blinds, about 18 strips | f172-f178 | 7 |
| Page spin: old scene turns and shrinks away | f220-f226, f373-f378 | 6-7 |
| Star wipe with a yellow edge | f275-f280, f425-f430 | 6 |
| Hard cut | f399 | 0 |
- **White pop:** the first 1-2 frames of every non-cut transition are mixed about half with white. Average brightness
  rises 25-55 levels out of 255. This gives much of the snap.
- The next scene's type is already moving during the wipe, so there is no dead time.
- **Do not copy:** the background changes colour every 7-8 frames at f585-f630 (4 a second). That is over our limit of 3 full-screen
  changes a second. Use 11 frames or more, or change only the type.

## Tape look: low-res and glitchy
Apply this to the finished picture, below the English subtitles if they must stay readable.

| Effect | Reference value | Status |
|---|---|---|
| Real detail | About 320 px across and 560-640 px down inside 720x1280. Shrinking to 320 wide and back changes almost nothing (46-52 dB PSNR) | M |
| Brightness edge softness | 5 px across, 4 px down (10-90% width) | M |
| Colour smear | 13-14 px across, 4 px or less down. Few clean edges to measure (22) | M, small sample |
| Colour shift | Colour sits 5-7 px to the right of brightness; no vertical shift | M |
| Noise | 2.5-3 levels out of 255 on the cleanest frames, 1-1.7 elsewhere because compression removed some. Grain is 2-3 px wide | M |
| Row streaks | Faint, about 0.6 levels, irregular, strongest about 7-10 px apart | M |
| Sideways jitter | Whole frame moves: 0.5 px typical, 2 px full range, new value every frame | M |
| Row-to-row wobble | 0.2 px, so nearly none | M |
| Vertical weave | Smooth bob, 1.4 px full range, every 17 frames (0.57 s). A 3 px dark edge shows at the top for 4-5 frames of each cycle | M |
| Tape-edge noise | Static strip along the bottom 8 px, on every frame. Noise 8-20 levels | M |
| Vertical scratch | 1 px pale line, full height, for exactly 1 frame every 47 frames (f0, 47, 94 ... 705), at a random x | M |
| Specks | Tiny 1-2 px high dashes, white or dark, one frame each | E |
| Vignette | Corners about 8-14% darker. Partly the sunburst's own centre glow | M, mixed |
| Clock | Small amber `20:59:57` readout, opening scene only | M |

**Not in the reference:**
- No tearing, rolling picture or displaced bands. Border bulbs were tracked over 641 frames and never moved out of
  line. The only two odd readings, at f681 and f714, were confetti.
- No regular scanlines. A spectrum test found no fixed spacing. Compression may have hidden faint ones.
- No RGB-split glitch, datamosh or signal-loss frames.

So the "glitchy" feel comes from colour smear, jitter, weave, edge static, one-frame scratches and white pops. If a video
needs more, add a 2-4 frame tear or tracking band on one or two hits, and call it our addition.

**Starting recipe at 1080x1920** (E, tune by eye): shrink brightness to about 480x900 and scale back; blur colour
about 20 px across only and move it 8-10 px right; add 3-level grain; jitter 0.75 px; weave 1 px each way every 17 frames;
12 px static strip at the bottom; 1-2 px scratch every 47 frames. Check that small characters still read.

## Sound
- Loudness -14.2 LUFS, true peak -6.1 dB, range 2.7 LU (M). It is loud and flat, with no quiet passage.
- Narrow, old-TV tone: 99% of energy is below about 4.1 kHz, with a steep fall above 5 kHz (M).
- Rising sweeps, visible in the spectrogram, lead into many transitions (E).
- **Hit timing is a weak finding:** in 5 of 11 scene changes the nearest strong onset is 4-5 frames after the change
  starts, about when the wipe finishes (M). Voice and music could not be separated, and onsets come every 10 frames or
  so, so some matches may be chance. Placing the hit on the landing is a sensible starting point.
- One shouted phrase per scene. Speech is close to continuous until about 22 s, then the tail fades for about 1.5 s (M).
- Tempo is not reliable from the mix: the low end weakly suggests about 133 BPM.

## Language and safety touches
- Lead language is Traditional Chinese, with Taiwanese Hokkien for the warm, local lines (攏會曉用, 厝內有這台, 代誌免煩惱).
- The end card carries a small yellow strip: 自己做好玩的 不是官方廣告, "made for fun, not an official ad".
