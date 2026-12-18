"""A transfer copy for phones. Keep the 24 fps clock, all 54 cuts, 6
chapters and the release AAC packets. Only the video pixels are recoded.
"""

import argparse
import subprocess as sp
import time
from pathlib import Path

import cv2
import numpy as np

import deliver as lab
from checks import sound, structure
from negatives import read
from printing import SPACE, WEB
from production import OUTPUT, REVIEW, WORK, demand, exclusive, save, sha, token
from story import FILM, FPS, LAST, LENGTH

WIDTH, HEIGHT = 1440, 720
SIZE = (WIDTH, HEIGHT)
MAX_BYTES = 100000000
DEST = OUTPUT / "Qingming-Share.mp4"
REPORT = REVIEW / "transfer.json"
ROOT = WORK / "transfer"
cv2.setNumThreads(1)


def encode(src, dest, seconds, kbps):
    log = ROOT / "rate"
    cuts = ",".join(str(s.start) for s in FILM.values() if s.start < seconds)
    colour = lab.TAG.copy()
    colour[5] = SPACE
    opts = [
        *lab.COMMON,
        "-xerror",
        "-threads:v",
        "3",
        "-i",
        str(src),
        "-map",
        "0:v:0",
        "-filter_threads",
        "2",
        "-vf",
        f"scale={WIDTH}:{HEIGHT}:in_range=tv:out_range=tv:flags=lanczos+accurate_rnd,setsar=1",
        "-c:v",
        "libx264",
        "-threads:v",
        lab.THREADS,
        "-profile:v",
        "high",
        "-level:v",
        "4.0",
        "-preset",
        "slow",
        "-b:v",
        f"{kbps}k",
        "-maxrate:v",
        "5200k",
        "-bufsize:v",
        "9500k",
        "-g",
        str(3 * FPS),
        "-keyint_min",
        "1",
        "-force_key_frames",
        cuts,
        "-x264-params",
        "open-gop=0:scenecut=0:aq-mode=3:aq-strength=0.85",
        "-pix_fmt",
        "yuv420p",
        "-fps_mode",
        "passthrough",
        *colour,
        "-passlogfile",
        str(log),
    ]
    before = time.monotonic()
    print("MEASURE", seconds, "seconds,", kbps, "kbps", flush=True)
    sp.run([*opts, "-pass", "1", "-an", "-f", "null", "-"], check=True)
    print("COMPRESS", round(time.monotonic() - before, 1), flush=True)
    sp.run(
        [
            *opts,
            "-pass",
            "2",
            "-map",
            "0:a:0",
            "-c:a",
            "copy",
            "-map_metadata",
            "0",
            "-map_chapters",
            "0",
            "-video_track_timescale",
            lab.FMT,
            "-movflags",
            "+faststart+write_colr",
            str(dest),
        ],
        check=True,
    )
    print(
        "SIZE",
        dest.stat().st_size,
        "bytes",
        round(time.monotonic() - before, 1),
        flush=True,
    )


def audio_hash(file):
    return (
        sp.check_output(
            [
                *lab.COMMON,
                "-xerror",
                "-i",
                str(file),
                "-map",
                "0:a:0",
                "-c:a",
                "copy",
                "-f",
                "hash",
                "-hash",
                "sha256",
                "-",
            ]
        )
        .decode()
        .strip()
        .split("=")[-1]
    )


def sample(src, copy, count):
    original = audio_hash(src)
    demand(original == audio_hash(copy), "Audio packet mismatch")
    before = None
    measures = []
    changes = []
    for n, (a, b) in enumerate(
        zip(
            lab.movie_frames(src, 720, 360),
            lab.movie_frames(copy, 720, 360),
            strict=True,
        ),
        1,
    ):
        if before is not None:
            changes.append(cv2.norm(before, b, cv2.NORM_L1) / b.size)
        before = b
        measures.append(cv2.PSNR(a, b))
        if n % 1440 == 0:
            print("DECODE", n, flush=True)
    demand(len(measures) == count and min(changes) > 0, "Missing or repeated frame")
    print(
        "TRANSFER PSNR",
        round(min(measures), 2),
        round(float(np.mean(measures)), 2),
        flush=True,
    )
    demand(
        min(measures) > 28.0 and float(np.mean(measures)) > 35.0,
        "Review transfer fidelity",
    )
    return {
        "frames": len(measures),
        "size": [720, 360],
        "min_change": min(changes),
        "psnr_min": min(measures),
        "worst_frame": int(np.argmin(measures)) + 1,
        "psnr_avg": float(np.mean(measures)),
        "audio_payload": original,
        "cuts": [
            {"shot": s.slug, "minimum": min(measures[s.first - 1 : s.last])}
            for s in FILM.values()
            if s.last <= count
        ],
    }


def run(test=False):
    ROOT.mkdir(exist_ok=True, parents=True)
    src = REVIEW / "progress/to-bridge.mp4" if test else WEB
    seconds = FILM["landing"].start if test else LENGTH
    key = token([sha(src), sha(Path(__file__)), lab.THREADS])
    if not test and DEST.exists() and REPORT.exists():
        old = read(REPORT)
        if old["key"] == key and old["file"]["sha256"] == sha(DEST):
            print("TRANSFER verified", DEST)
            return
    path = ROOT / ("test.mp4" if test else DEST.name)
    bitrate = 2220
    encode(src, path, seconds, bitrate)
    if not test and path.stat().st_size > MAX_BYTES:
        bitrate = int(bitrate * MAX_BYTES / path.stat().st_size * 0.97)
        encode(src, path, seconds, bitrate)
    if test:
        sample(src, path, seconds * FPS)
        return
    demand(path.stat().st_size < MAX_BYTES, "Transfer size")
    media = structure(path, SIZE)
    media["sound"] = sound(path)
    match = sample(src, path, LAST)
    path.replace(DEST)
    save(
        REPORT,
        {
            "key": key,
            "source": sha(src),
            "file": media,
            "comparison": match,
            "target_kbps": bitrate,
        },
    )
    print("TRANSFER", DEST, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("test", "output"), nargs="?", default="output")
    args = parser.parse_args()
    with exclusive("transfer"):
        run(args.mode == "test")
