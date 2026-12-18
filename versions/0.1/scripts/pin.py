"""Freeze an explicit editable release, or check every input to it."""

from pathlib import Path
import json
import sys

from film import checksum, clip_count

manifest = Path("review/locked-inputs.json")
first_print = Path("versions/edition-01/output/Bian-River.mp4")
source_files = (
    "build_scene.py",
    "config.json",
    "timeline.json",
    "requirements.txt",
    "pyproject.toml",
    "blend",
    "build",
    "render",
    "audit",
    "preview",
    "film",
    "gray.blend",
    "environment.blend",
)


def group(pattern):
    return sorted(
        p
        for p in Path().glob(pattern)
        if p.is_file() and not p.name.startswith(".") and ".partial." not in p.name
    )


def inputs():
    paths = [*map(Path, source_files), first_print]
    paths += [Path(s + ".blend") for s in clip_count]
    for pattern in (
        "scripts/*.py",
        "scripts/*.sh",
        "scripts/*.html",
        "scripts/*.css",
        "scripts/*.js",
        "assets/*",
        "output/audio/*.wav",
        "output/audio/gain.txt",
    ):
        paths.extend(group(pattern))
    assert len(paths) == len(set(paths))
    for name in ("ambience", "foley", "music", "mix", "city", "coin", "ducks"):
        assert Path("output/audio", name + ".wav") in paths
    return sorted(paths)


def verify(freeze=False):
    info = {str(f): checksum(f) for f in inputs()}
    if freeze:
        if manifest.exists() and json.loads(manifest.read_text()) != info:
            raise SystemExit("Archive the previous manifest before freezing a revision.")
        staged = manifest.with_suffix(".partial.json")
        staged.write_text(json.dumps(info, indent=2) + "\n")
        staged.replace(manifest)
    previous = json.loads(manifest.read_text())
    changes = [k for k in sorted(set(previous) | set(info)) if previous.get(k) != info.get(k)]
    if changes:
        raise SystemExit("Changed inputs: " + str(changes))
    print("Inputs verified:", len(info), flush=True)
    return info


if __name__ == "__main__":
    verify("--freeze" in sys.argv)
