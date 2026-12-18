"""Compare decoded moving oar detail to the actual camera exposures.

The screen windows follow the two forward-facing shafts and blades. Compare
luma against the same exposure and each of its two neighbours. The latter
use only pixels that really move or change brightness, so stationary wood
grain or a distant static background cannot swamp the result. The linear
fit is a diagnostic of codec/resize error, not an estimate of shutter time.
"""

import math
import subprocess as sp
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np

import deliver as lab
from negatives import BRIDGE, read, take
from overcrank import OUT, HighSpeed
from printing import MASTER, WEB, grade, raw_images
from production import REVIEW, WORK, demand, save, sha
from small_print import DEST
from story import FILM, FPS, HEIGHT, WIDTH

WINDOWS = REVIEW / "oar-windows.json"
CHECK = REVIEW / "oar-pixels.json"
SHOT = FILM["hull"]
STANDARD = [lab.MOVIE, lab.MASTER, WEB, MASTER, DEST]
MAX_RELATIVE_ERROR = 0.50
MAX_PROJECTION = 0.25


def luma(rgb):
    coeff = np.asarray([[0.0722, 0.7152, 0.2126]], np.float32) * (219 / 65535)
    # BT.709 display-coded BGR converted to narrow-range luma.
    return (cv2.transform(rgb, coeff) + 16).astype(np.uint8)


def prepare(dest, study):
    main = take("hull")
    regular = raw_images(main)
    fine = None if study else raw_images(HighSpeed())
    for i in range(len(dest)):
        between = not study and i % 4
        _, planes = next(fine if between else regular)
        dest[i] = luma(grade(planes))
        if (i + 1) % 96 == 0:
            print("EXPOSED", i + 1, flush=True)
    for gen in [regular, fine]:
        if gen is not None:
            demand(next(gen, None) is None, "Extra frame")


def decode(file, start, count):
    crop = "crop=1080:540:0:156," if file.name == "Qingming-Scroll.mp4" else ""
    # Promote the small copy to full size for the same registration test.
    # Dither down to 8 bits on ProRes before reading its luma plane.
    cmd = [
        *lab.COMMON,
        "-xerror",
        "-threads:v",
        "2",
        "-ss",
        str(start),
        "-i",
        str(file),
        "-map",
        "0:v:0",
        "-frames:v",
        str(count),
        "-an",
        "-filter_threads",
        "2",
        "-vf",
        crop + f"scale={WIDTH}:{HEIGHT}:in_range=tv:out_range=tv:flags=lanczos+accurate_rnd,format=yuv420p,extractplanes=y",
        "-pix_fmt",
        "gray",
        "-threads:v",
        "1",
        "-fps_mode",
        "passthrough",
        "-f",
        "rawvideo",
        "pipe:1",
    ]
    with sp.Popen(cmd, stdout=sp.PIPE, bufsize=1 << 20) as child:
        try:
            for _ in range(count):
                buf = child.stdout.read(WIDTH * HEIGHT)
                demand(len(buf) == WIDTH * HEIGHT, "Short read")
                yield np.frombuffer(buf, np.uint8).reshape(HEIGHT, WIDTH)
            demand(not child.stdout.read(1) and child.wait() == 0, file)
        finally:
            if child.poll() is None:
                child.stdout.close()
                child.terminate()
                child.wait()


