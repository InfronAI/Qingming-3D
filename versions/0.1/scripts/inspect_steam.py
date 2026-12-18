"""Evaluate serving, including the swept lid and the two individual chopsticks."""

from pathlib import Path
import sys, bpy, json
import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from geom import mesh_in_world, pair

s = bpy.context.scene
assert s.name == "steam"
hero = next(o for o in s.objects if o.get("hero"))
neighbors = [o for o in s.objects if o.name.startswith("Pleated bun") and o != hero]
sticks = [o for o in s.objects if o.name.startswith("Serving chopstick")]
lid = s.objects["Steamer lid"]
hand = s.objects["Lifting grip"]
assert len(neighbors) == 7 and len(sticks) == 2
clashes = {}
grip = []
handle = []
for half in range(2, 2 * s.frame_end + 1):
    f = half / 2
    s.frame_set(half // 2, subframe=f % 1)
    dg = bpy.context.evaluated_depsgraph_get()
    objs = [hero, *sticks, *neighbors]
    if f <= 19:
        objs += [lid]
    shapes = {o: mesh_in_world(o, dg) for o in objs}
    for i, x in enumerate(objs):
        for y in objs[:i]:
            if x in neighbors and y in neighbors:
                continue
            if pair(shapes[x], shapes[y]):
                clashes.setdefault(x.name + " / " + y.name, []).append(f)
    if f in [1, 9, 18]:
        if pair(shapes[lid], mesh_in_world(hand, dg)):
            clashes.setdefault("handle / fingers", []).append(f)
        shape = BVHTree.FromObject(lid, dg)
        mat = lid.matrix_world.inverted() @ hand.matrix_world
        pts = np.empty((len(hand.data.vertices), 3), dtype=np.float32)
        hand.data.vertices.foreach_get("co", pts.ravel())
        x, y, z = pts.T
        close = (np.hypot(x, z) < 0.008) & (abs(y) <= 0.031)
        bands = []
        for center in (-0.027, -0.009, 0.01, 0.029, None):
            mask = (x < -0.0055) if center is None else ((abs(y - center) < 0.006) & (z < -0.003))
            bands.append(
                min(
                    shape.find_nearest(mat @ hand.data.vertices[j].co)[3] * 1000
                    for j in np.nonzero(close & mask)[0]
                )
            )
        handle.append((f, bands))
    if f >= 17:
        # The cylindrical side of each tip meets a fold of the bun. Sample from
        # both meshes, since the nearest point can lie inside a long shaft face.
        shape = BVHTree.FromObject(hero, dg)
        mesh = hero.evaluated_get(dg).data
        gaps = []
        for stick in sticks:
            mat = hero.matrix_world.inverted() @ stick.matrix_world
            reverse = mat.inverted()
            stick_bvh = BVHTree.FromObject(stick, dg)
            dist = min(shape.find_nearest(mat @ v.co)[3] for v in stick.data.vertices)
            bun_dist = min(
                stick_bvh.find_nearest(reverse @ v.co)[3]
                for v in mesh.vertices
                if v.co.y * mat.translation.y > 0.0014 and -0.005 < v.co.x < 0.025
            )
            gaps.append(1000 * min(dist, bun_dist))
        grip.append(gaps)
report = {
    "shot": s.name,
    "checks": 2 * s.frame_end - 1,
    "contact_frame": 17,
    "clashes": clashes,
    "handle_fingers_mm": handle,
    "grip_min_mm": [min(v) for v in zip(*grip)],
    "grip_max_mm": [max(v) for v in zip(*grip)],
}
print("STEAM", str(report)[:946])
Path("review/steam-service.json").write_text(json.dumps(report, indent=2))
assert not clashes and max(report["grip_max_mm"]) < 0.19
assert max(max(bands) for f, bands in handle) < 0.13
