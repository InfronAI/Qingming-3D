"""Render nonsequential frames from a fresh Blender process and compare all RGB pixels."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image

from film import checksum, clip_count, config, render_command, run, shotfile, verify

picks = {
    "creek": (73, 36),
    "city": (101, 240, 1, 178, 65),
    "market": (105, 39),
    "fruit": (69, 33, 8),
    "flour": (45, 23, 11),
    "steam": (41, 17, 8),
    "coin": (43, 40, 44, 41, 42),
    "soup": (65, 29, 12),
    "shop": (75, 45),
    "gate": (120, 5),
    "street": (82, 1),
    "toast": (72, 62),
    "cups": (33, 32, 34),
    "return": (78, 31),
    "ducks": (80, 49, 53, 77),
    "slowcoin": (43, 15, 71, 31, 65, 72, 64),
}
assert list(picks) == list(clip_count)
assert all(1 <= k <= clip_count[shot] for shot, frames in picks.items() for k in frames)
manifest = Path("review/repeat-pixels.json")


def pixels(f):
    with Image.open(f) as im:
        assert im.size == (1920, 1080)
        return np.asarray(im.convert("RGB"), dtype=np.int16)


def repeat(shot):
    verify("final", shot)
    spec = config("final", shot)
    frames = picks[shot]
    rows = []
    with TemporaryDirectory(prefix="Repeat frames ") as dest:
        log = Path("review/detail", shot + "-repeat.log")
        log.parent.mkdir(exist_ok=True, parents=True)
        run(render_command(shot, dest, spec, frames), log)
        assert config("final", shot) == spec
        for f in frames:
            a = shotfile("final", shot, f)
            b = Path(dest) / a.name
            delta = np.abs(pixels(a) - pixels(b))
            rows.append(
                dict(
                    frame=f,
                    reference_sha256=checksum(a),
                    mean_code_error=float(delta.mean()),
                    max_code_error=int(delta.max()),
                    pixels_different=int((delta > 0).any(axis=2).sum()),
                    channels_above_1=int((delta > 1).sum()),
                )
            )
    return dict(source=spec, tests=rows)


def check(shot, record):
    assert record["source"] == config("final", shot)
    assert [r["frame"] for r in record["tests"]] == list(picks[shot])
    for row in record["tests"]:
        assert checksum(shotfile("final", shot, row["frame"])) == row["reference_sha256"]
        assert row["mean_code_error"] < 0.01 and row["max_code_error"] <= 8, (shot, row)
    print(
        "REPEAT",
        shot,
        len(record["tests"]),
        max(r["max_code_error"] for r in record["tests"]),
        max(r["mean_code_error"] for r in record["tests"]),
        flush=True,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("shots", nargs="*")
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    if any(s not in picks for s in args.shots):
        p.error("Unknown repeat test")
    report = json.loads(manifest.read_text()) if manifest.exists() else {}
    if not isinstance(report, dict):
        report = {}
    for s in args.shots or picks:
        if not args.check:
            report[s] = repeat(s)
            tmp = manifest.with_suffix(".partial.json")
            tmp.write_text(json.dumps(report, indent=2))
            tmp.replace(manifest)
        check(s, report[s])
