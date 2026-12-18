"""Measure both framing and the subframe drop trajectories in the water study."""

import json
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Vector as V

sys.path.insert(0, str(Path(__file__).resolve().parent))
from surface import Surface, feelers
from geom import mesh_in_world, pair

s = bpy.context.scene
assert s.name == "ducks" and s.frame_end == 120 and s.camera.data.dof.use_dof
s.frame_set(1)
parts = feelers(s)
water = Surface(s.objects["Current"])
drops = [o for o in s.objects if o.name.startswith("Drip · bead")]
rings = {o["bird"]: o for o in s.objects if o.name.startswith("Drip · travelling ring")}
ducks = {o.name: o for o in parts if o.name.startswith("Mallard")}
assert len(drops) == len(rings) == len(ducks) == 2
records = []
screen = []
cues = []
contacts = [o for o in s.objects if "trigger" in o and o["source"] in ducks]
assert len(contacts) == 4
for t in range(2, 2 * s.frame_end + 1):
    f = t * 0.5
    s.frame_set(int(f), subframe=f % 1)
    dg = bpy.context.evaluated_depsgraph_get()
    project = s.camera.calc_matrix_camera(dg, x=1920, y=1080) @ s.camera.matrix_world.inverted()
    m = np.array(project)
    for name, bird in ducks.items():
        children = [o for o in bird.children_recursive if o.type == "MESH" and not o.hide_render]
        for child in children:
            coords = mesh_in_world(child, dg)[0]
            q = coords @ m[:, :3].T + m[:, 3]
            assert q[:, 3].min() > 0.1
            uv = 0.5 + 0.5 * q[:, :2] / q[:, 3:]
            screen.append((float(np.minimum(uv, 1 - uv).min()), child.name, name, f))

        def cue(kind, pos, frame=f):
            projected = project @ pos.to_4d()
            dx = float(projected.x / projected.w)
            distance = (s.camera.matrix_world.translation - pos).length
            cues.append(dict(kind=kind, bird=name, frame=frame, pan=dx, distance=distance))

        jaw = next(o for o in children if "call_frame" in o)
        if f == jaw["call_frame"]:
            assert jaw.rotation_euler.y > 0.13
            cue("call", jaw.matrix_world.translation)
        for mark in contacts:
            if name == mark["source"] and mark["trigger"] == f:
                cue(mark["event"], mark.matrix_world.translation)
        if f % 6 == 0:
            cue("wake", bird.matrix_world.translation)
print("MARGIN", min(screen))

for drop in drops:
    release = drop["release"]
    hit = drop["impact"]
    radius = drop["radius"]
    velocity = V(drop["velocity"])
    origin = V(drop["start"])
    bird = ducks[drop["bird"]]
    crown = parts[bird][0]
    ring = rings[drop["bird"]]
    assert abs(hit - ring["impact_frame"]) < 0.00001
    errors = []
    intersections = []
    altitudes = []
    moments = sorted({k / 16 for k in range(round(release * 16), int(hit * 16) + 1)} | {hit})
    for f in moments:
        s.frame_set(int(f), subframe=f % 1)
        dg = bpy.context.evaluated_depsgraph_get()
        t = (f - release) / 24
        expected = origin + velocity * t + V((0, 0, -4.905 * t * t))
        p = drop.matrix_world.translation
        errors.append(((expected - p).length * 1000, f))
        h = float(p.z - radius * drop.scale.z - water.update(dg).z(p.x, p.y))
        altitudes.append((h * 1000, f))
        if f < hit:
            assert h > 0, (f, h)
        if f > release:
            geo = mesh_in_world(drop, dg)
            for part in bird.children_recursive:
                if (
                    part.type == "MESH"
                    and not part.hide_render
                    and pair(geo, mesh_in_world(part, dg))
                ):
                    intersections.append((part.name, f))
        if f == hit:
            projected = (
                s.camera.calc_matrix_camera(dg, x=1920, y=1080)
                @ s.camera.matrix_world.inverted()
                @ p.to_4d()
            )
            cues.append(
                dict(
                    kind="bead",
                    bird=bird.name,
                    frame=hit,
                    pan=projected.x / projected.w,
                    distance=(s.camera.matrix_world.translation - p).length,
                )
            )
            assert (ring.matrix_world.translation - p + V((0, 0, radius))).length < 0.000002
    rec = {
        "bird": bird.name,
        "release": release,
        "water_contact": hit,
        "samples": len(moments),
        "max_flight_error_mm": max(errors),
        "surface_error_mm": altitudes[-1][0],
        "touching_after_release": intersections,
    }
    print("FLIGHT", str(rec)[:340], flush=True)
    records.append(rec)
data = dict(
    frames=120,
    minimum_frame_margin=min(screen),
    drops=records,
    sound_cues=sorted(cues, key=lambda x: x["frame"]),
)
Path("review/ducks-detail.json").write_text(json.dumps(data, indent=2, ensure_ascii=False))
assert min(screen)[0] > 0.06, min(screen)
assert len(cues) == 48
for rec in records:
    assert rec["max_flight_error_mm"][0] < 0.003
    assert abs(rec["surface_error_mm"]) < 0.007
    assert not rec["touching_after_release"]
Path("assets/water-cues.json").write_text(
    json.dumps(data["sound_cues"], indent=2, ensure_ascii=False)
)
print("TRACK", min(screen))
