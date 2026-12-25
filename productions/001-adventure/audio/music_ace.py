"""ACE-Step 1.5 jingle candidates: .venv-music python music_ace.py 11,22 [cpu] -> out/music/ace_<seed>.wav

Asks for 20 s because the model ends its music 1-4 s early; mix.py cuts it at the final button.
"""
import os, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
os.environ["ACESTEP_CHECKPOINTS_DIR"] = str(ROOT / "models/acestep")
sys.path.insert(0, str(ROOT / "tools/music/ACE-Step-1.5"))
import torch
from acestep.handler import AceStepHandler
from acestep.inference import GenerationConfig, GenerationParams, generate_music

CAPTION = ("Original frantic 1980s Japanese TV commercial jingle, instrumental. Punchy brass section stabs, slap bass, "
           "FM synth bells, gated-reverb drums, fast disco-funk beat, playful jungle-adventure flavour with bongos and xylophone runs, "
           "bright major key, big orchestral hits, ends on one short triumphant final chord. Loud, cheerful, cheesy.")
seeds = [int(x) for x in sys.argv[1].split(",")] if len(sys.argv) > 1 else [11, 22, 33, 44]
import acestep.model_downloader as md
md.MAIN_MODEL_COMPONENTS.remove("acestep-5Hz-lm-1.7B")  # planner LM not used; avoids a 3.7 GB download
DEV = sys.argv[2] if len(sys.argv) > 2 else "cuda"
h = AceStepHandler()
msg, ok = h.initialize_service(project_root=str(ROOT / "tools/music/ACE-Step-1.5"), config_path="acestep-v15-turbo", device=DEV, offload_to_cpu=DEV == "cuda")
if not ok: raise SystemExit(msg)
out = HERE / "out/music"; out.mkdir(parents=True, exist_ok=True)
for seed in seeds:
    t = time.time()
    r = generate_music(h, None, GenerationParams(caption=CAPTION, lyrics="[Instrumental]", instrumental=True, bpm=150, keyscale="D major", timesignature="4",
                       duration=20.0, inference_steps=8, shift=3.0, seed=seed, thinking=False, use_cot_metas=False, use_cot_caption=False, use_cot_language=False),
                       GenerationConfig(batch_size=1, use_random_seed=False, seeds=[seed], audio_format="wav"), save_dir=str(out))
    if not r.success: raise SystemExit(r.error)
    Path(r.audios[0]["path"]).replace(out / f"ace_{seed}.wav")
    print(f"seed {seed}: {time.time() - t:.0f}s on {DEV}" + (f", peak VRAM allocated {torch.cuda.max_memory_allocated() / 2**30:.2f} GB, reserved {torch.cuda.max_memory_reserved() / 2**30:.2f} GB" if DEV == "cuda" else ""))
