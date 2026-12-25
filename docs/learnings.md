# Learnings from the Hindi ads (003 and 004, 2026-12-24)

What worked, what failed, and the other paths that exist. Tools and licences are in `docs/tools.md`; unbuilt ideas in `docs/ideas.md`.
"User" means the user judged it by ear or eye. "Measured" means a script checked it. "Guess" means nobody has tested it.

## Script
- **Closing lines must truly rhyme.** The first endings nearly rhymed and the user rejected them. Fixed with khaas/ghaas and aao/lagao.
- **Get a grammar and echo review, not only a translation check.** It caught "Naya" (should be "Nayi") and a phrase too close to a film song.
- **Deadpan delivery is welcome.** The product is plainly lawn grass; adults only in the family shot.
- **AI language checks are not fully blind.** An agent that has seen the project guesses the topic. A local model with no context (`qwen3:8b`) was
  a better blind test; it misread only "Ab bas kijiye" and "Dhoop se darr".

## Speaking voices
| Problem | Cause | What worked | Other paths |
|---|---|---|---|
| Foreign accent ("bilko") | An English guide clip passes on its accent | Accent and rhythm from a Hindi clip, tone from another clip (`guide` and `tone` in `lines.json`) | `blend` sets how much of the tone voice's identity is mixed in (0.35 used) |
| "Muffled and nasal" (user) | Old-TV filter cut the voice above 4.3 kHz, and the pitch had been raised | Filter only the music, no pitch raise, dip near 1 kHz (`"clear": true`) | For a deliberately old, distant voice, leave `clear` out |
| Music drowned the voice (user) | Music too loud, dipped too little | Quieter bed (`"level": 0.12`) and `"duck": 14` on each line | Lower single lines only |
| Dull delivery (user) | Picked by speech-checker score | Offer 3-4 samples over the real music and let the user pick | Raise `exaggeration` (0.9 for the woman, 0.45 for the grave man) |
| Loud thump after a line (user heard it) | The voice model left a stray sound after the last word | `drop_blip` in `kit/voice.py` cuts a short sound that follows a quiet gap | Use another take |
| "Ghaas" heard as "Khaas" | Soft first consonant in some takes | Check the product name in the final mix. The sample the user had picked was also the clearest | Make more takes of that line only |

- **The speech checker cannot hear thumps, dullness or charm.** All of its scores were fine while the user heard a spike. Scan loudness as well.
- **One voice setting for a whole ad is flat.** Real ads of the period change delivery inside one ad: see the voice section in
  `vibes/india-doordarshan/guide.md`. Our two ads do not do this yet.
- Tried and not chosen: Kokoro (clear but flat; still useful as a Hindi guide clip). Not tried: Indic Parler-TTS (needs a Hugging Face sign-up).

## Singing
- **Spell for the singer, not for the screen.** "Prompt" lost its "t", because three consonants leave no vowel to sing on. "Promp-tah" fixed it (user's
  idea; "prom-pat" was rejected). The on-screen word did not change.
- **Special "hold this vowel" marks backfire.** They turned "ghaas" into "ghaos". Repeating an ordinary vowel letter was safer.
- **Same seed plus new spelling stays close to the same tune.** So find a tune the user likes first, then repair words.
- Splitting the lyrics into short rows made the singing worse. The chosen chorus runs at 120 bpm, slower than the first try (144).
- **Bring singers forward** by separating them with Demucs, levelling them, and putting the band back lower.
- The speech checker is unreliable on singing. Use it to reject broken takes ("lagagaga"), never to choose.
- **Other paths, all tried:**
  - Splice one word from a sister take (same seed, same timing): it fixed "ghaas".
  - Stretch one vowel in place: it works, but can sound unnatural.
  - Add a synthetic "t" sound: the checker still did not hear it.
- **Fallback, sampled but not used:** the announcer chants the line over the music.
- The steps are one-off scripts in `productions/004-janhit-mein-jaari/audio/song/`, run in order 1, 2, 3. A sung chorus needs about 9 s, so plan for it early.

## Pictures and lettering
- **Draw every outline first, then every letter.** Otherwise the outline of one row covers vowel signs of the row above. Row spacing at least 1.2x.
- Whole words pop in, never single letters, because Hindi letters join. A list of frames in `title` times each word to the singing.
- Flat drawing beat a Blender pack after the tape look was applied.
- Grass needs overlapping rows that run past the bottom edge, or blade ends and cut-off bodies show.
- Small faults showed only at full size: chopped grass, a black line along the bottom, a spring too pale to see.

## Checks and running
- **Python's `\W` deletes Hindi vowel signs.** Any text clean-up needs its own Hindi branch, as in `reading()` in `kit/voice.py`.
- `kit/render.mjs` always draws frame 0 first, so shot `s1` must exist before any other shot can be previewed.
- Changing sound only needs a new mix joined to the finished pictures. No new render.
- Two full builds plus a speech check at once made Windows fail to start `ffmpeg` (error 3221225794). Run the speech check after the renders.
- Measuring folder sizes with `du` took over two minutes. Do not chain it before useful work.
- To keep a job off the graphics card on Windows, set `CUDA_VISIBLE_DEVICES=-1`. An empty value is ignored.
- The family shot in ad 003 sits exactly at the flash limit (3 in one second). Check again if that shot changes.

## At risk
The approved voice takes, music and final videos are only in `out/` folders, which git ignores. Deleting them loses the approved versions: take `l8_9` in ad 003 cannot be remade by the kit.
