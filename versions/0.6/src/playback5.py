"""Validate actual playback on this Mac. These tests are independent of
the production renderer. All pages load from the file system, offline.
"""

from __future__ import annotations
import sys, os, subprocess as sp, json
from production import sha, demand, save, ROOT, WORK, REVIEW
from story import ACTS, FILM, FPS
from subtext import cues
from media5 import WEB, PHONE, MASTER, BOOK, PREVIEW, BRIDGE, SEQUENCE
from shot_register import cuts

TEMP = WORK / "ui"
TEST = ROOT / "tests"


def read(p):
    return json.loads(p.read_text())


def run(*cmd, **env):
    print("+", *(str(c) for c in cmd), flush=True)
    p = sp.run(cmd, cwd=ROOT, env=dict(os.environ, **env), stdout=sp.PIPE, text=True, check=True)
    print(p.stdout.strip(), flush=True)
    return p.stdout.strip().splitlines()


def prepare(trial=False):
    program = []

    def add(path, w, h, sec, first, cut, other=(), silent=False):
        marks = {1, sec * FPS, *other}
        for t in cut:
            marks.update([t - 1, t])
        times = sorted(i for i in marks if 1 <= i <= sec * FPS)
        program.append(
            dict(
                file=str(path.relative_to(ROOT)),
                seconds=sec,
                size=[w, h],
                silent=silent,
                chapters=list(first),
                points=times,
            )
        )

    turns = [f for f in range(2881, 2977)]
    signs = [1 + round(t * FPS) for _, _, t in ACTS]
    angles = [a + 1 for _, a, _ in cuts()]
    spoken = [(c["in"] + c["out"]) // 2 + 1 for c in cues()]
    if trial:
        add(WORK / "lab/try.mp4", 2160, 1080, 300, signs, [FILM[k].first for k in FILM], turns[::11])
    else:
        for f, w, h in [(WEB, 2160, 1080), (MASTER, 2160, 1080), (PHONE, 1440, 720), (BOOK, 1080, 1920)]:
            add(f, w, h, 300, signs, angles, spoken + (turns if f in (WEB, MASTER) else turns[::8]))
        pre = [1 + sum(n for _, n in SEQUENCE[:i]) for i in range(len(SEQUENCE))]
        add(PREVIEW, 1728, 864, 45, [], pre)
    add(
        BRIDGE,
        1920,
        960,
        70,
        [],
        [s.origin for s in FILM.values() if s.bridge],
        [i - 2640 for i in turns[::5]],
    )
    add(
        REVIEW / "oars-in-motion.mp4",
        2160,
        1028,
        22,
        [1, 97, 481],
        [1, 97, 481],
        [58, 325, 326, 327, 328],
        True,
    )
    add(REVIEW / "oar-detail.mp4", 2160, 1080, 16, [], [1], [1 + i for i in range(224, 236)], True)
    return program


def native(trial=False):
    TEMP.mkdir(parents=True, exist_ok=True)
    app = WORK / "compiled/playback5"
    app.parent.mkdir(exist_ok=True, parents=True)
    run("swiftc", "-parse-as-library", "tests/Playback.swift", "-o", app)
    items = prepare(trial)
    agenda = TEMP / "playback-plan.json"
    done = TEMP / "playback-done.json"
    save(agenda, items)
    run(app, agenda, done)
    report = read(done)
    for expected, result in zip(items, report, strict=True):
        demand(
            expected["file"] == result["file"]
            and expected["seconds"] * FPS == result["frames"]
            and expected["chapters"] == result["chapters"]
            and expected["points"] == result["samples"],
            expected,
        )
    if not trial:
        save(
            REVIEW / "native.json",
            dict(
                probe=sha(TEST / "Playback.swift"),
                clips=report,
                samples=sum(len(r["samples"]) for r in report),
            ),
        )
    return report


def browsers():
    TEMP.mkdir(exist_ok=True, parents=True)
    tests = {}
    run("node", "tests/models.cjs")
    report = {}
    for name in ("chromium", "webkit"):
        for test in ("dialogue", "screening", "oar", "presented", "atlas", "studio"):
            tests[name + "-" + test] = run("node", "tests/" + test + ".cjs", BROWSER=name)
        rec = read(TEMP / (name + "-presented.json"))
        demand(rec["screen"] == sha(ROOT / "index.html") and rec["movie"] == sha(WEB), name)
        demand(len(rec["trace"]) == 150, name)
        report[name] = rec
    d = dict(
        results=tests,
        presented=report,
        page=sha(ROOT / "index.html"),
        movie=sha(WEB),
        captures=47,
        tests={p.name: sha(p) for p in sorted(TEST.glob("*.cjs"))},
    )
    save(REVIEW / "browsers.json", d)
    return d


if __name__ == "__main__":
    if "--trial" in sys.argv:
        native(True)
    else:
        if "web" not in sys.argv:
            native()
        if "native" not in sys.argv:
            browsers()
