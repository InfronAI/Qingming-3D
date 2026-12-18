"""Publish portable model assets, then assemble the WebGL reader."""

import base64, gzip, tempfile
from folio import read, render_page
from production import (
    ROOT,
    WORK,
    REVIEW,
    SCENE,
    CUTS,
    FPS,
    EDL,
    build,
    scene_key,
    blender,
    token,
    sha,
    publish,
    save,
    demand,
)

STUDIO = ROOT / "studio"
ASSEMBLY = REVIEW / "studio.json"
MODELS = ("Weave.glb", "Barge.glb")
CACHE = WORK / "study"


def package_binary(file, dest):
    payload = gzip.compress(file.read_bytes(), compresslevel=6, mtime=0)
    name = file.stem
    publish(
        dest, f'PROGRAMS["{name}"]="{base64.b64encode(payload).decode("ascii")}";\n'
    )


def collect(force=False):
    cached = read(ASSEMBLY) if ASSEMBLY.exists() else {}
    key = token(
        [
            scene_key(),
            *[
                sha(ROOT / "src" / (m + ".py"))
                for m in ["glb_writer", "extract", "roundtrip", "studybank"]
            ],
        ]
    )
    files = (
        [STUDIO / m for m in MODELS]
        + [STUDIO / (m.split(".")[0] + ".js") for m in MODELS]
        + [CACHE / "capture.json"]
    )
    if (
        not force
        and cached.get("key") == key
        and all(
            p.is_file() and sha(p) == cached.get("sha256", {}).get(p.name)
            for p in files
        )
    ):
        return read(CACHE / "capture.json")
    STUDIO.mkdir(exist_ok=True)
    CACHE.mkdir(exist_ok=True)
    source = build()
    with tempfile.TemporaryDirectory(dir=WORK) as scratch:
        from pathlib import Path

        tmp = Path(scratch)
        blender("export", "src/extract.py", [tmp], SCENE)
        blender("roundtrip", "src/roundtrip.py", [tmp, tmp / "roundtrip.json"], SCENE)
        report = read(tmp / "capture.json")
        demand(
            report["source"] == source["scene_key"] == scene_key(), "导出期间场景已改变"
        )
        checks = read(tmp / "roundtrip.json")
        for file in MODELS:
            package_binary(tmp / file, (tmp / file).with_suffix(".js"))
        for out in files:
            (tmp / out.name).replace(out)
    summary = {k: v for k, v in report.items() if k != "poses"}
    summary.update(roundtrip=checks, sha256={p.name: sha(p) for p in files}, key=key)
    save(ASSEMBLY, summary)
    return report


def assemble(force=False):
    from story import FILM

    data = collect(force)
    import struct, json

    with (STUDIO / "Weave.glb").open("rb") as src:
        info = src.read(20)
        nodes = json.loads(src.read(struct.unpack("<I", info[12:16])[0]))["nodes"]
    extras = [r["extras"] for r in nodes]
    data["structure"] = {
        "three": next(v["axis_xz"] for v in extras if v["group"] == "three"),
        "four": next(v["axis_xz"] for v in extras if v["group"] == "four"),
        "keys": sorted(v["tie_xz"] for v in extras if v["group"] == "keys"),
    }
    timing = []
    for slug, seconds, name, line in EDL:
        a, b = CUTS[slug]
        timing.append(
            dict(
                slug=slug,
                label=name,
                start=(a - 1) / FPS,
                end=b / FPS,
                filmFrame=FILM[slug].first,
                fps=FPS,
            )
        )
    data.update(timing=timing, roundtrip=read(ASSEMBLY)["roundtrip"])
    render_page("studio", STUDIO / "index.html", data)
