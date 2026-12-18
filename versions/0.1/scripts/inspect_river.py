"""Test the moving river craft, sampled waterline and baked surface responses."""

import json, sys
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from surface import Surface, feelers, read, crossing

s = bpy.context.scene
assert s.name in ("creek", "city", "market", "return", "ducks")
s.frame_set(1)
dg = bpy.context.evaluated_depsgraph_get()
craft = [o for o in s.objects if o.name.startswith("Sampan")]
support = [o for o in s.objects if o.name.startswith(("Woven arch", "Quays", "Village bridge"))]
ripples = [o for o in s.objects if "trigger" in o and "source" in o and "droplets" in o]
water = s.objects["Current"]
level = Surface(water)
targets = feelers(s)
assert len(craft) == (1 if s.name in ("creek", "ducks") else 3) and len(targets) == 3
assert len({(q["trigger"], q["source"]) for q in ripples}) == len(ripples)
record = {}
events = []
wet = {}
collisions = {}
shoes = []
optic = []
clearance = []
wave_errors = []
extrema = {o.name: [] for o in targets}


def geometry(o):
    geo = o.evaluated_get(dg).data
    xyz = np.empty((len(geo.vertices), 3), np.float32)
    geo.vertices.foreach_get("co", xyz.reshape(-1))
    tri = np.empty((len(geo.loop_triangles), 3), np.int32)
    geo.loop_triangles.foreach_get("vertices", tri.reshape(-1))
    return xyz, tri


def transform(xyz, m):
    a = np.asarray(m, dtype=np.float32)
    return xyz @ a[:3, :3].T + a[:3, 3]


def bvh(xyz, tri):
    return BVHTree.FromPolygons(xyz.tolist(), tri.tolist(), all_triangles=True)


def compact(xyz, tri):
    ids, faces = np.unique(tri, return_inverse=True)
    return bvh(xyz[ids], faces.reshape(-1, 3))


def bounds(xyz, tri):
    points = xyz[tri]
    return points.min(axis=1), points.max(axis=1)


def selection(box, lo, hi):
    starts, ends = box
    keep = np.ones(len(starts), dtype=bool)
    for i in range(3):
        keep &= (ends[:, i] >= lo[i]) & (starts[:, i] <= hi[i])
    return keep


def collide(a, b):
    collisions.setdefault(a.name + " / " + b.name, []).append(f)


# Use a static tree for the hull and reduce the shoreline to the nearest triangles.
# The village mesh also includes the reeds, boulders and sloping embankments.
banks = []
bridge = s.objects.get("Woven arch")
if bridge:
    overhead = BVHTree.FromObject(bridge, dg)
for o in support:
    xyz, tri = geometry(o)
    xyz = transform(xyz, o.matrix_world)
    banks.append((o, xyz, tri, bounds(xyz, tri), xyz.min(0), xyz.max(0)))


def bank_contacts(o, xyz, tri):
    lo = xyz.min(0)
    hi = xyz.max(0)
    boxes = None
    for fixed, points, indices, box, a, b in banks:
        if (a > hi).any() or (lo > b).any():
            continue
        selected = indices[selection(box, lo, hi)]
        if not len(selected):
            continue
        nearby = points[selected].reshape(-1, 3)
        if boxes is None:
            boxes = bounds(xyz, tri)
        candidates = tri[selection(boxes, nearby.min(0), nearby.max(0))]
        if len(candidates) and compact(points, selected).overlap(compact(xyz, candidates)):
            collide(o, fixed)


solids = {}
for boat in craft:
    parts = [o for o in boat.children_recursive if o.type == "MESH"]
    hull = next(o for o in parts if o.name.startswith("Reed awning"))
    pole = next(o for o in parts if o.name.split(".")[0] == "Quant")
    xyz, tri = geometry(hull)
    solids[hull] = (boat, pole, xyz, tri, bvh(xyz, tri), [o for o in parts if o != hull])
    for o in parts:
        if not o.data.shape_keys:
            record[o] = geometry(o)

