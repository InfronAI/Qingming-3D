"""Collision pass on the evaluated animation. Uses mesh faces, including native
shape keys and modifiers. Broad phase boxes are not reported as intersections.
Run inside Blender after opening the scene. Diagnostic results are in metres.
"""

from pathlib import Path
import json, sys
from functools import lru_cache
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
import numpy as np
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plan import *

args = sys.argv[sys.argv.index("--") + 1 :]
scene = bpy.context.scene
step = int(args[1]) if len(args) > 1 else 1
main = next(o for o in scene.objects if o.name.startswith("漕舟   "))
members = [o for o in main.children_recursive if o.type == "MESH" and "splash" not in o.name]
running = [o for o in scene.objects if "running coil" in o.name]
quay = [
    o
    for o in scene.objects
    if any(k in o.name for k in ("· landing", "· moored", "returning ferry"))
]
revetment = [o for o in scene.objects if any(k in o.name for k in ("驳岸", "护岸", "gravel"))]
oars = [o for o in main.children if o.name.startswith("船橹")]
rudder = next(o for o in main.children if "尾舵" in o.name)
hull = next(o for o in main.children if "舷板" in o.name)
vessel = [hull, rudder] + oars
overhead = [o for o in scene.objects if "rib " in o.name or "transverse bearing" in o.name]
spar = next(o for o in members if "杉桅" in o.name)
quant = next(o for o in members if "quant" in o.name)
tow = [o for o in scene.objects if "towline" in o.name]
deck_period = 2.75
crew = [u for u in main.children if u.get("person")]


def actors(items):
    return [
        o
        for who in items
        for o in who.children_recursive
        if o.type == "MESH" and "lids" not in o.name
    ]


body = actors(crew)
rig = [o for o in members if o.name.startswith(("索 · ", "走绳 ", "后索"))]
ski = actors([u for u in crew if u.get("person") == 11])
pole_targets = [o for o in body if (o not in ski or "臂与手" not in o.name)]
results = {}
narrow = 0
tested = 0
matches = set()


def vertices(o):
    data = o.data
    a = np.empty((len(data.vertices), 3), np.float32)
    data.vertices.foreach_get("co", a.ravel())
    return a


@lru_cache(None)
def fixed(o):
    return vertices(o)


@lru_cache(None)
def topo(obj):
    return [tuple(p.vertices) for p in obj.data.polygons]


def evaluated(obj):
    return obj.evaluated_get(deps)


def world_points(obj):
    o = evaluated(obj)
    m = np.asarray(o.matrix_world)
    v = vertices(o) if obj.data.shape_keys or len(obj.modifiers) else fixed(obj)
    return v @ m[:3, :3].T + m[:3, 3]


@lru_cache(None)
def interval(obj):
    o = evaluated(obj)
    m = np.asarray(o.matrix_world)
    a = np.asarray(o.bound_box) @ m[:3, :3].T + m[:3, 3]
    return a.min(0), a.max(0)


def tree_for(obj):
    o = evaluated(obj)
    face = topo(obj) if not len(obj.modifiers) else [tuple(p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(world_points(obj).tolist(), face)


@lru_cache(None)
def environment(obj):
    return tree_for(obj)


@lru_cache(None)
def bvh(obj):
    if (
        not obj.parent
        and not obj.animation_data
        and not obj.data.shape_keys
        and not len(obj.modifiers)
    ):
        return environment(obj)
    return tree_for(obj)


def inspect(category, left, right):
    global narrow, tested
    a, b = interval(left)
    tree = None
    for other in right:
        tested += 1
        lo, hi = interval(other)
        if (
            b[0] < lo[0]
            or b[1] < lo[1]
            or b[2] < lo[2]
            or a[0] > hi[0]
            or a[1] > hi[1]
            or a[2] > hi[2]
        ):
            continue
        narrow += 1
        if tree is None:
            tree = bvh(left)
        pairs = tree.overlap(bvh(other))
        if not pairs:
            continue
        if (category, left, other) not in matches:
            print(
                "mesh contact",
                f,
                category,
                left.name,
                other.name,
                other.parent and other.parent.name,
                len(pairs),
                flush=True,
            )
            matches.add((category, left, other))
        key = left.name + " / " + other.name
        row = results.setdefault(category, {}).setdefault(key, [])
        if row and row[-1][1] == f - step:
            row[-1][1] = f
            row[-1][2] = max(row[-1][2], len(pairs))
        else:
            row.append([f, f, len(pairs)])


road_users = []
crowd = len(args) > 2 and args[2] == "crowd"
if crowd:
    for o in scene.objects:
        if o.get("person", 0) in range(54, 535) or o.get("person", 0) in range(741, 765):
            pieces = actors([o])
            road_users.append((o, pieces, 1.439 if o.get("porter") else 0.561))
        if "· donkey" in o.name:
            road_users.append((o, actors([o]), 1.311))
        if "curtained litter" in o.name:
            road_users.append((o, [o], 0.696))


def street():
    # Filter by extent along the road, then by lane before testing the
    # evaluated faces. Include shoulder loads and skirts on sloping ground.
    region = []
    for who, children, width in road_users:
        x, y, _ = who.matrix_world.translation
        if abs(x) <= 26.1:
            region.append((x - width, x + width, y, who, children))
    region.sort(key=lambda v: v[0])
    for i, (_, xmax, y, who, parts) in enumerate(region):
        for x2, _, y2, other, items in region[i + 1 :]:
            if x2 > xmax:
                break
            if abs(y - y2) > 1.12:
                continue
            for item in parts:
                inspect(who.name + " / " + other.name, item, items)


for f in range(1, LAST + 1, step):
    scene.frame_set(f)
    deps = bpy.context.evaluated_depsgraph_get()
    interval.cache_clear()
    bvh.cache_clear()
    if crowd:
        street()
        if (f - 1) % (FPS * 5) == 0:
            print("streets", f, tested, narrow, flush=True)
        continue
    t = seconds(f)
    if 25 < t < 45:
        for o in running:
            inspect("rescue", o, members)
    if t < 25.0:
        for o in tow:
            inspect("tow & craft", o, quay)
            if t > 12:
                inspect("tow & shore", o, revetment)
    if 31.0 < t < 63:
        inspect("rig & wood", spar, overhead)
    if 16 < t < 44 or f == 1 or f == LAST:
        for cord in rig:
            inspect("rigging", cord, body + [quant])
    inspect("pole & crew", quant, pole_targets)
    inspect("mast & crew", spar, body)
    inspect("pole & oars", quant, oars)
    if f <= round(deck_period * FPS):
        for number, oar in enumerate(oars):
            inspect("oar & crew", oar, actors([a for a in crew if a["person"] != 30 + number]))
    if 20.0 < t < 61:
        inspect("pole & wood", quant, overhead)
        for o in oars:
            inspect("oar & wood", o, overhead)
    if t < 30.0 or t > 51.0:
        for o in vessel:
            inspect("mooring", o, quay)
    if (f - 1) % (FPS * 5) == 0:
        print("mesh checks", f, tested, narrow, flush=True)
data = dict(range=[1, LAST], step=step, pairs=tested, bvh_pairs=narrow, intersections=results)
Path(args[0]).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
print("done", len(matches), flush=True)
