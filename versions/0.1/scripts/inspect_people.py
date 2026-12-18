"""Check moving knees against the outer robe and the rower's hands against the quant."""

from pathlib import Path
import bpy, json, sys
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

s = bpy.context.scene
stride = int(sys.argv[-1]) if "--" in sys.argv else 1
actors = [o for o in s.objects if o.name.startswith("pedestrian_")]
frames = range(1, s.frame_end + 1, stride)
pairs = []
rowers = []
for actor in actors:
    if actor.parent:
        rowers.append(
            (
                next(o for o in actor.children if o.name.startswith("Quant") and " " not in o.name),
                [o for o in actor.children if o.name.startswith("Quant hand")],
            )
        )
    robe = next(o for o in actor.children if o.name.startswith("Robe"))
    legs = [o for o in actor.children if o.name.startswith("Leg")]
    assert len(legs) == 4
    # The first run of quads ends at the bottom cap. The long robe on a
    # cross-slope includes a separate shaping ring just above each shin.
    faces = []
    for polygon in robe.data.polygons:
        if len(polygon.vertices) != 4:
            break
        faces.append(polygon.vertices[:])
    outer = max(max(poly) for poly in faces) + 1
    assert outer in (14 * 36, 15 * 36) and len(faces) == outer - 36
    pairs.append((actor, robe, faces, outer, legs))
collisions = {}
tip_deviation = []
leg_steps = []
prev = {}
foot_drift = []
for f in frames:
    s.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    for actor, robe, faces, outer, legs in pairs:
        mesh = robe.evaluated_get(dg).data
        garment = BVHTree.FromPolygons([v.co for v in mesh.vertices[:outer]], faces)
        for leg in legs:
            mat = robe.matrix_world.inverted() @ leg.matrix_world
            vertices = [mat @ v.co for v in leg.data.vertices]
            if max(p.z for p in vertices) < min(p.co.z for p in mesh.vertices[:36]):
                continue
            pants = BVHTree.FromPolygons(vertices, [p.vertices[:] for p in leg.data.polygons])
            if garment.overlap(pants):
                collisions.setdefault(actor.name, []).append(f)
        if actor["mps"]:
            for j, shoe in enumerate(
                sorted(
                    (o for o in actor.children if o.name.startswith("Shoe")), key=lambda o: o.name
                )
            ):
                p = shoe.matrix_world.translation.copy()
                phase = (
                    (f - 1 + (120 if s.name == "street" else 0)) / 24 / actor["period"]
                    + actor["phase"]
                    + j * 0.5
                ) % 1
                if shoe in prev:
                    d = (p - prev[shoe]).length
                    leg_steps.append(d)
                    if stride / 24 / actor["period"] < phase < 0.5:
                        foot_drift.append(d)
                prev[shoe] = p
    for pole, hands in rowers:
        assert len(hands) == 2
        for hand in hands:
            p = pole.matrix_world.inverted() @ hand.matrix_world.translation
            tip_deviation.append(p.xy.length)
result = {
    "shot": s.name,
    "frames": len(frames),
    "people": len(actors),
    "walking": sum(bool(a["mps"]) for a in actors),
    "rowers": len(rowers),
    "max_pole_error_mm": 1000 * max(tip_deviation, default=0),
    "leg_robe_crossings": {a: sorted(set(v)) for a, v in collisions.items()},
    "max_plant_drift_mm": max(foot_drift, default=0) * 1000,
    "max_shoe_travel_m": max(leg_steps, default=0),
}
print("PEOPLE", str(result)[:550])
if stride == 1:
    Path("review", s.name + "-people.json").write_text(json.dumps(result, indent=2))
    assert result["max_plant_drift_mm"] < 0.02
    assert result["max_pole_error_mm"] < 1
    assert not collisions
