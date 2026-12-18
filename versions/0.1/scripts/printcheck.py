"""Check frame correspondence and compression by comparing the decoded YUV to the PNGs."""

import argparse
import json
import math
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import numpy as np

from film import clip_count, count, folder, video_filter


def metrics(profile, name, shots, first=1, n=None):
    movie = Path("output", name + ".mp4")
    if len(shots) > 1:
        assert shots == list(count)
        root = folder(profile, "sequence-" + name)
        pattern = root / "%04d.png"
    else:
        root = (
            Path("renders", name) if name in ("gray", "environment") else folder(profile, shots[0])
        )
        pattern = root / "frame_%04d.png"
    length = n or sum(clip_count[s] for s in shots)
    vf = video_filter
    if len(shots) > 1:
        vf += f",fade=t=in:s=0:n=12,fade=t=out:s={length - 24}:n=23"
    with TemporaryDirectory() as temp:
        # Use frame-ordered results. A single missing or shifted frame reduces
        # both metrics even if the timestamps in a remuxed movie look correct.
        filters = (
            f"[0:v]{vf},split[ref1][ref2];[1:v]split[enc1][enc2];"
            f"[enc1][ref1]psnr=stats_file=psnr.log:shortest=1[p];"
            f"[enc2][ref2]ssim=stats_file=ssim.log:shortest=1[q]"
        )
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-xerror",
                "-threads",
                "3",
                "-framerate",
                "24",
                "-start_number",
                str(first),
                "-i",
                pattern.absolute(),
                "-threads",
                "3",
                "-i",
                movie.absolute(),
                "-filter_complex_threads",
                "2",
                "-filter_complex",
                filters,
                "-map",
                "[p]",
                "-map",
                "[q]",
                "-an",
                "-frames:v",
                str(length),
                "-f",
                "null",
                "-",
            ],
            cwd=temp,
            check=True,
        )

        def read(file, key):
            values = []
            for line in Path(temp, file).read_text().splitlines():
                data = dict(item.split(":", 1) for item in line.split() if ":" in item)
                assert int(data["n"]) == len(values) + 1
                values.append(float(data[key]))
            assert len(values) == length, (name, key, len(values), length)
            return values

        snr, ssim = read("psnr.log", "psnr_y"), read("ssim.log", "All")
    report = {}
    start = 0
    for shot in shots:
        end = start + (length if n is not None else clip_count[shot])
        luma, block = snr[start:end], ssim[start:end]
        finite = [v for v in luma if math.isfinite(v)]
        assert finite
        info = {
            "frames": len(luma),
            "psnr_y_min_db": min(finite),
            "psnr_y_median_db": float(np.median(finite)),
            "lowest_psnr_frame": first + int(np.argmin(luma)),
            "ssim_min": min(block),
            "ssim_mean": float(np.mean(block)),
            "lowest_ssim_frame": first + int(np.argmin(block)),
        }
        report[shot] = info
        start = end
    assert start == length
    print(
        "ENCODE",
        name,
        length,
        min(r["psnr_y_min_db"] for r in report.values()),
        min(r["ssim_min"] for r in report.values()),
        flush=True,
    )
    return report


def verify(profile):
    jobs = {
        "proof": [
            ("gray", "gray", ["city"]),
            ("environment", "environment", ["city"]),
            ("preview", "city-preview", ["city"]),
            ("draft", "Bian-River-draft", list(count)),
            ("draft", "ducks-draft", ["ducks"]),
            ("draft", "slowcoin-draft", ["slowcoin"]),
        ],
        "final": [
            ("final", "Bian-River", list(count)),
            ("final", "city", ["city"]),
            ("final", "coin", ["coin"]),
            ("final", "ducks", ["ducks"]),
            ("final", "slowcoin", ["slowcoin"]),
            ("final", "contact-test", ["coin"], 31, 24),
        ],
    }
    results = {args[1]: metrics(*args) for args in jobs[profile]}
    Path("review", profile + "-compression.json").write_text(json.dumps(results, indent=2))
    for reel in results.values():
        for row in reel.values():
            assert row["psnr_y_min_db"] > 32 and row["ssim_min"] > 0.94, row


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("profile", choices=["proof", "final"])
    verify(parser.parse_args().profile)
