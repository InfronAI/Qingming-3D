"""./make film — the 300-second production. The crossing has two cuts:
the restored study, and its appearance within the longer film."""

import subprocess as sp
import argparse, sys, os
from story import FILM, NEW, LAST, RIVER, ROOT
from production import sha, demand, active, exclusive
from negatives import (
    BRIDGE,
    STORY_BRIDGE,
    COVERAGE,
    PAUSE,
    Negative,
    extra_shots,
    validate,
    read,
)

LOG = ROOT / "work/log"


def blender(script, scene, *args):
    prefix = [str(ROOT / "blend"), "-t", os.environ.get("QING_THREADS", "5")]
    if scene:
        prefix.append(str(scene))
    return prefix + [
        "--python-exit-code",
        "1",
        "-P",
        str(ROOT / "src" / script),
        "--",
        *args,
    ]


def run(command):
    print("+", " ".join(command), flush=True)
    sp.run(command, cwd=ROOT, check=True)


def list_shots(names, allowed):
    given = names or list(allowed)
    for key in given:
        demand(key in allowed, "Unknown shot here: " + key)
    return given


def build(names, mode="bake"):
    for slug in list_shots(names, NEW):
        run(blender("tableau.py", None, slug, mode))


def continuity():
    run(blender("continuity.py", BRIDGE, "bake"))


def check_scene(slug):
    shot = FILM[slug]
    doc = read(ROOT / "review/sets" / (slug + ".json"))
    demand(doc["sha256"] == sha(shot.path), shot.path)
    demand(doc["frames"] == shot.count and doc["external"] == [], doc["shot"])


def expose(names, kind):
    LOG.mkdir(exist_ok=True, parents=True)
    if kind == "sets":
        for slug in list_shots(names, NEW):
            if PAUSE.exists():
                break
            check_scene(slug)
            run(blender("rushes.py", FILM[slug].path))
            if PAUSE.exists():
                break
            Negative(slug).verify(False)
    elif kind == "coverage":
        demand(
            sha(BRIDGE) == read(COVERAGE)["original"], "Continuity plate out of date"
        )
        shots = list_shots(names, extra_shots())
        run(blender("continuity.py", STORY_BRIDGE, "render", *shots))
        if not PAUSE.exists():
            for key in shots:
                Negative(key, True).verify(False)
    elif kind == "bridge":
        shots = list_shots(names, RIVER)
        run(blender("rushes.py", BRIDGE, *shots))
        if not PAUSE.exists():
            for key in shots:
                Negative(key).verify(False)
    if PAUSE.exists():
        raise SystemExit("Paused at the frame boundary")


def progress():
    extras = extra_shots() if COVERAGE.exists() else []
    done = 0
    for shot in FILM.values():
        ready = shot.path.is_file()
        take = Negative(shot.slug, shot.slug in extras)
        status = "pending"
        if ready:
            status = "stage"
            if take.can.is_file() and take.meta.is_file():
                try:
                    data = take.verify(False)
                    if shot.slug in NEW:
                        sheet = ROOT / "review/sets" / (shot.slug + ".json")
                    else:
                        sheet = COVERAGE if take.extra else ROOT / "review/scene.json"
                    if data["source"]["scene_sha256"] != read(sheet)["sha256"]:
                        status = "changed"
                    else:
                        status = "verified"
                        done += shot.count
                except (OSError, ValueError, KeyError):
                    status = "check"
        print(
            f"{shot.order:02}  {shot.slug:<12}  {shot.start // 60:02}:{shot.start % 60:02}  {shot.count:3}  {status:9}  {shot.title}"
        )
    print("Ready", done, "/", LAST, "exposures")


def measure():
    before = ROOT.parent / "0.2/scenes/Rainbow.blend"
    for label, scene in [("before", before), ("after", BRIDGE)]:
        dest = ROOT / "review" / ("sweeps-" + label + ".json")
        run(
            blender(
                "oar_check.py", scene, str(dest), "old" if label == "before" else "new"
            )
        )
        run(blender("oar_events.py", scene, label))
        run(blender("oar_grip.py", scene))
    for script in (
        "rail_check.py",
        "continuity_check.py",
        "motion_check.py",
        "wardrobe.py",
        "embrace_check.py",
        "reel_check.py",
        "prop_check.py",
        "sightlines.py",
    ):
        run(blender(script, None))


