"""Verification of the finished release, using the file streams that play.

Geometry and instantaneous exposure tests are independent of video encoding.
The bridge has its own clock. Within the long version its hull frames come
from exactly the same lossless negative as in the 70-second restoration.
"""

import argparse
from fractions import Fraction
from pathlib import Path
import json, math, subprocess as sp, tempfile

import cv2
import numpy as np
import soundfile as sf

from production import REVIEW, OUTPUT, WORK, demand, sha, save
from negatives import read, sequence, COMPLETE
from story import FILM, NEW, ACTS, LENGTH, LAST, HEIGHT, WIDTH, FPS, ROOT
from printing import WEB, CLEAN, MASTER, TRACK, SPACE
from titles import lines
from assembly import META, check_audio, SCORE
from audio.mix import measured
import deliver as lab

cv2.setNumThreads(1)
PROOF = REVIEW / "oars-in-motion.mp4"
SHORT = REVIEW / "restoration-check.json"
CINEMA = REVIEW / "cinema.json"
DURATION = 70
DIM = (540, 270)


def compare_oars():
    # QA the proof itself. Each slow frame must resolve to the same image
    # as one of the 96 original frames, independent of the type below it.
    info = lab.probe(PROOF)
    demand(int(info["streams"][0]["nb_frames"]) == 528, PROOF)
    demand(
        all(float(s["duration"]) == 22 for s in info["streams"]), "Stale chapter track"
    )
    demand(
        [
            (int(float(c["start_time"])), int(float(c["end_time"])))
            for c in info["chapters"]
        ]
        == [(0, 4), (4, 20), (20, 22)],
        "Compare timing",
    )
    proof = []
    checks = []
    for i, frame in enumerate(lab.movie_frames(PROOF, 540, 257)):
        inner = frame[29:230, 6:-6]
        if i < 96:
            proof.append(inner.copy())
        else:
            checks.append(cv2.PSNR(proof[(i - 96) // 4 if i < 480 else 57], inner))
    demand(
        len(checks) == 432 and min(checks) > 38.0, "Off-by-one in the oar demonstration"
    )
    data = {
        "proof_sha256": sha(PROOF),
        "proof_seconds": 22,
        "proof_slow_psnr": round(min(checks), 3),
        "proof_frames": 528,
        "demo_freeze_frame": 298,
        "fps": FPS,
    }
    hull = FILM["hull"]
    for stage in ["before", "after"]:
        angles = read(REVIEW / f"angles-{stage}.json")
        sweeps = read(REVIEW / f"sweeps-{stage}.json")
        demand(
            len(sweeps) == 4 and all(r["frames"] == DURATION * FPS for r in sweeps),
            sweeps,
        )
        data[stage] = dict(
            sweeps=len(sweeps),
            frames=DURATION * FPS,
            max_turn_degrees=round(
                math.degrees(max(r["max_turn_rad"] for r in sweeps)), 5
            ),
            max_tip_error_m=max(r["max_tip_error_m"] for r in sweeps),
            max_handle_error_m=max(r["max_handle_error_m"] for r in sweeps),
            outside_5cm=len({f for r in sweeps for f in r["tip_over_5cm"]}),
            in_frame=[
                dict(
                    f,
                    feature_frame=hull.first + f["frame"] - hull.origin,
                    feature_second=hull.start + f["second"] - (hull.origin - 1) / FPS,
                )
                for f in angles
                if hull.origin <= f["frame"] < hull.origin + hull.count
            ],
        )
    demand(
        data["after"]["max_tip_error_m"] < 0.000005
        and data["after"]["max_turn_degrees"] < 8.0,
        "Oar motion outside the authored path",
    )
    demand(data["after"]["outside_5cm"] == 0, "Oar off its trajectory")
    demand(
        len(data["after"]["in_frame"]) == len(data["before"]["in_frame"]) > 0,
        "Repaired frames",
    )
    return data


def short_check():
    # The independent short copy has 16 chapters and a nine-part soundtrack.
    restore = read(REVIEW / "restored.json")
    paths = [lab.MOVIE, lab.MASTER]
    for p, row in zip(paths, restore["files"], strict=True):
        demand(sha(p) == row["sha256"] and row["chapters"] == 16, p)
        demand(
            all(
                abs(float(s["duration"]) - 70) < 0.001 for s in lab.probe(p)["streams"]
            ),
            p,
        )
    data = compare_oars()
    print(
        "OARS",
        data["before"]["outside_5cm"],
        "->",
        data["after"]["outside_5cm"],
        flush=True,
    )
    result = lab.compare()
    demand(len(result["frames"]) == DURATION * FPS, lab.MOVIE)
    data.update(files=restore["files"], frames=DURATION * FPS, comparison=result)
    save(SHORT, data)
    print(
        "SHORT",
        data["frames"],
        "frames, minimum RGB PSNR",
        min(r["psnr_min"] for r in result["shots"]),
        flush=True,
    )
    return data


def structure(path, size=(WIDTH, HEIGHT)):
    doc = lab.probe(path)
    v, a = doc["streams"][:2]
    web = path.suffix == ".mp4"
    demand(Fraction(v["avg_frame_rate"]) == FPS == Fraction(v["r_frame_rate"]), path)
    demand(
        int(v["nb_frames"]) == LAST and [v["width"], v["height"]] == list(size),
        path,
    )
    demand(v["pix_fmt"] == ("yuv420p" if web else "yuv422p10le"), v["pix_fmt"])
    demand(v["codec_name"] == ("h264" if web else "prores"), v["codec_name"])
    demand(v["profile"] == ("High" if web else "HQ"), v["profile"])
    demand(
        v["color_primaries"] == v["color_space"] == "bt709"
        and v["color_transfer"] == SPACE,
        "Color tags " + path.name,
    )
    demand(
        a["sample_rate"] == "48000"
        and a["channels"] == 2
        and a["codec_name"] == ("aac" if web else "pcm_s24le"),
        path,
    )
    demand(
        all(
            abs(float(c["duration"]) - LENGTH) < 0.0001
            for c in [*doc["streams"], doc["format"]]
        ),
        path,
    )
    chapters = []
    for i, (entry, (title, en, at)) in enumerate(
        zip(doc["chapters"], ACTS, strict=True)
    ):
        end = ACTS[i + 1][2] if i + 1 < len(ACTS) else LENGTH
        demand(
            abs(float(entry["start_time"]) - at) < 1e-4
            and abs(float(entry["end_time"]) - end) < 1e-4,
            entry,
        )
        demand(entry["tags"]["title"] == f"{i + 1:02}  " + title, entry)
        chapters.append(dict(name=title, start=at, end=end))
    with path.open("rb") as f:
        head = f.read(1 << 20)
    demand(
        0 < head.find(b"moov")
        and (b"mdat" not in head or head.find(b"moov") < head.find(b"mdat")),
        "Progressive playback " + path.name,
    )
    packets = json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_packets",
                "-show_entries",
                "packet=pts,dts,flags",
                "-of",
                "json",
                str(path),
            ]
        )
    )["packets"]
    pts = [Fraction(v["time_base"]) * int(r["pts"]) * FPS for r in packets]
    dts = [int(r["dts"]) for r in packets]
    demand(
        sorted(pts) == list(range(LAST)) and dts == sorted(set(dts)),
        path.name + " timestamp",
    )
    keys = {int(p) + 1 for p, r in zip(pts, packets) if "K" in r["flags"]}
    demand({s.first for s in FILM.values()} <= keys, "Seeking into a shot " + path.name)
    return dict(
        sha256=sha(path),
        bytes=path.stat().st_size,
        seconds=LENGTH,
        frames=LAST,
        dimensions=list(size),
        fps=FPS,
        pixels=v["pix_fmt"],
        video=v["codec_name"],
        profile=v["profile"],
        color=[v["color_space"], v["color_transfer"], v["color_primaries"]],
        rate=int(v["bit_rate"]),
        audio=a["codec_name"],
        chapters=chapters,
        keyframes=len(keys),
        synchronous_cuts=len(FILM),
    )


