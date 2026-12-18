"""Admission checks for the long cut. Never point the published film page at
a timing study, a partially printed film, or an out-of-date review export.
"""

from production import REVIEW, ROOT, demand, sha
from story import LAST, LENGTH, FPS, NEW, FILM, ACTS
from negatives import read
from printing import WEB, CLEAN, MASTER, TRACK
from titles import TEXT

INDEX = REVIEW / "conform.json"
CHECK = REVIEW / "cinema.json"
SHORT = REVIEW / "restoration-check.json"
RELEASE = (WEB, CLEAN, MASTER)


def certify(meta, qa, stamp, files=RELEASE):
    demand(qa["feature"] == stamp, "Film changed after frame review")
    demand(
        meta["frames"] == LAST and meta["seconds"] == LENGTH and meta["rate"] == FPS,
        "Production rate or duration changed",
    )
    demand(
        meta["shots"] == len(FILM)
        and meta["new"] == len(NEW)
        and meta["chapters"] == [list(row) for row in ACTS],
        "Edit decision list changed",
    )
    demand(
        [meta[k] for k in ("captioned", "screening", "master")]
        == [p.name for p in files],
        "Expected title, screening copy and picture master",
    )
    demand(
        len(qa["comparison"]["frames"]) == LAST
        and len(qa["comparison"]["shots"]) == len(FILM),
        "Incomplete frame review",
    )
    for path in files:
        summary = qa["files"][path.name]
        demand(
            summary["frames"] == LAST and summary["synchronous_cuts"] == len(FILM), path
        )
        demand(
            not path.is_symlink()
            and sha(path) == meta["movies"][path.name] == summary["sha256"],
            f"File differs from checked print: {path}",
        )
    return files[1]


def select_media():
    cut = read(INDEX)
    proof = read(CHECK)
    demand(sha(SHORT) == proof["short"], "Bridge report changed")
    demand(
        sha(REVIEW / "score.json") == cut["score"]
        and read(REVIEW / "score.json")["mix_sha256"] == sha(TRACK),
        "Soundtrack changed",
    )
    demand(sha(REVIEW / "negative.json") == cut["source"], "Camera negative changed")
    for name, digest in cut["titles"].items():
        demand(sha(TEXT / name) == digest, "Subtitles changed: " + name)
    path = certify(cut, proof, sha(INDEX))
    demand(
        (ROOT / "research/index.html").exists()
        and (ROOT / "studio/index.html").exists(),
        "Build both reference pages first",
    )
    return path


def publish_screening():
    from projection import screen

    screen()


if __name__ == "__main__":
    publish_screening()
