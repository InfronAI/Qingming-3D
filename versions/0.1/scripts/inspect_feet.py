"""Test actual soles against the evaluated ground, including bevels and raised cleats."""

import bpy, json, sys
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from footing import path, floor_tree
from core import street_clock

s = bpy.context.scene
s.frame_set(1)
offset = street_clock()[0]
shoes = []
for actor in s.objects:
    if not actor.name.startswith("pedestrian_") or actor.parent:
        continue
    boots = sorted([o for o in actor.children if o.name.startswith("Shoe")], key=lambda o: o.name)
    assert len(boots) == 2
    for j, o in enumerate(boots):
        boot = [v.co.copy() for v in o.data.vertices]
        faces = [p.vertices[:] for p in o.data.polygons]
        shoes.append((o, actor, j, boot, faces))

seen = set()
intersections = []
unsupported = []
motion = []
previous = {}
planted = 0
swing = 0
stride = int(sys.argv[-1]) if "--" in sys.argv else 2
assert stride in (1, 2, 4, 8, 16)
for k in range(stride, stride * s.frame_end + 1):
    t = k / stride
    s.frame_set(int(t), subframe=t - int(t))
    for o, a, j, boot, faces in shoes:
        M = o.matrix_world
        loc = M.translation
        phase = ((t - 1 + offset) / 24 / a["period"] + a["phase"] + 0.5 * j) % 1
        support = not a["mps"] or phase < 0.5
        if support:
            planted += 1
            if o in previous:
                motion.append(((loc - previous[o]).length * 1000, o.name, t))
            previous[o] = loc.copy()
        else:
            swing += 1
            previous.pop(o, None)
        pose = (o.name, tuple(round(val, 5) for row in M for val in row), support)
        if pose in seen:
            continue
        seen.add(pose)
        ground = path(loc.x, loc.y)
        tree = floor_tree(ground)
        points = [M @ v for v in boot]

        def contact(depth):
            drop = V((0, 0, depth))
            mesh = BVHTree.FromPolygons([p - drop for p in points], faces)
            return bool(tree.overlap(mesh))

        if contact(0):
            intersections.append((o.name, a.name, t, ground, round(phase, 4)))
        if support and not contact(0.00024):
            unsupported.append((o.name, a.name, t, ground, round(phase, 4)))
data = {
    "shot": s.name,
    "frames": s.frame_end,
    "poses_per_frame": stride,
    "shoes": len(shoes),
    "supported": planted,
    "swing": swing,
    "unique_mesh_checks": len(seen),
    "plant_tolerance_mm": 0.24,
    "max_plant_motion_mm": max(motion),
    "sole_intersections": intersections,
    "unsupported": unsupported,
}
print("STEPS", str(data)[:740], len(intersections), len(unsupported), flush=True)
out = Path("review", s.name + "-feet.json")
if stride != 2:
    out = Path("review", s.name + "-feet-x" + str(stride) + ".json")
out.write_text(json.dumps(data, indent=2, ensure_ascii=False))
assert not intersections and not unsupported and max(motion)[0] < 0.02