def inspect(file, frames, boxes, start):
    count = len(frames)
    results = []
    for n, current in enumerate(decode(file, start, count)):
        adjacent = [j for j in (n - 1, n + 1) if 0 <= j < count]
        best = []
        # Take the union of the moving windows, including where a blade
        # has just left. Compare only against neighbours within this shot.
        area = np.zeros((HEIGHT, WIDTH), np.bool_)
        for k in (n, *adjacent):
            for x0, y0, x1, y1 in boxes[k]["xyxy"]:
                if x1 > 0 and y1 > 0 and x0 < WIDTH and y0 < HEIGHT:
                    area[max(y0, 0) : min(y1, HEIGHT), max(x0, 0) : min(x1, WIDTH)] = (
                        True
                    )
        index = np.flatnonzero(area)
        demand(len(index) > 2000, (n, len(index)))
        intended = frames[n].ravel()[index].astype("f")
        error = current.ravel()[index].astype("f") - intended
        mse = float(np.mean(error**2))
        psnr = 10 * math.log10(255**2 / max(1e-10, mse))
        for j in adjacent:
            delta = frames[j].ravel()[index].astype("f") - intended
            active = np.abs(delta) >= 40
            d, e = delta[active], error[active]
            demand(len(d) >= 60, (n, j, len(d)))
            alpha = float(np.sum(d * e) / np.sum(d * d))
            adjacent_error = float(np.sum((e - d) ** 2))
            ratio = (
                math.sqrt(float(np.sum(e * e)) / adjacent_error)
                if adjacent_error
                else math.inf
            )
            best.append(
                {
                    "neighbour": j + 1,
                    "pixels": len(d),
                    "relative_error": round(ratio, 6),
                    "neighbour_projection": round(alpha, 6),
                }
            )
        results.append(
            {
                "local_frame": n + 1,
                "reference": boxes[n]["frame"],
                "psnr": round(psnr, 3),
                "window": len(index),
                "checks": best,
            }
        )
    peak = max(t["relative_error"] for r in results for t in r["checks"])
    overlap = max(t["neighbour_projection"] for r in results for t in r["checks"])
    floor = min(r["psnr"] for r in results)
    print(
        "SCREEN",
        file.name,
        count,
        "frames, PSNR",
        floor,
        "worst ratio",
        peak,
        "projection",
        overlap,
        flush=True,
    )
    demand(
        len(results) == count
        and peak < MAX_RELATIVE_ERROR
        and overlap < MAX_PROJECTION,
        file,
    )
    return {
        "sha256": sha(file),
        "frames": count,
        "offset": start,
        "minimum_psnr": floor,
        "max_error_ratio": peak,
        "peak_projection": overlap,
        "trace": results,
    }


def run(study=False):
    projection = read(WINDOWS)
    demand(projection["source"] == sha(BRIDGE), "Bridge plate")
    regions = projection["frames"]
    demand(
        all(r["frame"] == SHOT.origin + k / 4 for k, r in enumerate(regions))
        and len(regions) == 384,
        WINDOWS,
    )
    small = regions[::4]
    reports = {}
    size = 96 if study else 384
    (WORK / "qa").mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=WORK) as scratch:
        y = np.memmap(
            Path(scratch) / "luma", mode="w+", dtype="u1", shape=(size, HEIGHT, WIDTH)
        )
        prepare(y, study)
        regular = y if study else y[::4]
        for file in [lab.MOVIE, lab.MASTER]:
            reports[file.name] = inspect(file, regular, small, (SHOT.origin - 1) // FPS)
        if not study:
            for file in [WEB, MASTER, DEST]:
                reports[file.name] = inspect(file, regular, small, SHOT.start)
            reports[OUT.name] = inspect(OUT, y, regions, 0)
        del regular, y
    destination = (WORK / "qa/oar-short-test.json") if study else CHECK
    save(
        destination,
        {
            "projection": sha(WINDOWS),
            "files": reports,
            "limits": {
                "relative_error": MAX_RELATIVE_ERROR,
                "neighbour_projection": MAX_PROJECTION,
            },
            "metric": "BT.709 Y, absolute change >= 40, decoded vs same graded exposure and neighbours. Ratio is RMSE(now) / RMSE(adjacent).",
        },
    )


def verify():
    proof = read(CHECK)
    demand(
        proof["projection"] == sha(WINDOWS) and read(WINDOWS)["source"] == sha(BRIDGE),
        WINDOWS,
    )
    for file in [*STANDARD, OUT]:
        report = proof["files"][file.name]
        count = SHOT.count * (4 if file == OUT else 1)
        receipt = report["trace"]
        demand(
            report["frames"] == len(receipt) == count
            and report["sha256"] == sha(file)
            and report["max_error_ratio"] < MAX_RELATIVE_ERROR
            and report["peak_projection"] < MAX_PROJECTION
            and sum(len(row["checks"]) for row in receipt) == 2 * (count - 1),
            "Refresh the oar test with ./make oars: " + file.name,
        )


if __name__ == "__main__":
    run("--short" in sys.argv)
