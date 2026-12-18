"""Import an already repaired 70 s study into an empty working copy.

The master of the bridge sequence is the 0.3 restoration of the 0.2 set.
Its 16 original cameras and their 12-bit negatives belong together. Import
those and the exact workshop files. Alternate shots are deliberately absent.
"""

from pathlib import Path
import shutil, subprocess as sp, sys
from production import ROOT, REVIEW, demand, sha, save, active
from story import FILM, RIVER
from negatives import read, take

PARENT = ROOT.parent / "0.3"
DOCS = "scene restored print-Rainbow-Bridge sound angles-before angles-after sweeps-before sweeps-after oar-grip-before oar-grip-after oar-windows overcrank studio atlas".split()


def inventory(base):
    yield Path("scenes/Crossing.blend")
    for name in DOCS:
        yield Path("review") / (name + ".json")
    yield Path("review/oar-detail.mp4")
    yield Path("work/overcrank/hull.mkv")
    yield Path("work/study/capture.json")
    for slug in RIVER:
        yield Path("work/negative") / (slug + ".mkv")
        yield Path("review/takes") / (slug + ".json")
    for pattern in (
        "output/Rainbow-Bridge*",
        "output/audio/*.wav",
        "output/captions/Rainbow-Bridge*",
        "studio/*.glb",
        "studio/*.js",
        "research/plates/*.jpg",
    ):
        names = sorted(base.glob(pattern))
        demand(names, "No assets for " + pattern)
        for file in names:
            yield file.relative_to(base)


def inherit(file, to):
    if to.is_file():
        return
    demand(not to.exists() and not to.is_symlink(), to)
    to.parent.mkdir(exist_ok=True, parents=True)
    demand(to.parent.resolve().is_relative_to(ROOT), to)
    stage = to.with_name(to.name + ".importing")
    if stage.exists():
        stage.unlink()
    try:
        if (
            sys.platform != "darwin"
            or sp.run(["cp", "-c", str(file), str(stage)]).returncode
        ):
            shutil.copy2(file, stage)
        demand(sha(file) == sha(stage), stage)
        stage.replace(to)
    finally:
        stage.unlink(missing_ok=True)


def prepare(dry=False):
    active()
    todo = list(inventory(PARENT))
    absent = [p for p in todo if not (ROOT / p).is_file()]
    print("Study assets", len(todo), "missing", len(absent), flush=True)
    if dry:
        for p in absent:
            print(p)
        return
    for p in absent:
        src = PARENT / p
        demand(src.is_file(), src)
        inherit(src, ROOT / p)
    dest = REVIEW / "oar-detail.json"
    if not dest.is_file():
        doc = read(PARENT / "review/oar-detail.json")
        shot = FILM["hull"]
        doc["feature_span"] = [shot.start, shot.end]
        save(dest, doc)
    from assembly import short_print
    from score import original
    from overcrank import HighSpeed
    from studio import collect

    original()
    short_print()
    collect()
    HighSpeed().verify()
    demand(sha(REVIEW / "oar-detail.mp4") == read(dest)["sha256"], dest)
    for key in RIVER:
        take(key).verify()
    print(
        "Verified studio, sound, slow motion and the sixteen restored takes.",
        flush=True,
    )


if __name__ == "__main__":
    prepare("--dry-run" in sys.argv)
