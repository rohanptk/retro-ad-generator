"""Fail if a video flashes more than 3 times in any second. python scripts/check_flash.py <video> | --selftest

A swing is a brightness change of 10% or more over at least a quarter of the picture; a flash is an up and a down swing.
shortcut: ignores red-only flashes and exact WCAG areas; use a certified tool (e.g. PEAT) for broadcast work."""
import subprocess
import sys
import numpy as np

W, H, FPS = 54, 96, 30


def flashes(frames):
    lum = (frames.astype(float) / 255) ** 2.2
    diff = lum[3:] - lum[:-3]  # over 3 frames, so changes spread across a few frames count too
    swings = []
    for i, d in enumerate(diff):
        for sign in (1, -1):
            if (sign * d >= .1).mean() >= .25 and (not swings or swings[-1][1] != sign):
                swings.append((i + 3, sign))
    worst = max((sum(a <= f < a + FPS for f, _ in swings) // 2, a) for a in [f for f, _ in swings] or [0])
    return worst, swings


def selftest():
    f = np.full((60, H, W), 60, np.uint8)
    assert flashes(f)[0][0] == 0
    ok, bad = f.copy(), f.copy()
    for i in range(0, 60, 15): ok[i + 4:i + 8] = 220
    for i in range(0, 60, 6): bad[i:i + 3] = 220
    assert flashes(ok)[0][0] == 2 and flashes(bad)[0][0] > 3, (flashes(ok)[0], flashes(bad)[0])
    print("selftest passed")


if sys.argv[1] == "--selftest":
    selftest()
else:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-vf", f"fps={FPS},scale={W}:{H},format=gray", "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    (n, start), swings = flashes(np.frombuffer(raw, np.uint8).reshape(-1, H, W))
    print(f"worst second: {n} flashes, from frame {start}")
    sys.exit(n > 3)
