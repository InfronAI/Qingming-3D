"""Confirm that each keyed clump starts in the pinch and settles on the real support mesh."""

from pathlib import Path
from collections import Counter
from mathutils import Vector as V
import bpy, sys, json, math
from mathutils.bvhtree import BVHTree

s = bpy.context.scene
assert s.name == "flour"
clumps = [o for o in s.objects if "contact" in o and "surface" in o]
assert len(clumps) == 1488
s.frame_set(1)
substrates = [
    "Pastry board",
    "Rolling pin",
    "Celadon cup",
    "Flour bowl · heap",
    "Kneaded dough",
    "Fresh-cut noodles",
]
bvhs = []
for name in substrates:
    o = s.objects[name]
    bvhs.append(
        BVHTree.FromPolygons(
            [o.matrix_world @ v.co for v in o.data.vertices],
            [p.vertices[:] for p in o.data.polygons],
        )
    )
hand = s.objects["Baker"]
starts = []
landing = []
below = []
moved = []
last = {}
for f in range(1, s.frame_end + 1):
    s.frame_set(f)
    loc = hand.matrix_world
    for o in clumps:
        first = int(o["release"])
        stop = o["contact"]
        if first > f:
            continue
        p = o.matrix_world.translation
        if first == f:
            starts.append((loc.inverted() @ p).length * 1000)
        if stop <= f and o in last:
            if (last[o] - p).length > 1e-7:
                moved.append((o.name, f))
            continue
        heights = [
            (i, t.ray_cast(V((p.x, p.y, 0.416)), V((0, 0, -1)))[0]) for i, t in enumerate(bvhs)
        ]
        height, support = max([(v.z, i) for i, v in heights if v is not None] + [(0, -1)])
        if f >= stop:
            last[o] = p.copy()
            landing.append(abs(height - p.z) * 1000)
            if support != o["surface"] and abs(height - p.z) > 0.000076:
                below.append((o.name, f))
        elif p.z < height - 0.0006:
            below.append((o.name, f))
result = {
    "clumps": len(clumps),
    "first_release": min(o["release"] for o in clumps),
    "last_impact": max(o["contact"] for o in clumps),
    "settled": len(last),
    "max_release_radius_mm": max(starts),
    "max_surface_distance_mm": max(landing),
    "surfaces": dict(
        Counter(substrates[o["surface"]] if o["surface"] >= 0 else "Counter" for o in clumps)
    ),
    "below_surface": below,
    "moving_after_impact": moved,
}
print("FLOUR", str(result)[:781])
Path("review/flour-particles.json").write_text(json.dumps(result, indent=2))
assert not moved and not below and len(last) == len(clumps)
assert max(starts) < 7 and max(landing) < 0.091
