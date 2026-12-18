"""Render selected frames again in Cycles at native UHD, including motion blur.

The delivered PNGs are the cache. An extracted archive can verify them or
re-render just one changed shot without having to keep a second copy.
"""

import argparse
import json
from pathlib import Path
import time

from film import checksum, clip_count, offset, run, valid

frames = json.loads(Path("assets/stills.json").read_text())
assert list(frames) == list(clip_count)
assert all(isinstance(f, int) and 1 <= f <= clip_count[k] for k, f in frames.items())
width, height, samples = 3840, 2160, 96
manifest = Path("review/stills.json")


def photo(shot):
    return Path("output/stills", f"{list(frames).index(shot) + 1:02d}-{shot}.png")


def spec(shot):
    return {
        "path": str(photo(shot)),
        "frame": frames[shot],
        "edit_frame": offset[shot] * 24 + frames[shot] if shot in offset else None,
        "resolution": [width, height],
        "samples": samples,
        "engine": "CYCLES",
        "scene": checksum(shot + ".blend"),
        "renderer": checksum("scripts/render.py"),
    }


def read_manifest():
    if manifest.exists():
        return json.loads(manifest.read_text())
    return {}


def check(shot, info, record):
    target = photo(shot)
    return (
        all(record.get(k) == v for k, v in info.items())
        and valid(target, (width, height))
        and checksum(target) == record.get("sha256")
    )


def process(shots=None, render=False):
    records = read_manifest()
    for shot in shots or frames:
        info = spec(shot)
        if check(shot, info, records.get(shot, {})):
            continue
        if not render:
            raise ValueError(f"Missing or stale print: {shot}")
        target = photo(shot)
        target.parent.mkdir(parents=True, exist_ok=True)
        folder = Path("renders/stills", shot, str(time.time_ns()))
        folder.mkdir(parents=True)
        frame = frames[shot]
        log = folder / "render.log"
        run(["./render", shot, str(folder), str(height), "CYCLES", str(samples), str(frame)], log)
        image = folder / f"frame_{frame:04}.png"
        assert valid(image, (width, height)) and spec(shot) == info
        elapsed = next(
            float(line.split()[2])
            for line in log.read_text(errors="replace").splitlines()
            if line.startswith(f"FRAME {frame} ")
        )
        if target.exists():
            target.replace(folder / "previous.png")
        image.replace(target)
        record = {**info, "seconds": elapsed, "sha256": checksum(target)}
        assert check(shot, info, record)
        records[shot] = record
        saved = manifest.with_suffix(".partial.json")
        saved.write_text(json.dumps({k: records[k] for k in frames if k in records}, indent=2))
        saved.replace(manifest)
        print("Rendered", target, elapsed, "s", record["sha256"], flush=True)
    print("UHD stills verified", len(shots or frames))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    p.add_argument("shots", nargs="*")
    args = p.parse_args()
    if any(shot not in frames for shot in args.shots):
        p.error("Unknown scene")
    process(args.shots, render=not args.check)
