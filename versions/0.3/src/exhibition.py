"""Playback QA from the viewer's side of the files.
No network server, external asset, or changes to the installed browsers.
"""

import os, sys, argparse, subprocess as sp
from production import WORK, REVIEW, sha, demand, save
from story import (
    FILM,
    ACTS,
    LENGTH,
    FPS,
    ROOT,
    WIDTH,
    HEIGHT,
    RIVER,
    source_second,
)
from negatives import read
from screening import INDEX, CHECK, select_media, RELEASE
from small_print import DEST, SIZE
import deliver as lab

RECEIPT = REVIEW / "playback.json"
SCRATCH = WORK / "ui"
MAIN = ROOT / "index.html"


def task(argv, **env):
    print("+", *argv, flush=True)
    p = sp.run(
        argv,
        cwd=ROOT,
        check=True,
        text=True,
        stdout=sp.PIPE,
        env=dict(os.environ, **env),
    )
    if p.stdout:
        print(p.stdout.strip(), flush=True)
    return p.stdout.strip().splitlines()


def native(preview=False):
    SCRATCH.mkdir(exist_ok=True, parents=True)
    app = WORK / "compiled/playback"
    app.parent.mkdir(exist_ok=True, parents=True)
    task(["swiftc", "-parse-as-library", "tests/Playback.swift", "-o", str(app)])
    agenda = []

    def add(path, seconds, chapters, edits, moments=(), silent=False):
        targets = {1, seconds * FPS, *moments}
        for f in edits:
            targets.update({f - 1, f})
        points = sorted(p for p in targets if 1 <= p <= seconds * FPS)
        agenda.append(
            dict(
                file=str(path.relative_to(ROOT)),
                seconds=seconds,
                silent=silent,
                size=list(SIZE)
                if path == DEST
                else [WIDTH, 1028 if path.name == "oars-in-motion.mp4" else HEIGHT],
                chapters=chapters,
                points=points,
            )
        )

    # Bracket each suspect position from the older rig. Convert the short
    # plate to feature time only after selecting the adjacent frames.
    hull = FILM["hull"]
    suspect = sorted(
        {
            r["frame"]
            for r in read(REVIEW / "angles-before.json")
            if hull.origin <= r["frame"] < hull.origin + hull.count
        }
    )
    demand(len(suspect) == 6 and 298 in suspect, suspect)
    swings = [n + i for n in suspect for i in (-1, 0, 1)]
    bridge = [a for a, b in RIVER.values()]
    for path in [lab.MOVIE, lab.MASTER]:
        add(path, 70, bridge, bridge, swings)
    add(
        REVIEW / "oars-in-motion.mp4",
        22,
        [1, 97, 481],
        [1, 97, 481],
        [58, 325, 326, 327, 328],
        True,
    )
    if not preview or (REVIEW / "oar-detail.mp4").exists():
        add(
            REVIEW / "oar-detail.mp4",
            16,
            [],
            [1],
            [1 + 4 * (n - 241) + k for n in swings for k in range(4)],
            True,
        )
    if not preview:
        beats = [1 + int(t * FPS) for _, _, t in ACTS]
        starts = [r.first for r in FILM.values()]
        passed = [round(source_second((n - 1) / FPS) * FPS) + 1 for n in swings]
        for path in (*RELEASE, DEST):
            add(path, LENGTH, beats, starts, passed)
        for stem, start, end in [
            ("opening", 0, 27),
            ("first-flight", 0, 95),
            ("chase", 95, 137),
            ("crossing", 137, 219),
            ("reunion", 219, 300),
        ]:
            path = REVIEW / (stem + ".mp4")
            edits = [
                s.first - start * FPS for s in FILM.values() if start <= s.start < end
            ]
            add(path, end - start, [], edits)
    src = SCRATCH / "native-plan.json"
    dest = SCRATCH / "native-result.json"
    save(src, agenda)
    task([str(app), str(src), str(dest)])
    result = read(dest)
    for spec, line in zip(agenda, result, strict=True):
        demand(
            spec["file"] == line["file"]
            and spec["points"] == line["samples"]
            and spec["chapters"] == line["chapters"]
            and spec["seconds"] * FPS == line["frames"],
            line,
        )
    return result


def browsers(only=(), preview=False):
    tests = {}
    for name in ("chromium", "webkit"):
        for suite in only or ("screening", "studio", "atlas"):
            flags = ["preview"] if preview and suite == "screening" else []
            tests[name + "-" + suite] = task(
                ["node", f"tests/{suite}.cjs", *flags], BROWSER=name
            )
    return tests


def check_assets():
    task([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"])
    task(["node", "tests/models.cjs"])
    reports = {}
    for key in ("Weave", "Barge"):
        data = read(REVIEW / (key + "-gltf.json"))
        demand(data["issues"]["numErrors"] == data["issues"]["numWarnings"] == 0, key)
        reports[key] = dict(
            sha256=sha(ROOT / "studio" / (key + ".glb")), errors=0, warnings=0
        )
    return reports


def run(preview=False):
    if not preview:
        select_media()
    assets = check_assets()
    av = native(preview)
    web = browsers(preview=preview)
    values = dict(assets=assets, native=av, browsers=web)
    if preview:
        save(SCRATCH / "preview-test.json", values)
    else:
        values.update(
            screen=sha(MAIN),
            models=sha(ROOT / "studio/index.html"),
            research=sha(ROOT / "research/index.html"),
            cinema=sha(CHECK),
            source=sha(INDEX),
        )
        save(RECEIPT, values)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "command",
        choices=["preview", "check", "native", "pages"],
        nargs="?",
        default="check",
    )
    cmd = cli.parse_args().command
    if cmd == "native":
        native()
    elif cmd == "pages":
        browsers(("studio", "atlas"))
    else:
        run(cmd == "preview")
