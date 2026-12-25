"""ACE-Step 1.5 jingle candidates: .venv-music python kit/music.py productions/<ad> 11,22 [cpu] -> audio/out/music/ace_<seed>.wav
Sung chorus: add the word song after the seeds -> audio/out/music/song_<seed>.wav. Style from "song" in lines.json, words from the lines marked "sung".
A very short sung line comes out without singing: set "lyrics" in "song" to repeat it, then cut one pass out.
Second instrumental (see "then" in kit/mix.py): add the word then after the seeds -> audio/out/music/then_<seed>.wav
Caption, tempo and key come from the vibe; "music" in lines.json overrides them.

Asks for 20 s because the model ends its music 1-4 s early; mix.py cuts it at the final button.
"""
import os, sys, time
from pathlib import Path
from ad import Ad, ROOT
SONG, THEN = "song" in sys.argv, "then" in sys.argv; args = [a for a in sys.argv[1:] if a not in ("song", "then")]
ad = Ad(args[0]); M = ad.doc["song"] if SONG else ad.doc["then"] if THEN else ad.music
lyrics = "[Chorus]\n" + M["lyrics"] if SONG and "lyrics" in M else "[Chorus]\n" + "\n".join(l["text"].replace("\n", " ") for l in ad.lines if l.get("sung")) if SONG else "[Instrumental]"
os.environ["ACESTEP_CHECKPOINTS_DIR"] = str(ROOT / "models/acestep")
sys.path.insert(0, str(ROOT / "tools/music/ACE-Step-1.5"))
import torch
from acestep.handler import AceStepHandler
from acestep.inference import GenerationConfig, GenerationParams, generate_music

seeds = [int(x) for x in args[1].split(",")] if len(args) > 1 else [11, 22, 33, 44]
import acestep.model_downloader as md
md.MAIN_MODEL_COMPONENTS.remove("acestep-5Hz-lm-1.7B")  # planner LM not used; avoids a 3.7 GB download
DEV = args[2] if len(args) > 2 else "cuda"
h = AceStepHandler()
msg, ok = h.initialize_service(project_root=str(ROOT / "tools/music/ACE-Step-1.5"), config_path="acestep-v15-turbo", device=DEV, offload_to_cpu=DEV == "cuda")
if not ok: raise SystemExit(msg)
out = ad.out / "music"; out.mkdir(parents=True, exist_ok=True)
for seed in seeds:
    t = time.time()
    r = generate_music(h, None, GenerationParams(caption=M["caption"], lyrics=lyrics, instrumental=not SONG, vocal_language=ad.lead["whisper"] if SONG else "unknown", bpm=M["bpm"], keyscale=M["key"], timesignature="4",
                       duration=20.0, inference_steps=8, shift=3.0, seed=seed, thinking=False, use_cot_metas=False, use_cot_caption=False, use_cot_language=False),
                       GenerationConfig(batch_size=1, use_random_seed=False, seeds=[seed], audio_format="wav"), save_dir=str(out))
    if not r.success: raise SystemExit(r.error)
    Path(r.audios[0]["path"]).replace(out / f"{'song' if SONG else 'then' if THEN else 'ace'}_{seed}.wav")
    print(f"seed {seed}: {time.time() - t:.0f}s on {DEV}" + (f", peak VRAM allocated {torch.cuda.max_memory_allocated() / 2**30:.2f} GB, reserved {torch.cuda.max_memory_reserved() / 2**30:.2f} GB" if DEV == "cuda" else ""))
