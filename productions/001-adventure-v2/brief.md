# 001 v2: the adventure ad, Japanese only

Same joke, shots, 3D frames, music, effects, timing and tape look as `../001-adventure` (its brief still applies). User request, 2026-12-24:
- Chinese and Korean lines become Japanese (l2k, l4, l5k). The closing slogan stays v1's Japanese-accented English recording (user choice).
- English captions stay, and the spoken closing slogan now has one too.
- The "unofficial parody" box (l9) is gone.
- v1 is not touched. 3D frames are read from v1's folder through `seq` in `lines.json`.
- `mix` stays set because the look is still v1's Taiwanese one, not because of a second language.

## Result, 2026-12-24
- Finals: `out/adventure-v2-captions.mp4`, `out/adventure-v2-no-captions.mp4`. 15 s, -13.9 LUFS, at most 1 flash a second.
- New voice takes: l4_1, l5k_9 (Qwen3-TTS CustomVoice, Ono_Anna). All other recordings are v1's, byte for byte. Tools and licences as v1.
- Whisper heard every line correctly in 6 of 6 listens ("Cloud" for "Claude"). No native speaker has checked the lines.