for f in range(1, s.frame_end + 1):
    s.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    cam = s.camera.matrix_world.translation.copy()
    level.update(dg)
    if f in (1, s.frame_end // 2, s.frame_end):
        mesh = water.evaluated_get(dg)
        for j in range(257):
            x, y = 5.319 * np.sin(j * 12.104), 22.79 * np.cos(13.13 * j)
            hit, p, _, _ = mesh.ray_cast((x, y, 1), (0, 0, -1))
            assert hit
            wave_errors.append(abs(float(level.z(x, y)) - p.z))
    if bridge and abs(cam.y) < 3.5:
        _, _, _, distance = overhead.ray_cast(cam, V((0, 0, 1)))
        if distance is not None:
            clearance.append((distance, f))
    for o, sensor in targets.items():
        depth, p = read(sensor, level)
        extrema[o.name].append(depth)
        event = crossing(o, wet.get(o, depth), depth)
        wet[o] = depth
        if event:
            ring = next(q for q in ripples if q["trigger"] == f and q["source"] == o.name)
            p.z += depth
            drift = (ring.matrix_world.translation - p).length
            assert ring["event"] == event and drift < 0.00002
            events.append(
                {"actor": o.name, "event": event, "frame": f, "origin_error_mm": drift * 1000}
            )
    for q in ripples:
        if not q["trigger"] <= f <= q["last"]:
            continue
        crest = q.evaluated_get(dg).data
        xyz = np.empty((len(crest.vertices), 3), np.float32)
        crest.vertices.foreach_get("co", xyz.reshape(-1))
        verts = transform(xyz[:640], q.matrix_world)
        h = verts[:, 2] - level.z(*verts[:, :2].T)
        assert h.max() < 0.032 and h.reshape(-1, 5)[:, [0, -1]].max() < 0
        if f == q["trigger"] + 3:
            assert h.max() > 0.002
    for hull, (boat, pole, xyz, tri, tree, parts) in solids.items():
        H = hull.matrix_world
        inv = H.inverted()
        scale = boat.scale.x
        optic.append((tree.find_nearest(inv @ cam)[3] * scale, f, boat.name))
        bank_contacts(hull, transform(xyz, H), tri)
        crew = {}
        for part in parts:
            pos, ids = record[part] if part in record else geometry(part)
            tr = part.matrix_world
            bank_contacts(part, transform(pos, tr), ids)
            local = transform(pos, inv @ tr)
            body = crew[part] = bvh(local, ids)
            if not part.name.startswith("Pennant") and tree.overlap(body):
                collide(hull, part)
            if f in (1, s.frame_end) and part.name.startswith("Shoe"):
                shoes.append(
                    (min(tree.find_nearest(v)[3] for v in local) * scale * 1000, f, part.name)
                )
        for part, body in crew.items():
            if part != pole and not part.name.startswith("Quant hand") and crew[pole].overlap(body):
                collide(pole, part)

report = {
    "shot": s.name,
    "frames": s.frame_end,
    "boats": len(craft),
    "tested_static_objects": [o.name for o in support],
    "camera_to_hull_m": min(optic),
    "vertical_to_arch_m": min(clearance) if clearance else None,
    "sole_clearance_range_mm": [min(shoes)[0], max(shoes)[0]],
    "water_height_rays": len(wave_errors),
    "max_height_error_mm": max(wave_errors) * 1000,
    "tip_immersion_m": {name: [min(ds), max(ds)] for name, ds in extrema.items()},
    "contacts": events,
    "intersections": collisions,
}
print(
    "RIVER",
    s.name,
    report["camera_to_hull_m"],
    report["sole_clearance_range_mm"],
    len(events),
    str(collisions)[:360],
    flush=True,
)
Path("review", s.name + "-river.json").write_text(json.dumps(report, indent=2, ensure_ascii=False))
assert len(events) == len(ripples) and not collisions
assert max(wave_errors) < 0.00001 and max(shoes)[0] < 0.15 and min(optic)[0] > 0.6
if s.name == "city":
    assert clearance and min(clearance)[0] > 3.5
if s.name in ("creek", "ducks"):
    assert sum(e["event"] == "duck_dip" for e in events) == 2
