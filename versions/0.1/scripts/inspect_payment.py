"""Measure the two independent contacts, the free flight, and the supported coin."""

from pathlib import Path
import bpy, json, math
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from geom import mesh_in_world, pair
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

s = bpy.context.scene
assert s.name == "coin"
cash = s.objects["Cash"]
giver = s.objects["Pinching hand"]
palm = s.objects["Open palm"]
sleeves = [o for o in s.objects if o.name.startswith("Silk sleeve")]
summary = []
hand_overlap = []
vessel_overlap = []


def signed_distance(tree, point):
    q, n, _, d = tree.find_nearest(point)
    return math.copysign(d * 1000, (point - q).dot(n))


release = float(giver.parent["release_frame"])
moments = sorted(
    {i / 2 for i in range(2, 2 * s.frame_end + 1)}
    | {i / 8 for i in range(39 * 8, 46 * 8 + 1)}
    | {release}
)
fall_error = []
pad_offset = []
follow_error = []
vessels = [o for o in s.objects if o.name.startswith("Celadon cup")]
assert len(vessels) == 2
for f in moments:
    s.frame_set(int(f), subframe=f - int(f))
    center = cash.matrix_world.translation
    if f <= release:
        pad_offset.append((1000 * (center - giver.parent.matrix_world.translation).length, f))
    if release <= f <= 43:
        target = 0.144 - 4.905 * ((f - release) / 24) ** 2
        fall_error.append((1000 * abs(center.z - target), f))
    if f >= 43:
        goal = palm.parent.matrix_world @ V((0, 0, 0.00095))
        follow_error.append((1000 * (center - goal).length, f))
    deps = bpy.context.evaluated_depsgraph_get()
    g = mesh_in_world(giver, deps)
    p = mesh_in_world(palm, deps)
    if pair(g, p):
        hand_overlap.append(f)
    if f.is_integer() or 39 <= f <= 46:
        for vessel in vessels:
            asset = mesh_in_world(vessel, deps)
            for body, geo in [
                (giver, g),
                (palm, p),
                *((o, mesh_in_world(o, deps)) for o in sleeves),
            ]:
                if pair(geo, asset):
                    vessel_overlap.append([f, body.name, vessel.name])
    if f not in [1, 28, 36, 49, 58, 68, 72] and not 39 <= f <= 46:
        continue
    pads = [[], [], []]
    moving = BVHTree.FromObject(giver, deps)
    receiving = BVHTree.FromObject(palm, deps)
    a = giver.matrix_world.inverted() @ cash.matrix_world
    b = palm.matrix_world.inverted() @ cash.matrix_world
    for v in cash.evaluated_get(deps).data.vertices:
        pt = a @ v.co
        pads[int(pt.y > 0)].append(signed_distance(moving, pt))
        pads[2].append(signed_distance(receiving, b @ v.co))
    summary.append(
        {
            "frame": f,
            "thumb_mm": min(pads[0], default=None),
            "index_mm": min(pads[1], default=None),
            "palm_mm": min(pads[2]),
        }
    )
result = {
    "poses": len(moments),
    "release": release,
    "impact": 43,
    "max_pinch_center_error_mm": max(pad_offset),
    "max_ballistic_error_mm": max(fall_error),
    "max_follow_error_mm": max(follow_error),
    "hand_intersections": hand_overlap,
    "bowl_intersections": vessel_overlap,
    "gaps": summary,
}
print("PAYMENT", str(result)[:1240])
Path("review/payment.json").write_text(json.dumps(result, indent=2))
assert not hand_overlap and not vessel_overlap
assert max(pad_offset + fall_error + follow_error)[0] < 0.001
for x in summary:
    assert all(v is None or v >= -0.01 for k, v in x.items() if k.endswith("_mm")), x
    if x["frame"] <= release:
        assert all(-0.01 <= x[k] < 0.1 for k in ("thumb_mm", "index_mm")), x
    if x["frame"] >= 43:
        assert -0.006 <= x["palm_mm"] < 0.025, x
