"""Produce synchronised blocking and set reels, and a one-second full-resolution contact."""

import argparse
import json
from pathlib import Path
import time

from film import checksum, clip_seek_args, count, run, shotfile, valid, verify, video_filter


def study(name, source, first, frames):
    out = Path("output", name + ".mp4")
    tmp = out.with_suffix(".partial.mp4")
    run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-xerror",
            "-framerate",
            "24",
            "-start_number",
            str(first),
            "-i",
            str(source / "frame_%04d.png"),
            "-frames:v",
            str(frames),
            "-an",
            *clip_seek_args(name),
            "-vf",
            video_filter,
            "-c:v",
            "libx264",
            "-crf",
            "15",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-movflags",
            "+faststart",
            str(tmp),
        ]
    )
    tmp.replace(out)


def stage(name):
    dest = Path("renders", name)
    version = dest / "source.json"
    n = count["city"]
    pin = {"scene": checksum(name + ".blend"), "frames": n, "resolution": [1280, 720]}
    if name == "environment":
        pin.update(renderer=checksum("scripts/render.py"), samples=12, engine="CYCLES")
    try:
        previous = json.loads(version.read_text()) if version.exists() else None
    except (json.JSONDecodeError, UnicodeDecodeError):
        previous = None
    if dest.exists() and previous != pin:
        dest.rename(dest.with_name(name + "-old-" + str(time.time_ns())))
    dest.mkdir(parents=True, exist_ok=True)
    version.write_text(json.dumps(pin, indent=2))
    targets = [dest / f"frame_{i:04}.png" for i in range(1, n + 1)]
    missing = [str(i) for i, path in enumerate(targets, 1) if not valid(path, (1280, 720))]
    for index in missing:
        f = targets[int(index) - 1]
        if f.is_file():
            f.replace(f.with_suffix(".corrupt"))
    if missing and name == "gray":
        run(
            [
                "./blend",
                "gray.blend",
                "--python-exit-code",
                "1",
                "-o",
                "//renders/gray/frame_####",
                "-F",
                "PNG",
                "-f",
                ",".join(missing),
            ],
            dest / "render.log",
        )
    elif missing:
        run(
            ["./render", name, str(dest), "720", "CYCLES", str(pin["samples"]), *missing],
            dest / "render.log",
        )
    assert all(valid(path, (1280, 720)) for path in targets)
    study(name, dest, 1, n)


def contact():
    verify("final", "coin")
    study("contact-test", shotfile("final", "coin", 31).parent, 31, 24)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("studies", nargs="*", metavar="gray|environment|coin")
    args = p.parse_args()
    handlers = {
        "gray": lambda: stage("gray"),
        "environment": lambda: stage("environment"),
        "coin": contact,
    }
    if any(k not in handlers for k in args.studies):
        p.error("Unknown study")
    for item in args.studies or handlers:
        handlers[item]()
