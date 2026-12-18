"""Measure adjacent picture changes from the fully decoded master or print.
Frames enter only through FFmpeg. All metrics refer to the first frame after
a cut. The sampled luma signatures are independent of packet signatures.
"""

from __future__ import annotations
from pathlib import Path
import subprocess as sp
import hashlib, sys
import numpy as np
from ensemble import WORK, REVIEW, FILM, demand
from production import save
from story import LAST


def measure(movie, frames=LAST, portrait=False):
    w, h = (144, 256) if portrait else (320, 160)
    flags = [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-xerror",
        "-threads:v",
        "4",
        "-i",
        str(movie),
        "-map",
        "0:v:0",
        "-filter_threads",
        "2",
        "-vf",
        f"scale={w}:{h}:flags=area+accurate_rnd,format=gray",
        "-fps_mode",
        "passthrough",
        "-threads:v",
        "1",
        "-f",
        "rawvideo",
        "pipe:1",
    ]
    seen = {}
    repeats = []
    summary = []
    previous = None
    with sp.Popen(flags, stdout=sp.PIPE, bufsize=w * h * 4) as p:
        while True:
            picture = p.stdout.read(w * h)
            if not picture:
                break
            j = len(summary) + 1
            demand(len(picture) == w * h, (movie, j, len(picture)))
            key = hashlib.sha256(picture).digest()
            if key in seen:
                repeats.append([seen[key], j])
            seen[key] = j
            data = np.frombuffer(picture, dtype=np.uint8).astype("int16")
            delta = 0.0 if previous is None else np.abs(data - previous).mean()
            summary.append((j, round(float(delta), 5), round(float(data.mean()), 4)))
            previous = data
        p.stdout.close()
        demand(p.wait() == 0, movie)
    demand(len(summary) == frames, (movie, len(summary), frames))
    return dict(
        file=movie.name,
        grid=[w, h],
        samples=len(summary),
        distinct=len(seen),
        repeats=repeats,
        first_luma=summary[0][-1],
        last_luma=summary[-1][-1],
        metrics=summary,
    )


def neighbors(summary):
    result = []
    for s in FILM.values():
        values = summary["metrics"][s.first : s.last]
        best = sorted(values, key=lambda row: -row[1])
        result.append((s.slug, s.first, [(n, n - s.first, d) for n, d, _ in best if d > 9]))
    return result


if __name__ == "__main__":
    movie = Path(sys.argv[1]) if len(sys.argv) > 1 else REVIEW / "progress/Workprint.mp4"
    result = measure(movie)
    save(WORK / "lab" / (movie.stem + "-luma.json"), result)
    print(result["samples"], result["distinct"], "distinct", result["repeats"][:12])
    for k, f, v in neighbors(result):
        if v:
            print(k, f, v[:5])