def cover():
    setup = "3456,1728,2,5120,3584,1792,6,16"
    sp.run(
        blender("cover.py", None, "7", "print"),
        cwd=ROOT,
        check=True,
        env=dict(os.environ, COVER=setup),
    )
    run(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-y",
            "-i",
            "review/cover.png",
            "-vf",
            "scale=2160:1080:flags=lanczos,format=yuvj444p",
            "-q:v",
            "1",
            "review/cover.jpg",
        ]
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modules = {
        "sound": "score",
        "finish": "assembly",
        "screen": "projection",
        "review": "checks",
        "audit": "exhibition",
        "package": "archive_feature",
        "restore": "printing",
        "extract": "sampler",
        "prints": "contact_prints",
        "share": "small_print",
    }
    tools = [
        "build",
        "proof",
        "coverage",
        "measure",
        "bridge",
        "render",
        "inserts",
        "negative",
        "status",
        "cover",
        "comparison",
        "detail",
        "oars",
        "all",
    ]
    parser.add_argument(
        "action", nargs="?", default="status", choices=[*tools, *modules]
    )
    parser.add_argument("shots", nargs="*")
    parser.add_argument(
        "--short", action="store_true", help="oars: check only the two restored prints"
    )
    options = parser.parse_args()
    a = options.action
    keys = options.shots
    if options.short and a != "oars":
        parser.error("--short applies to oars")
    if a == "status":
        return progress()
    active()
    if a in ("build", "proof", "coverage"):
        with exclusive("tableau"):
            if a == "coverage":
                return continuity()
            if a == "proof":
                return build(keys, "proof")
            return build(keys)
    if a in ("bridge", "render", "inserts", "negative"):
        with exclusive("photography"):
            if a == "negative":
                return validate()
            return expose(
                keys, {"bridge": "bridge", "render": "sets", "inserts": "coverage"}[a]
            )
    if a == "cover":
        return cover()
    if a == "measure":
        return measure()
    if a == "detail":
        with exclusive("photography"):
            run(blender("highspeed.py", BRIDGE, "render"))
            run([sys.executable, "-Bu", str(ROOT / "src/overcrank.py")])
        return
    if a == "oars":
        if keys:
            parser.error("oars accepts --short or no arguments")
        keys = ["--short"] if options.short else []
        run(blender("oar_windows.py", BRIDGE))
        run([sys.executable, "-Bu", str(ROOT / "src/oar_pixels.py"), *keys])
        run([sys.executable, "-Bu", str(ROOT / "src/oar_registration.py"), *keys])
        return
    if a == "comparison":
        run(
            [
                sys.executable,
                "-Bu",
                str(ROOT / "src/oar_match.py"),
                "output/Rainbow-Bridge.mp4",
            ]
        )
        run([sys.executable, "-Bu", str(ROOT / "src/oar_print.py")])
        return
    if a == "all":
        # Rebuild the native sets. Use ./make render and ./make finish to
        # resume with the existing baked .blends and retain their hashes.
        for cmd in (
            "build",
            "geometry",
            "film build",
            "film coverage",
            "film measure",
            "render",
            "sound",
            "film restore",
            "film comparison",
            "film detail",
            "film sound",
            "film finish",
            "film share",
            "film extract",
            "film extract skim higher first-flight",
            "film extract gust find chase",
            "film extract reach part crossing",
            "film extract loose home reunion",
            "film cover",
            "atlas",
            "studio",
            "film review all",
            "film oars",
            "film screen",
            "film prints",
            "film audit",
            "film package",
        ):
            run([str(ROOT / "make"), *cmd.split()])
        return
    if a in modules:
        run([sys.executable, "-Bu", str(ROOT / "src" / (modules[a] + ".py")), *keys])


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        sys.exit(0)
