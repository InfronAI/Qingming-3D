"""Replace cuts of proxy movies with their exact original PNGs in a new edit.

Run from the project root with a saved copy of the 720p proxy edit open.
Only visible frames are copied. The original proxy edit remains the source of
extra handles. No source scene or existing destination is overwritten.
"""

import json
from pathlib import Path
import sys

import bpy

root = Path.cwd()
durations = {name: d * 24 for name, d, _ in json.loads(Path("timeline.json").read_text())}
scene = bpy.context.scene
fields = (
    "select",
    "blend_alpha",
    "blend_type",
    "mute",
    "color_tag",
    "lock",
    "use_flip_x",
    "use_flip_y",
    "color_multiply",
    "color_saturation",
)


def record(strip):
    name = strip.name
    shot = strip.get("shot")
    if shot not in durations:
        raise ValueError(f"{name}: unrecognised shot")
    expected = root / "renders/proxy" / (shot + ".mp4")
    if Path(bpy.path.abspath(strip.filepath)).resolve() != expected.resolve():
        raise ValueError(f"{name}: the source movie has been replaced")
    if (
        strip.modifiers
        or strip.retiming_keys
        or strip.use_reverse_frames
        or strip.strobe > 1
        or strip.use_proxy
    ):
        raise ValueError(f"{name}: only cuts at original playback speed are supported")
    if any(
        (
            strip.crop.min_x,
            strip.crop.min_y,
            strip.crop.max_x,
            strip.crop.max_y,
            strip.transform.offset_x,
            strip.transform.offset_y,
            strip.transform.rotation,
        )
    ) or (strip.transform.scale_x != 1 or strip.transform.scale_y != 1):
        raise ValueError(f"{name}: conform before cropping or transforming the picture")
    visible = strip.frame_final_duration
    trimmed = strip.animation_offset_start + strip.frame_offset_start
    if trimmed != int(trimmed) or strip.frame_offset_start < 0 or strip.frame_offset_end < 0:
        raise ValueError(f"{name}: fractional frame or held frame")
    if visible < 1 or trimmed + visible > durations[shot] or abs(strip.fps - 24) > 1e-5:
        raise ValueError(f"{name}: check trim or frame rate")
    folder = root / "renders/final" / shot
    sources = [
        folder / f"frame_{i:04}.png" for i in range(int(trimmed) + 1, int(trimmed) + visible + 1)
    ]
    for path in sources:
        if not path.is_file():
            raise FileNotFoundError(f"Use the full archive or render the missing shot: {path}")
    return dict(
        name=name,
        shot=shot,
        sources=sources,
        start=strip.frame_final_start,
        end=strip.frame_final_end,
        channel=strip.channel,
        settings={k: getattr(strip, k) for k in fields},
    )


def install(dest):
    if dest.parent.resolve() != root or dest.suffix != ".blend" or dest.exists():
        raise ValueError("Supply an unused .blend file name in the project root")
    if scene.get("profile") != "proxy" or scene.render.fps != 24 or scene.render.fps_base != 1:
        raise ValueError("Open a saved 24 fps proxy timeline first")
    seq = scene.sequence_editor
    if not seq or not seq.strips or any(o.type not in ("SOUND", "MOVIE") for o in seq.strips):
        raise ValueError("This version handles picture cuts and sound strips only")
    animation = scene.animation_data
    if animation:
        if animation.drivers or animation.nla_tracks:
            raise ValueError("Timeline drivers or NLA tracks are not supported")
        if animation.action:
            for c in animation.action.fcurves:
                if ".transform." in c.data_path or ".crop." in c.data_path:
                    raise ValueError("Conform before animating the framing")
    pictures = [o for o in seq.strips if o.type == "MOVIE"]
    if not pictures:
        raise ValueError("No movie strips found")
    rows = [record(o) for o in pictures]
    active_name = seq.active_strip.name if seq.active_strip else None
    # Removing a strip may remove animation channels by its RNA path. Keeping
    # the complete scene action preserves fades under the original strip names.
    backup = animation.action.copy() if animation and animation.action else None
    for strip in pictures:
        seq.strips.remove(strip)
    scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
    scene.render.resolution_percentage = 100
    created = []
    for row in sorted(rows, key=lambda r: r["start"]):
        paths = row["sources"]
        strip = seq.strips.new_image(row["name"], str(paths[0]), row["channel"], row["start"])
        for p in paths[1:]:
            strip.elements.append(p.name)
        strip.frame_final_duration = len(paths)
        strip["shot"] = row["shot"]
        for k, v in row["settings"].items():
            setattr(strip, k, v)
        created.append((strip, row))
    if active_name:
        seq.active_strip = seq.strips[active_name]
    if backup:
        scene.animation_data_create().action = backup
    for strip, row in created:
        assert (strip.name, strip.channel, strip.frame_final_start, strip.frame_final_end) == (
            row["name"],
            row["channel"],
            row["start"],
            row["end"],
        )
        assert [e.filename for e in strip.elements] == [x.name for x in row["sources"]]
    scene["profile"] = "final"
    scene["conformed_from"] = Path(bpy.data.filepath).name
    scene.frame_set(scene.frame_current)
    bpy.ops.file.make_paths_relative()
    status = bpy.ops.wm.save_as_mainfile(
        filepath=str(dest.resolve()), copy=True, relative_remap=True
    )
    assert status == {"FINISHED"}
    print("CONFORM", len(rows), "image strips", dest, flush=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    if len(args) != 1:
        raise ValueError("Expected one new output filename after --")
    install(Path(args[0]))
