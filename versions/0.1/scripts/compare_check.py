"""Check the encoded side-by-side features against both decoded masters and the audio."""

import json
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

import compare as c
from stills import frames
from film import count, offset


def soundtrack(movie):
    return subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-i",
            movie,
            "-map",
            "0:a:0",
            "-c:a",
            "copy",
            "-f",
            "hash",
            "-hash",
            "sha256",
            "-",
        ],
        text=True,
    ).strip()


def error(a, b):
    # Check each quadrant separately in luminance. Include a fifth window for the
    # changing captions, frame locator and the chapter bar below the zoomed views.
    a, b = (np.asarray(im.convert("L"), dtype=np.float32) for im in (a, b))
    diff = np.abs(a - b)
    regions = {
        f"{side}_{kind}": (x, y, x + c.w, y + h)
        for side, x in zip(("old", "new"), c.columns)
        for kind, y, h in (("wide", c.ywide, c.h), ("crop", c.yzoom, c.h // 2))
    }
    regions["labels"] = (c.padding, 948, c.W - c.padding, 1052)
    return {area: float(diff[y:b, x:r].mean()) for area, (x, y, r, b) in regions.items()}


def check():
    samples = {}
    for shot, n in count.items():
        for f in sorted({1, frames[shot], n // 2, n}):
            samples[offset[shot] * 24 + f - 1] = (shot, f)
    for shot, f in [("coin", 41), ("coin", 42), ("coin", 43), ("steam", 17), ("cups", 33)]:
        samples[offset[shot] * 24 + f - 1] = (shot, f)
    bank = sorted(samples)
    aac = soundtrack(c.CURRENT)
    assert aac == soundtrack(c.TARGET)
    pipes = []
    records = []
    try:
        for file in (c.OLD, c.CURRENT, c.TARGET):
            pipes.append(c.decoder(file, bank))
        for index in bank:
            old, new, pair = [
                Image.frombytes("RGB", (c.W, c.H), p.stdout.read(c.W * c.H * 3)) for p in pipes
            ]
            shot, f = samples[index]
            ref = c.compose(shot, f, (old, new))
            metric = error(ref, pair)
            records.append(dict(timeline=index + 1, shot=shot, frame=f, mean_code_error=metric))
            assert max(metric.values()) < 4.0, records[-1]
            if f == frames[shot]:
                path = Path("review/detail/encoded-comparison", shot + ".jpg")
                path.parent.mkdir(exist_ok=True, parents=True)
                pair.save(path, quality=94, subsampling=0)
        for p in pipes:
            assert not p.stdout.read(1) and p.wait() == 0
    finally:
        for p in pipes:
            if p.poll() is None:
                p.terminate()
                p.wait()
    peak = max(max(r["mean_code_error"].values()) for r in records)
    report = dict(audio_hash=aac, frames=len(records), worst_region_mean_error=peak, checks=records)
    Path("review/comparison.json").write_text(json.dumps(report, indent=2))
    print("Two-print review", len(records), "selected frames", round(peak, 4), "luma error", aac)


if __name__ == "__main__":
    check()
