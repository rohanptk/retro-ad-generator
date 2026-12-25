# 005: Bul-Jja-Jja (불짜짜)

- **Joke:** everyone swears the noodles are not spicy while their bodies say otherwise. Tiny grandma finds them bland.
- **Stands alone:** ends on its own call to action, "Put the water on!" No AI in the story (user decision, 2026-12-25).
- **Language and vibe:** Korean, `korea-cm-song`. No English slogan.
- **Format:** 1080x1920, 30 fps, 540 frames (18 s), 120 BPM. Three seconds over the usual length: grandma needs a silent pause, and the call to action needs room to hold.
- **Hero object:** a pot and pack of glossy black noodles. The brand is made up; quick web searches found no such product, which is not a trademark check.
- **Look:** sky blue, lemon, tomato red, green; fat Black Han Sans lettering; flat cartoon people. Plain tape look, no glitch bursts.
- **Avoid:** Chapaghetti's jingle (no extra "jja" syllables, no similar tune), its "Sunday" slogan, real packs and logos, real people's likeness.

**Kinetic typography leads (user request, 2026-12-25):** the words act out the joke at full-screen size, in time with the voice. People and props support them.
Every line must still read: each word holds still for at least 10 frames.

| Shot | Frames | What the words do | Picture behind | Line | Palette | Transition out |
|---|---|---|---|---|---|---|
| s1 | 0-60 | Burst out of the pot with the steam; the name lands one syllable per hit | Riverside picnic | It's new! Bul-Jja-Jja! | sky | iris |
| s2 | 60-105 | Tiny and shivering in a lot of empty space | One glowing chilli on black noodles | Is it spicy? (whisper) | near-black | hard cut |
| s3 | 105-165 | Slam in proudly, then fill with red from the bottom and sweat | Man slurping, same red rising | Not spicy at all! | green | hard cut |
| s4 | 165-225 | Swell like a kettle, rattle, steam shoots from the corners | Woman, perm springs up | Really not spicy! | lemon | hard cut |
| s5 | 225-285 | Stretch tall, catch fire and rocket off the top; last syllable trails | Man flying with his bowl | I TOLD you it's not spicy! | sky | hard cut into silence |
| s6 | 285-345 | Small and completely still | Grandma, empty bowl | Meh. Bit bland. | plain cream | hard cut |
| s7 | 345-450 | "Really?" and "Really!" hit from opposite sides; each syllable of the name fills the screen, then all three lock onto the pack | Crowd round a giant pack | Really? Really! Bul-Jja-Jja! (name sung) | sky and tomato | hard cut into silence |
| s8 | 450-540 | "Water" drops in and splashes; "put on" shoves upward, as the verb means "raise". Holds for about 1.5 s | Grandma glares at the viewer, points at a pot of water on a gas burner and holds up the pack (new pose, user request: the front-on finger looked weird); last, smoke puffs from her ear | What are you waiting for? Put the water on! | tomato and lemon | end |

| Job | Plan |
|---|---|
| Pictures | Flat drawing in code. Compared with a Blender noodle still for s2: handsome, but it looked like another ad |
| Voices | Qwen3-TTS VoiceDesign, one described voice per character; user picks by ear |
| Music and sung name | ACE-Step; fallback is a crowd chant |
| Finish | `kit/tape.py` |

**Language checks (2026-12-25, AI only):** back-translation matched every meaning, but the agent had seen some project notes, so it was not fully blind.
A naturalness review asked for no changes. Worth showing a native speaker: l1, l6, and l7 with l8.
"Jja" can also mean "salty", and grandma's word literally means "under-salted". Harmless, and it helps the joke.
**Added line l9, "뭐 해? 물 올려!" (AI only):** a separate review kept it as the everyday way to say "put the water on" for noodles; high confidence in wording and tone.
**Fully blind check (local `qwen3:8b`, all lines):** meanings matched except two. It read l9 as "What are you doing? Pour some water!" and took the made-up name for a word meaning "spicy".
It also dropped "black bean" from the pack line. Put l9 on the native-speaker list.

## Result, 2026-12-25
Finals: `out/bul-jja-jja-captions.mp4`, `out/bul-jja-jja-no-captions.mp4`. 18 s, -13.9 LUFS, at most 2 flashes a second. Rebuild with `build.sh`.
Whisper heard every spoken line in the mix; it spells the invented name differently each time. Sung name: `ending-A` (option B in `out/final/`). No native speaker has checked it.