def sound(path):
    # Read in two-second blocks. This keeps memory bounded on a machine
    # rendering the next scene in parallel, and tests both channels.
    with tempfile.TemporaryDirectory(dir=WORK) as scratch:
        temp = Path(scratch) / "decoded.wav"
        sp.run(
            [
                *lab.COMMON,
                "-xerror",
                "-threads",
                "1",
                "-i",
                str(path),
                "-map",
                "0:a:0",
                "-vn",
                "-c:a",
                "pcm_s24le",
                str(temp),
            ],
            check=True,
        )
        energy = measured(temp)
        peak = 0.0
        xx = np.zeros(2)
        xy = xx.copy()
        yy = xx.copy()
        with sf.SoundFile(TRACK) as source, sf.SoundFile(temp) as decoded:
            demand(
                len(source) == LENGTH * 48000
                and len(source) <= len(decoded) < len(source) + 1024,
                path,
            )
            demand(
                decoded.samplerate == source.samplerate == 48000
                and decoded.channels == source.channels == 2,
                path,
            )
            samples = len(decoded)
            for x in source.blocks(blocksize=96000, dtype="float64"):
                y = decoded.read(len(x), dtype="float64")
                peak = max(peak, float(np.max(np.abs(x - y))))
                xx += np.einsum("ij,ij->j", x, x)
                xy += np.einsum("ij,ij->j", x, y)
                yy += np.einsum("ij,ij->j", y, y)
        rho = xy / np.sqrt(xx * yy)
        if path.suffix == ".mov":
            demand(peak == 0.0, "Master soundtrack changed")
        else:
            demand(min(rho) > 0.99, "Audio misalignment")
        demand(abs(energy["i"] + 17.5) < 0.85 and energy["tp"] < -0.25, energy)
        return dict(
            samples=samples,
            sample_rate=48000,
            channels=2,
            max_error=peak,
            correlation=rho.tolist(),
            measured=energy,
        )


