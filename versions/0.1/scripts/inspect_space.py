"""Check crowd paths against other actors, parapets, street frontage and low branches."""

import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

s = bpy.context.scene
step = int(sys.argv[-1]) if "--" in sys.argv else 1
s.frame_set(1)
actors = [o for o in s.objects if o.name.startswith("pedestrian_") and o.parent is None]
children = {a: [o for o in a.children_recursive if o.type == "MESH"] for a in actors}
prefixes = (
    "Joinery",
    "City wall",
    "Woven arch",
    "Quays",
    "Village bridge",
    "Grove · flowering plum",
    "Road · leaves",
    "Willow",
    "Cart",
    "Market ·",
)
props = [o for o in s.objects if o.type == "MESH" and o.name.startswith(prefixes)]
checked_parts = 0
person_tests = 0
collisions = {}
transforms = {}
local = {}


def bbox(o):
    points = [o.matrix_world @ V(corner) for corner in o.bound_box]
    return tuple((min(x), max(x)) for x in zip(*points))


def near(bounds, point):
    return all(a - 1.05 < p < b + 1.05 for (a, b), p in zip(bounds[:2], point.xy))


def overlaps(a, b):
    return all(x <= hi and y >= lo for (x, y), (lo, hi) in zip(a, b))


def geometry(part, transform):
    mesh = part.evaluated_get(dg).data
    return BVHTree.FromPolygons(
        [transform @ v.co for v in mesh.vertices], [p.vertices[:] for p in mesh.polygons]
    )


def record(actor, part, prop, hits):
    if not hits:
        return
    key = f"{actor.name} / {part.name} / {prop.name}"
    collisions.setdefault(key, []).append(f)


for prop in props:
    # The rigid transforms stay fixed. Willow shape keys change the local mesh.
    transforms[prop] = (prop.matrix_world.inverted(), min(prop.matrix_world.to_scale()))
    if not prop.data.shape_keys:
        local[prop] = BVHTree.FromObject(prop, bpy.context.evaluated_depsgraph_get())

areas = {o: bbox(o) for o in props}
for f in range(1, s.frame_end + 1, step):
    s.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    animated = {}
    for prop in props:
        if prop.data.shape_keys:
            areas[prop] = bbox(prop.evaluated_get(dg))
    bounds = {}
    for i, a in enumerate(actors):
        p = a.matrix_world.translation
        bounds[a] = {part: bbox(part) for part in children[a]}
        for b in actors[:i]:
            if (b.matrix_world.translation - p).length > 2.12:
                continue
            person_tests += 1
            for part, span in bounds[a].items():
                for other, box in bounds[b].items():
                    if overlaps(span, box):
                        first = geometry(part, part.matrix_world)
                        second = geometry(other, other.matrix_world)
                        record(a, part, other, first.overlap(second))
        for prop in props:
            if not near(areas[prop], p):
                continue
            inv, scale = transforms[prop]
            tree = local.get(prop)
            if tree is None:
                if prop.data not in animated:
                    animated[prop.data] = BVHTree.FromObject(prop, dg)
                tree = animated[prop.data]
            for part, span in bounds[a].items():
                if not overlaps(span, areas[prop]):
                    continue
                # Feet on the actual walking surfaces are checked more densely
                # in inspect_feet.py, including the stance tolerance.
                if part.name.startswith("Shoe") and prop.name in (
                    "Woven arch",
                    "Quays",
                    "Village bridge",
                    "Quays · stone arch",
                ):
                    continue
                centre = V([(lo + hi) / 2 for lo, hi in span])
                radius = V([(hi - lo) / 2 for lo, hi in span]).length
                if tree.find_nearest(inv @ centre, radius / scale)[0] is None:
                    continue
                checked_parts += 1
                moving = geometry(part, inv @ part.matrix_world)
                record(a, part, prop, moving.overlap(tree))

result = {
    "shot": s.name,
    "frames": len(range(1, s.frame_end + 1, step)),
    "actors": len(actors),
    "surfaces": len(props),
    "parts_near_set": checked_parts,
    "near_actor_pairs": person_tests,
    "collisions": collisions,
}
print("SPACE", s.name, {k: (len(v), v[0], v[-1]) for k, v in collisions.items()}, flush=True)
if step == 1:
    Path("review", s.name + "-space.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False)
    )
    assert not collisions
