"""Recreate a clean set from the source code, away from approved scenes and frames."""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from film import checksum, clip_count
from pin import inputs

root = Path.cwd()
py = sys.executable


def blender():
    command = os.environ.get("BLENDER", ".tools/Blender.app/Contents/MacOS/Blender")
    return str(Path(shutil.which(command) or command).resolve())


def stage(dest):
    for p in inputs():
        if p.suffix in (".blend", ".mp4") or p.parts[0] == "output":
            continue
        (dest / p.parent).mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, dest / p)
    for f in ("movement.json", "water-cues.json"):
        (dest / "assets" / f).unlink(missing_ok=True)
    (dest / "output/audio").mkdir(parents=True)
    (dest / "review").mkdir()


def build(dest, shots):
    stage(dest)
    env = dict(os.environ, BLENDER=blender())
    log = root / "review/detail/rebuild.log"
    log.parent.mkdir(parents=True, exist_ok=True)

    def run(*args):
        print(*args, flush=True)
        with log.open("a") as f:
            subprocess.run(args, cwd=dest, env=env, stdout=f, stderr=subprocess.STDOUT, check=True)

    def report(k, kind):
        path = Path("review", k + "-" + kind + ".json")
        return (json.loads(p.read_text()) for p in [root / path, dest / path])

    records = {}
    for name in shots:
        assert not (dest / (name + ".blend")).exists()
        run("./build", name)
        if name in clip_count:
            run("./audit", name)
            a, b = report(name, "audit")
            fields = (
                "objects",
                "meshes",
                "frames",
                "active_collections",
                "evaluated_hash",
                "direct_probe",
                "near_hits",
            )
        else:
            run("./blend", name + ".blend", "--python-exit-code", "1", "-P", "scripts/check.py")
            a, b = report(name, "check")
            fields = ("repeat",)
        different = [key for key in fields if a[key] != b[key]]
        records[name] = {k: b[k] for k in fields}
        records[name]["differences"] = different
        print(name, "matched" if not different else different, flush=True)
    out = dict(scenes=records)
    if set(shots) >= set(clip_count):
        run("./blend", "ducks.blend", "--python-exit-code", "1", "-P", "scripts/inspect_ducks.py")
        run("./blend", "--python-exit-code", "1", "-P", "scripts/motion_cues.py")
        for script in ("audio", "clip_audio", "water_audio"):
            run(py, "scripts/" + script + ".py")
        files = [Path("assets", s + ".json") for s in ("movement", "water-cues")]
        files += sorted(Path("output/audio").glob("*.wav")) + [Path("output/audio/gain.txt")]
        out["audio"] = {str(p): checksum(dest / p) == checksum(p) for p in files}
    if any(q["differences"] for q in records.values()) or not all(out.get("audio", {}).values()):
        (root / "review/detail/rebuild-differences.json").write_text(json.dumps(out, indent=2))
        raise ValueError("Check review/detail/rebuild-differences.json")
    print(
        "Reconstruction matches",
        len(records),
        "scenes and",
        len(out.get("audio", {})),
        "audio inputs",
        flush=True,
    )
    if len(records) == len(clip_count) + 2:
        (root / "review/rebuild.json").write_text(json.dumps(out, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("shots", nargs="*")
    args = p.parse_args()
    choices = ["gray", "environment", *clip_count]
    if any(k not in choices for k in args.shots):
        p.error("Unknown shot")
    scenes = args.shots or choices
    for study, origin in (("ducks", "creek"), ("slowcoin", "coin")):
        if study in scenes and (origin not in scenes or scenes.index(origin) > scenes.index(study)):
            if origin in scenes:
                scenes.remove(origin)
            scenes.insert(scenes.index(study), origin)
    with TemporaryDirectory(prefix="Bian River ") as temporary:
        build(Path(temporary), scenes)
