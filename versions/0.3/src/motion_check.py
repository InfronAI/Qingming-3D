"""Read evaluated action channels in every finished set. Report the
largest one-frame rotations (in SO(3), not in Euler coordinates), and
position discontinuities in local coordinates for visual follow-up.
A large value is a screening flag, not by itself evidence of an error.
"""

import sys, math
from pathlib import Path
import bpy
import numpy as np
from mathutils import Quaternion, Euler

sys.path.insert(0, str(Path(__file__).resolve().parent))
from story import ROOT, FILM, NEW, LAST, FPS, RIVER
from production import sha, save
from negatives import read, BRIDGE, STORY_BRIDGE


def action_curves(obj):
    anim = obj.animation_data
    if anim is None or anim.action is None:
        return []
    action = anim.action
    if len(action.layers):
        result = []
        for layer in action.layers:
            for strip in layer.strips:
                bag = strip.channelbag(anim.action_slot)
                if bag:
                    result.extend(bag.fcurves)
        return result
    return list(action.fcurves)


def get(obj, frames, prop, curves):
    tracks = {c.array_index: c for c in curves if c.data_path == prop}
    if not tracks:
        return
    values = []
    for j, val in enumerate(getattr(obj, prop)):
        if j in tracks:
            curve = tracks[j]
            values.append(np.asarray([curve.evaluate(f) for f in frames]))
        else:
            values.append(np.repeat(val, len(frames)))
    x = np.column_stack(values)
    assert np.isfinite(x).all()
    return x


def largest(array, first):
    i = int(array.argmax())
    return round(float(array[i]), 5), i + first + 1


def sample(obj, frames):
    curves = action_curves(obj)
    if not curves:
        return
    prop = (
        "rotation_quaternion" if obj.rotation_mode == "QUATERNION" else "rotation_euler"
    )
    rot = get(obj, frames, prop, curves)
    pos = get(obj, frames, "location", curves)
    turn = (0.0, 0)
    distance = (0.0, 0)
    jump = (0.0, 0)
    if rot is not None:
        if prop == "rotation_euler":
            rot = np.asarray(
                [Euler(row, obj.rotation_mode).to_quaternion()[:] for row in rot]
            )
        mag = np.linalg.norm(rot, axis=1)
        assert np.min(mag) > 0.01, (obj.name, mag.min())
        rot /= mag[:, None]
        dot = np.abs((rot[:-1] * rot[1:]).sum(axis=-1))
        turn = largest(np.rad2deg(2 * np.arccos(np.clip(dot, 0, 1))), frames.start)
    if pos is not None:
        delta = np.diff(pos, axis=0)
        distance = largest(np.linalg.norm(delta, axis=-1), frames.start)
        jump = largest(np.linalg.norm(np.diff(delta, axis=0), axis=-1), frames.start)
    if pos is None and rot is None:
        return
    return dict(
        name=obj.name,
        type=obj.type,
        space=obj.parent.name if obj.parent else None,
        rotation=turn,
        shift=distance,
        change=jump,
        format=prop if rot is not None else None,
    )


def audit(slug):
    file = {"bridge": BRIDGE, "coverage": STORY_BRIDGE}.get(slug)
    if file is None:
        file = FILM[slug].path
    path = ROOT / "work/movement" / (slug + ".json")
    key = [sha(file), sha(Path(__file__))]
    if path.exists():
        doc = read(path)
        if doc["key"] == key:
            return doc
    bpy.ops.wm.open_mainfile(filepath=str(file), load_ui=False)
    scene = bpy.context.scene
    limit = scene.frame_end
    assert limit == (FILM[slug].count if slug in NEW else 1680)
    assert not scene.render.use_motion_blur
    frames = range(1, limit + 1)
    objects = []
    for o in scene.objects:
        data = sample(o, frames)
        if data:
            objects.append(data)
    worst = {}
    for label in ("rotation", "shift", "change"):
        top = sorted(objects, key=lambda v: v[label][0], reverse=True)
        worst[label] = top[0] if top else None
    flags = [
        r
        for r in objects
        if r["rotation"][0] > 27 or r["shift"][0] > 0.66 or r["change"][0] > 0.327
    ]
    doc = dict(
        key=key,
        slug=slug,
        frames=limit,
        animated=len(objects),
        rotation_tracks=sum(bool(v["format"]) for v in objects),
        worst=worst,
        flags=flags,
    )
    print(
        "MOTION",
        slug,
        limit,
        len(objects),
        len(flags),
        [(r["name"], r[what]) for what, r in worst.items() if r],
        flush=True,
    )
    save(path, doc)
    return doc


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1 :]
    allsets = ["bridge", "coverage", *NEW]
    records = {key: audit(key) for key in (args or allsets)}
    if len(records) == len(allsets):
        save(ROOT / "review/movement.json", records)
