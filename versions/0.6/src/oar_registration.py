"""Full-picture alignment at all old shaft errors, for the two cuts.

Unlike oar_pixels this covers the sixteen bridge angles, even where the
camera can't see the shaft. The check distinguishes the selected exposure
from the preceding and following exposure at high-contrast moving edges.
"""

import sys

import cv2
import numpy as np

from negatives import read, take
from oar_pixels import decode, luma
from printing import WEB, grade, raw_images
from production import REVIEW, WORK, save, demand, sha
from story import FILM, FPS, RIVER
import deliver as lab


REPORT = REVIEW / "oar-registration.json"


def align(picture, references, i):
    own = references[i]
    err = picture.astype(np.float32) - own
    psnr = cv2.PSNR(picture, own)
    relative = []
    for n in [i - 1, i + 1]:
        if n not in references:
            continue
        previous = references[n]
        edges = cv2.absdiff(own, previous) >= 40
        count = np.count_nonzero(edges)
        demand(count > 60, ("Sparse motion", i, count))
        a = cv2.norm(err[edges], cv2.NORM_L2)
        b = cv2.norm(picture[edges], previous[edges], cv2.NORM_L2)
        demand(b > 0 and a < b * 0.5, ("Check neighbouring exposures", i, a, b))
        relative.append(dict(delta=n - i, pixels=int(count), ratio=round(a / b, 6)))
    demand(relative and psnr > 32.0, (i, psnr))
    return dict(psnr=round(psnr, 4), neighbours=relative)


def summarize(file, rows, events):
    demand(len(rows) == len(events) == 101, file)
    result = dict(
        source=sha(file),
        frames=len(rows),
        minimum_psnr=min(r["psnr"] for r in rows),
        worst_ratio=max(d["ratio"] for r in rows for d in r["neighbours"]),
        checks=rows,
    )
    print(
        "REGISTERED",
        file.name,
        len(rows),
        result["minimum_psnr"],
        result["worst_ratio"],
        flush=True,
    )
    return result


def scan(short_only=False):
    """Use one reference pass. Both films share every original take, and
    reach the corresponding frames by independent presentation seeks."""
    files = [lab.MOVIE] if short_only else [lab.MOVIE, WEB]
    rows = {f: [] for f in files}
    angles = read(REVIEW / "angles-before.json")
    events = {e["frame"]: e["sweep"] for e in angles}
    demand(len(events) == len(angles), "Expected one handle per exposure")
    for slug in RIVER:
        cut = FILM[slug]
        origin = cut.origin
        include = {f - origin for f in events if origin <= f < origin + cut.count}
        if not include:
            continue
        nearby = {i + d for i in include for d in (-1, 0, 1)}
        snapshots = {}
        for i, planes in raw_images(take(slug)):
            if i in nearby:
                snapshots[i] = luma(grade(planes))
        for file in files:
            start = origin if file == lab.MOVIE else cut.first
            for i, view in enumerate(decode(file, (start - 1) / FPS, cut.count)):
                if i in include:
                    rows[file].append(
                        dict(
                            shot=slug,
                            plate=origin + i,
                            frame=start + i,
                            sweep=events[origin + i],
                            **align(view, snapshots, i),
                        )
                    )
            print("REGISTER", file.name, slug, len(rows[file]), flush=True)
    return [summarize(file, rows[file], events) for file in files]


def main():
    short = WORK / "qa/oar-plate-registration.json"
    short.parent.mkdir(exist_ok=True, parents=True)
    if "--short" in sys.argv:
        save(short, scan(True)[0])
        return
    studies, story = scan()
    for a, b in zip(studies["checks"], story["checks"], strict=True):
        demand(
            a["plate"] == a["frame"] == b["plate"]
            and b["frame"] - a["frame"] == FILM["reach"].first - 1,
            REPORT,
        )
    save(
        REPORT,
        dict(
            metric="Full-frame BT.709 Y, edge threshold 40. Includes occluded and off-camera events.",
            angles=sha(REVIEW / "angles-before.json"),
            short=studies,
            feature=story,
        ),
    )


if __name__ == "__main__":
    main()
