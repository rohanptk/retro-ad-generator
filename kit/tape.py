"""Low-res tape finish: base look throughout, short glitch bursts at chosen frames. Values from docs/style-bible.md.

Video:  py -3.11 tape.py in.mp4 out.mp4 --glitch 0:0.4,84,180,336 [--subs subs.mov]
Still:  py -3.11 tape.py in.png out.png [--glitch 0] [--subs subs.png]     (--glitch 0 shows the burst at full strength)
--subs is an RGBA overlay (alpha .mov, %04d.png pattern or one PNG); it gets a much lighter version of the effect.
"""
import argparse, json, subprocess as sp, tempfile
from pathlib import Path
import numpy as np
from power import gate

HERE = Path(__file__).resolve().parent
CLI = HERE.parent / "tools/ntsc-rs/app/ntsc-rs-windows-standalone/bin/ntsc-rs-cli.exe"
BURST = {0: 1., 1: .7, 2: .35}  # frame offset from the hit -> strength


def burst_strengths(hits):
    out = {}
    for h, gain in hits:
        for off, s in BURST.items():
            out[h + off] = max(s * gain, out.get(h + off, 0))
    return out


def tear(img, s, rng):
    """Displace bands of lines sideways and split red/blue. Moves pixels only, so it cannot flash."""
    h, w, _ = img.shape
    shift = np.zeros(h)
    for _ in range(5):
        top, size = rng.integers(0, h), rng.integers(h // 50, h // 8)
        shift[top:top + size] += rng.normal(0, .05 * w * s)
    shift += np.sin(np.arange(h) / 9 + rng.uniform(0, 6)) * 2 * s
    split = round(.012 * w * s)
    cols = np.arange(w)[None, :] - shift.round().astype(int)[:, None]
    rows = np.arange(h)[:, None]
    return np.stack([img[rows, (cols + d) % w, c] for c, d in ((0, -split), (1, 0), (2, split))], -1)


def edge_marks(img, rng, scratch):
    """Static strip along the bottom (about 12 px at 1080) and a pale one-frame scratch every 47 frames."""
    out = img.astype(np.int16)
    out[-4:] += rng.normal(0, 14, (4, out.shape[1], 1)).astype(np.int16)
    if scratch: out[:, rng.integers(0, out.shape[1])] += 45
    return out.clip(0, 255).astype(np.uint8)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("src"); p.add_argument("dst")
    p.add_argument("--glitch", default="", help="comma-separated 0-based hit frames, each optionally frame:strength")
    p.add_argument("--subs"); p.add_argument("--fps", type=int, default=30)
    p.add_argument("--lines", type=int, default=640, help="tape height")
    a = p.parse_args(); gate()
    h = a.lines; w = round(h * 9 / 16 / 2) * 2
    pad = 16  # smeared margin, cropped again later: hides ntsc-rs ringing at the picture edge
    strengths = burst_strengths([(int(f), float(g or 1)) for f, _, g in (x.partition(":") for x in a.glitch.split(",") if x)])
    with tempfile.TemporaryDirectory() as t:
        low = f"{t}/low.mkv"
        # bt601 left untagged, so ntsc-rs reads it as bt709: this warm, saturated shift is the look the user approved. Do not "correct" it.
        sp.run(["ffmpeg", "-v", "error", "-y", "-i", a.src, "-an", "-vf", f"fps={a.fps},scale={w}:{h}:flags=area:out_color_matrix=bt601,format=yuv444p,setparams=colorspace=unknown,pad={w + 2 * pad}:{h}:{pad}:0,fillborders={pad}:{pad}:0:0,tpad=stop=2:stop_mode=clone", "-c:v", "ffv1", low], check=True)
        total = int(sp.check_output(["ffprobe", "-v", "error", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", low]).split()[0].strip(b",")) - 2   # two spare frames: ntsc-rs on Linux (Colab) loses the last one
        streams = []
        for preset in ("tape-preset.json", "tape-preset-glitch.json"):
            out = f"{t}/{preset}.mkv"
            sp.run([str(CLI), "-y", "-i", low, "-o", out, "-p", str(HERE / preset), "-c", "ffv1"], check=True, stdout=sp.DEVNULL, stderr=sp.DEVNULL)
            streams.append(sp.Popen(["ffmpeg", "-v", "error", "-i", out, "-vf", f"crop={w}:{h}:{pad}:0", "-frames:v", str(total), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=sp.PIPE))
        # 3 px sideways jitter and a 2 px weave every 17 frames, by cropping a slightly larger picture
        still = a.dst.lower().endswith(".png")
        vf = f"[0]scale=1084:1924:flags=bicubic,format=gbrp,crop=1080:1920:x='2+round(3*random(1)-1.5)':y='2+round(sin(2*PI*n/17))',split[p][q];[q]gblur=sigma=14[q];[p][q]blend=all_mode=screen:all_opacity=0.18,colorlevels=romin=0.02:gomin=0.02:bomin=0.02"
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(a.fps), "-i", "-"]
        if a.subs:
            cmd += (["-framerate", str(a.fps)] if "%" in a.subs else []) + ["-i", a.subs]
            vf += "[v];[1]format=gbrap,scale=720:1280:flags=area,rgbashift=rh=1:bh=-1,gblur=sigma=0.5,scale=1080:1920:flags=bicubic[s];[v][s]overlay=eof_action=pass:format=gbrp"
        cmd += ["-filter_complex", vf + (",format=rgb24" if still else ",scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709")] + (["-frames:v", "1"] if still else ["-c:v", "libx264", "-crf", "14", "-preset", "medium"]) + [a.dst]
        enc = sp.Popen(cmd, stdin=sp.PIPE)
        n = 0
        while n < total:  # ntsc-rs can append one duplicate frame
            frames = [s.stdout.read(w * h * 3) for s in streams]
            if len(frames[0]) < w * h * 3: break
            s = strengths.get(n, 0)  # weak hits and burst tails: displaced lines only, no tracking noise
            img = np.frombuffer(frames[1 if s >= .5 else 0], np.uint8).reshape(h, w, 3)
            rng = np.random.default_rng(n)
            if s: img = tear(img, s, rng)
            img = edge_marks(img, rng, n % 47 == 0 and total > 1)
            enc.stdin.write(img.tobytes()); n += 1
        enc.stdin.close()
        for s in streams: s.stdout.close(); s.wait()
        if enc.wait() or n != total: raise SystemExit(f"failed: wrote {n} of {total} frames")
        print(f"{n} frames, glitch on {sorted(f for f in strengths if 0 <= f < n)}")


if __name__ == "__main__":
    main()
