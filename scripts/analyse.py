"""Break a short video into evidence Claude can read.

    .venv-analysis/Scripts/python.exe scripts/analyse.py <video> <out-folder>

Writes cuts.json, sheet_NN.jpg (4 frames a second, cuts boxed in red), cut_sheet_NN.jpg (the frames
around every cut), loudness.json and transcript.json. Run through scripts/gpu.sh: Whisper uses the GPU.
"""
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np
from scenedetect import ContentDetector, detect

AROUND = (-4, -2, -1, 0, 1, 2, 4, 8)  # frames shown for each cut


def find_cuts(video):
    """Frame numbers where the picture changes. A wipe or iris is reported once, somewhere inside it."""
    # shortcut: 22 was tuned on one fast, saturated ad. Lower it for softer footage, raise it if motion shows up as cuts
    return [start.frame_num for start, _ in detect(str(video), ContentDetector(threshold=22, min_scene_len=5))[1:]]


def sheets(frames, wanted, fps, cuts, out, stem, cols, rows, width=240):
    """Tile the wanted frame numbers into numbered JPEGs with the time and frame number on each."""
    for old in out.glob(f"{stem}_*.jpg"):
        old.unlink()
    for page, i in enumerate(range(0, len(wanted), cols * rows)):
        tiles = []
        for n in wanted[i:i + cols * rows]:
            tile = cv2.resize(frames[n], (width, round(frames[n].shape[0] * width / frames[n].shape[1])))
            cv2.rectangle(tile, (0, 0), (width, 20), (0, 0, 0), -1)
            cv2.putText(tile, f"{n / fps:.2f}s  f{n}", (4, 15), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            if n in cuts:
                cv2.rectangle(tile, (0, 0), (width - 1, tile.shape[0] - 1), (0, 0, 255), 4)
            tiles.append(tile)
        tiles += [np.zeros_like(tiles[0])] * (-len(tiles) % cols)
        grid = np.vstack([np.hstack(tiles[r:r + cols]) for r in range(0, len(tiles), cols)])
        (out / f"{stem}_{page:02d}.jpg").write_bytes(cv2.imencode(".jpg", grid)[1].tobytes())


def read_frames(video):
    # shortcut: every frame is held in RAM (about 2 GB for 24 s at 720x1280), stream them for clips over a minute
    cap = cv2.VideoCapture(str(video))
    fps, frames = cap.get(cv2.CAP_PROP_FPS), []
    while (ok := cap.read())[0]:
        frames.append(ok[1])
    if not frames:
        sys.exit(f"Cannot read any frames from {video}")
    return frames, fps


def loudness(video):
    done = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-vn", "-af",
                           "loudnorm=print_format=json", "-f", "null", "-"],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    if "{" not in done.stderr:
        return {"error": "no audio measured", "ffmpeg": done.stderr[-300:]}
    found = json.loads(done.stderr[done.stderr.rindex("{"):done.stderr.rindex("}") + 1])
    return {"lufs": float(found["input_i"]), "true_peak_db": float(found["input_tp"]),
            "range_lu": float(found["input_lra"])}


def transcribe(video):
    import whisper
    result = whisper.load_model("large-v3-turbo").transcribe(
        str(video), word_timestamps=True, condition_on_previous_text=False)
    return {"warning": "Whisper guesses. Check it against the on-screen text, above all for dialect and song.",
            "language": result["language"],
            "segments": [{"start": round(s["start"], 2), "end": round(s["end"], 2), "text": s["text"].strip(),
                          "words": [[round(w["start"], 2), w["word"]] for w in s.get("words", [])]}
                         for s in result["segments"]]}


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def main(video, out):
    if not video.is_file():
        sys.exit(f"No such video: {video}")
    out.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor() as pool:
        frames_job, cuts_job, loud_job = (pool.submit(f, video) for f in (read_frames, find_cuts, loudness))
        (frames, fps), cuts, loud = frames_job.result(), cuts_job.result(), loud_job.result()
    write(out / "cuts.json", {"fps": fps, "frames": len(frames),
                              "cuts": [{"frame": n, "time": round(n / fps, 3)} for n in cuts]})
    write(out / "loudness.json", loud)
    grid = {round(i * fps / 4) for i in range(int(len(frames) / fps * 4) + 1)}
    sheets(frames, sorted(n for n in grid.union(cuts) if n < len(frames)), fps, cuts, out, "sheet", 8, 3)
    around = [min(max(c + d, 0), len(frames) - 1) for c in cuts for d in AROUND]
    sheets(frames, around, fps, cuts, out, "cut_sheet", len(AROUND), 4)
    write(out / "transcript.json", {"error": "no audio"} if "error" in loud else transcribe(video))
    print(f"{len(frames)} frames, {len(cuts)} cuts, {loud}, wrote {out}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(Path(sys.argv[1]), Path(sys.argv[2]))
