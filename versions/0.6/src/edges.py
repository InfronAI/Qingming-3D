"""Independent check for temporal mixing across the entire final movie.

Within each shot, sample high-contrast *changes* in native-resolution
graded negatives, before looking at either released print. Positions and
values are reproducible, not picked by eye. Inspect the released pixels at
those same locations at t and t+1. A held or double-exposed frame would
project strongly onto its neighbour. This detects mixing during delivery,
not problems with the original pose; those are checked inside the scenes.
"""

import argparse, hashlib
import numpy as np
import cv2
from production import ROOT, WORK, REVIEW, demand, sha, token, save
from story import FILM, FPS, LAST, RIVER
from negatives import take, read
from printing import grade, raw_images, WEB, MASTER
from oar_pixels import luma, decode
import deliver as lab

FOLDER = WORK / "edges"
REPORT = REVIEW / "edges.json"
MAX = 4096
DTYPE = np.dtype([("pos", "<u4"), ("a", "u1"), ("b", "u1")])
cv2.setNumThreads(2)


def sample(a, b):
    """Equally spaced quantiles of the raster-ordered change mask.
    Use a looser contrast cutoff only on shots with very little motion."""
    change = cv2.absdiff(a, b)
    for high in (40, 24, 12):
        pos = np.flatnonzero(change >= high)
        if pos.size >= 512:
            break
    all_active = pos.size
    if all_active > MAX:
        pos = pos[(np.arange(MAX) * 2 + 1) * all_active // (MAX * 2)]
    subset = np.empty(len(pos), dtype=DTYPE)
    subset["pos"] = pos
    subset["a"] = a.ravel()[pos]
    subset["b"] = b.ravel()[pos]
    return subset, high, int(all_active)


def collect(key):
    FOLDER.mkdir(exist_ok=True, parents=True)
    record = FOLDER / (key + ".json")
    storage = FOLDER / (key + ".raw")
    neg = take(key)
    cache = token(
        [
            sha(neg.meta),
            *[
                sha(ROOT / "src" / (n + ".py"))
                for n in ("printing", "dailies", "oar_pixels", "edges")
            ],
            cv2.__version__,
            np.__version__,
        ]
    )
    if record.is_file() and storage.is_file():
        prev = read(record)
        if prev["key"] == cache and prev["sha256"] == sha(storage):
            return prev, storage
    digest = hashlib.sha256()
    counts = []
    prior = None
    temp = storage.with_suffix(".part")
    try:
        with temp.open("wb") as out:
            for index, planes in raw_images(neg):
                image = grade(planes)
                digest.update(memoryview(image).cast("B"))
                now = luma(image)
                if prior is not None:
                    subset, cutoff, total = sample(prior, now)
                    counts.append([len(subset), cutoff, total])
                    out.write(subset.tobytes())
                prior = now
        demand(len(counts) == neg.shot.count - 1, key)
        temp.replace(storage)
    finally:
        temp.unlink(missing_ok=True)
    info = dict(
        key=cache, records=counts, grade=digest.hexdigest(), sha256=sha(storage)
    )
    save(record, info)
    print(
        "REFERENCE",
        key,
        neg.shot.count,
        "frames",
        sum(r[0] for r in counts),
        "pixels",
        flush=True,
    )
    return info, storage


def metric(values, source, other):
    delta = other.astype(np.float64) - source
    error = values.astype(np.float64) - source
    scale = np.linalg.norm(delta)
    demand(scale > 0, "No change")
    ratio = np.linalg.norm(error) / scale
    projection = np.dot(error, delta) / (scale * scale)
    return [round(float(ratio), 6), round(float(projection), 6)]


def trace(file, slug, short, doc, path):
    shot = FILM[slug]
    head = shot.origin if short else shot.first
    prior = None
    rows = []
    with path.open("rb") as stream:
        for i, y in enumerate(decode(file, (head - 1) / FPS, shot.count)):
            if prior is not None:
                length, threshold, total = doc["records"][i - 1]
                sampled = np.frombuffer(stream.read(DTYPE.itemsize * length), DTYPE)
                demand(len(sampled) == length, slug)
                entry = dict(
                    left=head + i - 1,
                    right=head + i,
                    contrast=threshold,
                    population=total,
                    selected=length,
                )
                if length >= 64:
                    p = sampled["pos"]
                    a, b = sampled["a"], sampled["b"]
                    entry.update(
                        left_to_right=metric(prior[p], a, b),
                        right_to_left=metric(y.ravel()[p], b, a),
                    )
                rows.append(entry)
            prior = y.ravel()
        demand(not stream.read(1), path)
    demand(len(rows) == shot.count - 1, slug)
    pairs = [
        pair
        for row in rows
        if "left_to_right" in row
        for pair in (row["left_to_right"], row["right_to_left"])
    ]
    demand(pairs, slug)
    result = dict(
        shot=slug,
        pairs=len(rows),
        sampled=len(pairs) // 2,
        rows=rows,
        worst_ratio=max(z[0] for z in pairs),
        projection=max(abs(z[1]) for z in pairs),
        pixels=sum(x["selected"] for x in rows if x["selected"] >= 64),
    )
    print(
        "EDGES",
        file.name,
        slug,
        result["sampled"],
        result["worst_ratio"],
        result["projection"],
        flush=True,
    )
    return result


def inspect(keys, short=False):
    files = (lab.MOVIE, lab.MASTER) if short else (WEB, MASTER)
    doc = read(
        REVIEW / ("print-Rainbow-Bridge.json" if short else "print-Qingming.json")
    )
    approved = {r["slug"]: r["grade_sha256"] for r in doc["cuts"]}
    reports = {f: [] for f in files}
    for slug in keys:
        sampled, path = collect(slug)
        demand(sampled["grade"] == approved[slug], "Different source for " + slug)
        for f in files:
            reports[f].append(trace(f, slug, short, sampled, path))
    complete = list(FILM) == list(keys) and not short
    data = {}
    for f, seq in reports.items():
        pairs = sum(s["pairs"] for s in seq)
        sampled = sum(s["sampled"] for s in seq)
        low_motion = [r["right"] for s in seq for r in s["rows"] if r["selected"] < 64]
        flags = [
            r["right"]
            for s in seq
            for r in s["rows"]
            if "left_to_right" in r
            and any(
                x[0] >= 0.5 or abs(x[1]) >= 0.25
                for x in (r["left_to_right"], r["right_to_left"])
            )
        ]
        data[f.name] = dict(
            pairs=pairs,
            sampled=sampled,
            low_motion=low_motion,
            inspect=flags,
            worst_ratio=max(s["worst_ratio"] for s in seq),
            projection=max(s["projection"] for s in seq),
            pixels=sum(s["pixels"] for s in seq),
            rows=seq,
        )
        if complete:
            demand(pairs == LAST - len(FILM) and sampled + len(low_motion) == pairs, f)
            data[f.name]["sha256"] = sha(f)
        print(
            "MOVIE",
            f.name,
            pairs,
            sampled,
            "inspect",
            len(flags),
            "low_motion",
            len(low_motion),
            flush=True,
        )
    save(
        REPORT if complete else FOLDER / "test.json",
        dict(
            method="Native BT.709 Y. Sample both sides of each adjacent movement, excluding editorial cuts. Per direction: error norm / change norm, signed projection toward neighbour.",
            max_positions=MAX,
            minimum_positions=64,
            limits=dict(ratio=0.5, projection=0.25),
            files=data,
        ),
    )
    if complete:
        demand(
            not any(row["inspect"] for row in data.values()),
            "Inspect flagged frame pairs",
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "mode", choices=["references", "study", "check"], default="check", nargs="?"
    )
    p.add_argument("slugs", nargs="*")
    args = p.parse_args()
    if args.mode == "references":
        for slug in args.slugs or list(FILM):
            demand(slug in FILM, slug)
            collect(slug)
    elif args.mode == "study":
        names = args.slugs or ["hull"]
        demand(all(s in RIVER for s in names), names)
        inspect(names, True)
    else:
        inspect(args.slugs or list(FILM))