def short_report(full=False):
    if full or not SHORT.is_file():
        return short_check()
    data = read(SHORT)
    demand(sha(PROOF) == data["proof_sha256"], "Comparison film changed")
    for file, tag in zip((lab.MOVIE, lab.MASTER), data["files"], strict=True):
        demand(sha(file) == tag["sha256"], file)
    return data


def print_map(meta):
    prints = {
        tag: read(REVIEW / f"print-{tag}.json")
        for tag in ("Paper-Swallow", "Paper-Swallow-Clean", "Rainbow-Bridge")
    }
    packs = read(COMPLETE)["takes"]
    same = []
    for tag, doc in prints.items():
        short = tag == "Rainbow-Bridge"
        demand(
            doc["previous_frame_weight"] == 0
            and len(doc["cuts"]) == (16 if short else 61),
            tag,
        )
        if not short:
            demand(doc["web_sha256"] == meta["movies"][tag + ".mp4"], tag)
            if doc["master"]:
                demand(doc["master_sha256"] == meta["movies"][MASTER.name], tag)
        for neg, cut in zip(sequence(short), doc["cuts"], strict=True):
            s = neg.shot
            end = s.origin + s.count - 1 if short else s.last
            demand(
                cut["tail"] == end
                and cut["head"] == end - s.count + 1
                and cut["slug"] == s.slug,
                cut,
            )
            key = s.slug + ("-story" if neg.extra else "")
            data = packs[key]
            demand(cut["source"] == data["take"] and data["frames"] == s.count, cut)
            note = read(ROOT / cut["source"])
            provenance = note["source"]
            demand(
                provenance["instantaneous"]
                and provenance["previous_frame_weight"] == provenance["shutter"] == 0,
                cut,
            )
            demand(
                note["decoded_sha256"] == data["pixels"]
                and note["sha256"] == data["sha256"],
                cut,
            )
            demand(sha(neg.path) == data["source_sha"], neg.path)
            if s.slug == "hull":
                same.append(cut["grade_sha256"])
    demand(
        len(set(same)) == 1,
        "The 96 graded oar images must be identical across the three prints",
    )
    return same[0]


