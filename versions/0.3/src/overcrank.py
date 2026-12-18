"""Print the continuous four-second hull action across sixteen seconds.
There are no optical-flow or pixel blending passes between samples.
"""

from types import SimpleNamespace
import subprocess as sp
import hashlib
import cv2
from production import ROOT, WORK, REVIEW, sha, demand, save
from printing import raw_images, grade, SPACE, BYTES
from negatives import take, read
from story import FILM, FPS
import deliver as lab

OUT = REVIEW / "oar-detail.mp4"
DOCUMENT = REVIEW / "oar-detail.json"
META = REVIEW / "overcrank.json"
SUBS = WORK / "overcrank/hull.mkv"
SHOT = FILM["hull"]


class HighSpeed:
    slug = "overcrank"
    can = SUBS
    shot = SimpleNamespace(count=SHOT.count * 3)

    def verify(self):
        note = read(META)
        demand(note["sha256"] == sha(self.can), self.can)
        demand(
            note["new"] == self.shot.count
            and note["frames"] == self.shot.count + SHOT.count,
            META,
        )
        source = note["source"]
        demand(source["start"] == SHOT.origin and source["rate"] == FPS * 4, META)
        demand(
            source["previous_frame_weight"] == source["shutter"] == 0
            and source["spatial_samples"] == 64,
            META,
        )
        for item, digest in source["source"].items():
            path = (
                ROOT / "scenes"
                if item.endswith(".blend")
                else ROOT / "src"
                if item.endswith(".py")
                else ROOT / "src/metal"
            ) / item
            demand(digest == sha(path), path)
        return note


def print_slow():
    temp = WORK / "overcrank/oar-detail.mp4"
    new = HighSpeed()
    data = new.verify()
    main = take("hull")
    active = main.verify()
    demand(
        data["source"]["settings"] == active["source"]["settings"],
        "Camera settings differ",
    )
    clips = [raw_images(t) for t in (main, new)]
    tag = lab.TAG.copy()
    tag[5] = SPACE
    command = [
        *lab.COMMON,
        "-xerror",
        "-filter_threads",
        "2",
        *lab.INPUT,
        "-vf",
        lab.CONVERT + ",format=yuv420p",
        "-c:v",
        "libx264",
        "-threads",
        lab.THREADS,
        "-crf",
        "13",
        "-maxrate",
        "48M",
        "-bufsize",
        "92M",
        "-preset",
        "slow",
        "-g",
        "24",
        "-pix_fmt",
        "yuv420p",
        "-an",
        *tag,
        "-metadata",
        "title=橹声 · 四倍慢镜头",
        "-metadata",
        "comment=96 fps camera. Presented at 24 fps.",
        "-movflags",
        "+faststart+write_colr",
        "-fps_mode",
        "passthrough",
        str(temp),
    ]
    check = hashlib.sha256()
    hashes = set()
    with sp.Popen(command, stdin=sp.PIPE, bufsize=1 << 20) as child:
        try:
            for i, item in enumerate(data["exposures"]):
                demand(item["subframe"] == SHOT.origin + i / 4, item)
                inbetween = bool(i % 4)
                local, pixels = next(clips[inbetween])
                demand(local == (item["sample"] - 1 if inbetween else i // 4), local)
                exposed = grade(pixels)
                block = memoryview(exposed).cast("B")
                frame_sha = hashlib.sha256(block).digest()
                demand(frame_sha not in hashes, "Duplicate capture")
                hashes.add(frame_sha)
                if not inbetween:
                    check.update(block)
                demand(child.stdin.write(block) == BYTES, "Short write to encoder")
                if i % 96 == 95:
                    print("PRINTED", i + 1, flush=True)
            for gen in clips:
                demand(next(gen, None) is None, "Too many frames")
            child.stdin.close()
            if child.wait():
                raise sp.CalledProcessError(child.returncode, command)
        finally:
            if child.poll() is None:
                child.terminate()
                child.wait()
    answer = read(REVIEW / "print-Rainbow-Bridge.json")
    hull = next(r for r in answer["cuts"] if r["slug"] == "hull")
    demand(check.hexdigest() == hull["grade_sha256"], "Mismatch in real-time exposures")
    v = lab.probe(temp)["streams"][0]
    demand(
        int(v["nb_frames"]) == len(hashes) == 384 and float(v["duration"]) == 16.0, v
    )
    # Decode every delivered image. Compare regular exposures to the same
    # ones in the restored film, and check the spacing of all subframes.
    prior = None
    diffs = []
    psnr = []
    source = [
        p for f, p in enumerate(lab.movie_frames(lab.MOVIE), 1) if 241 <= f <= 336
    ]
    for n, view in enumerate(lab.movie_frames(temp)):
        if n % 4 == 0:
            psnr.append(cv2.PSNR(source[n // 4], view))
        if prior is not None:
            diffs.append(float(cv2.absdiff(prior, view).mean()))
        prior = view
    demand(len(diffs) == 383 and min(diffs) > 0, "Empty hold")
    demand(min(psnr) > 38.0, "HFR release not aligned")
    temp.replace(OUT)
    report = dict(
        sha256=sha(OUT),
        source=sha(META),
        identical_graded_inputs=check.hexdigest(),
        short=sha(lab.MOVIE),
        frames=384,
        source_rate=96,
        playback_rate=24,
        duration=16,
        time_span=[10, 14],
        feature_span=[SHOT.start, SHOT.end],
        decoded_psnr=min(psnr),
        distinct=len(hashes),
        turn_max=data["step_degrees"],
        max_deviation_m=data["tip_error_m"],
        change_min=min(diffs),
        change_max=max(diffs),
        change=diffs,
    )
    save(DOCUMENT, report)
    print(
        "SLOW MOTION",
        OUT,
        report["frames"],
        "unique frames, min PSNR",
        min(psnr),
        flush=True,
    )


if __name__ == "__main__":
    print_slow()
