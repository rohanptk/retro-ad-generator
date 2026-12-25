"""ACE-Step 1.5 jingle candidates: .venv-music python kit/music.py productions/<ad> 11,22 [cpu] -> audio/out/music/ace_<seed>.wav
Sung chorus: add the word song after the seeds -> audio/out/music/song_<seed>.wav. Style from "song" in lines.json, words from the lines marked "sung".
Caption, tempo and key come from the vibe; "music" in lines.json overrides them.

Asks for 20 s because the model ends its music 1-4 s early; mix.py cuts it at the final button.
"""
import os, sys, time; sys.path.insert(0, "kit")
from pathlib import Path
from ad import Ad, ROOT
SONG = "song" in sys.argv; args = [a for a in sys.argv[1:] if a != "song"]
ad = Ad(args[0]); M = ad.doc["song"] if SONG else ad.music
import json as _j; VAR = _j.load(open(os.environ["VAR"], encoding="utf8"))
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
for seed, lyrics, cap, tag in VAR:
    t = time.time()
    r = generate_music(h, None, GenerationParams(caption=cap, lyrics=lyrics, instrumental=not SONG, vocal_language=ad.lead["whisper"] if SONG else "unknown", bpm=120, keyscale=M["key"], timesignature="4",
                       duration=20.0, inference_steps=8, shift=3.0, seed=seed, thinking=False, use_cot_metas=False, use_cot_caption=False, use_cot_language=False),
                       GenerationConfig(batch_size=1, use_random_seed=False, seeds=[seed], audio_format="wav"), save_dir=str(out))
    if not r.success: raise SystemExit(r.error)
    Path(r.audios[0]["path"]).replace(out / f"song_{tag}.wav")
    print(f"seed {seed}: {time.time() - t:.0f}s on {DEV}" + (f", peak VRAM allocated {torch.cuda.max_memory_allocated() / 2**30:.2f} GB, reserved {torch.cuda.max_memory_reserved() / 2**30:.2f} GB" if DEV == "cuda" else ""))