def picture():
    # Decode every presentation time in all three prints. Only the bottom
    # lettered area is excluded in the captioned print while a line is up.
    w, h = DIM
    start = {s.first for s in FILM.values()}
    labels = {f + 1: c.i for c in lines() for f in range(c.a, c.b)}
    issued = lines()
    prev = [None] * 3
    frames = []
    repeats = [[], [], []]
    for f, imgs in enumerate(
        zip(*(lab.movie_frames(p, w, h) for p in (WEB, CLEAN, MASTER)), strict=True), 1
    ):
        chapter = labels.get(f)
        diffs = []
        y = None
        for i, pixels in enumerate(imgs):
            y = cv2.cvtColor(pixels, cv2.COLOR_RGB2GRAY)
            change = (
                cv2.norm(y, prev[i], cv2.NORM_L1) / (w * h)
                if prev[i] is not None
                else None
            )
            if change == 0:
                repeats[i].append(f)
            diffs.append(change)
            prev[i] = y
        mean, stddev = cv2.meanStdDev(y)
        m, sd = float(mean[0, 0]), float(stddev[0, 0])
        demand(2 < m < 253 and sd > 3, f"Empty picture at {f}")
        wide, clean, master = imgs
        ceiling = h if chapter is None else 214
        a = cv2.PSNR(clean, master)
        b = cv2.PSNR(wide[:ceiling], master[:ceiling])
        demand(
            min(a, b) > 32.0,
            f"Check alignment at {f}: clean {a:.3f}, viewing copy {b:.3f}",
        )
        diff = cv2.absdiff(wide[218:], clean[218:])
        lettering = cv2.cvtColor(diff, cv2.COLOR_RGB2GRAY)
        marked = int(np.count_nonzero(lettering > 48))
        frames.append(
            dict(
                frame=f,
                cut=f in start,
                y=round(m, 3),
                contrast=round(sd, 3),
                caption=chapter,
                ink=marked,
                change=round(diffs[2], 5) if diffs[2] is not None else None,
                clean_psnr=round(a, 3),
                picture_psnr=round(b, 3),
            )
        )
        if f % 720 == 0:
            print("PICTURE", f, "/", LAST, flush=True)
    demand(len(frames) == LAST, "Decoded length")
    demand(not any(repeats), f"Duplicate frames: {[x[:15] for x in repeats]}")
    # No extra lines. Three leading and trailing exposures are allowed to
    # be dim, though their exact durations are still checked by the EDL.
    outsides = [s["ink"] for s in frames if not s["caption"]]
    demand(max(outsides) < 35, "Unexpected lettering on clean or subbed print")
    cue_review = []
    for c in issued:
        subset = frames[c.a + 3 : c.b - 3]
        first = min(row["ink"] for row in subset)
        demand(first >= 24, f"Caption {c.i} unreadable")
        cue_review.append(dict(no=c.i, first=c.a + 1, last=c.b, minimum_ink=first))
    shots = []
    for s in FILM.values():
        subset = frames[s.first - 1 : s.last]
        peak = max(subset[1:], key=lambda r: r["change"])
        median = float(np.median([r["change"] for r in subset[1:]]))
        shots.append(
            dict(
                slug=s.slug,
                first=s.first,
                last=s.last,
                maximum_delta=peak["change"],
                peak_at=peak["frame"],
                median_delta=round(median, 5),
                cut_delta=subset[0]["change"],
                minimum_psnr=min(
                    min(r["clean_psnr"], r["picture_psnr"]) for r in subset
                ),
            )
        )
    return dict(
        proxy=DIM,
        frames=frames,
        shots=shots,
        captions=cue_review,
        max_ink_outside=max(outsides),
        repeats=repeats,
        minimum_psnr=min(r["minimum_psnr"] for r in shots),
    )


def verify(full=False):
    from knock_check import audit as audit_signal

    short = short_report(full)
    data = read(META)
    demand(data["source"] == sha(COMPLETE) and data["score"] == sha(SCORE), META)
    demand(
        data["frames"] == LAST
        and data["rate"] == FPS
        and data["new"] == len(NEW)
        and data["seconds"] == LENGTH
        and data["shots"] == len(FILM),
        "Timeline change",
    )
    check_audio()
    signal = audit_signal()
    for name, digest in data["titles"].items():
        demand(sha(OUTPUT / "captions" / name) == digest, name)
    oar_digest = print_map(data)
    records = {}
    for path in (WEB, CLEAN, MASTER):
        print("PROBE", path.name, flush=True)
        record = structure(path)
        demand(record["sha256"] == data["movies"][path.name], path)
        record["sound"] = sound(path)
        records[path.name] = record
        print(path.name, record["sound"]["measured"], flush=True)
    stats = picture()
    save(
        CINEMA,
        dict(
            feature=sha(META),
            short=sha(SHORT),
            comparison=stats,
            signal=signal,
            files=records,
            oars=dict(
                grade_sha256=oar_digest,
                first=FILM["hull"].first,
                last=FILM["hull"].last,
                frames=FILM["hull"].count,
                source_first=FILM["hull"].origin,
                sample=short["after"]["in_frame"],
            ),
        ),
    )
    print(
        "CHECKED",
        len(records),
        "copies,",
        LAST,
        "frames per print,",
        len(stats["captions"]),
        "lines,",
        len(stats["shots"]),
        "cuts. Minimum PSNR",
        stats["minimum_psnr"],
        flush=True,
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "which", nargs="?", default="feature", choices=["feature", "short", "all"]
    )
    opts = cli.parse_args()
    if opts.which == "short":
        short_check()
    else:
        verify(opts.which == "all")
