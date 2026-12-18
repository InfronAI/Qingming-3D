"""Check people against the mesh surface of stalls, umbrellas and handcarts."""

import bpy, sys, json
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V

s = bpy.context.scene
stride = int(sys.argv[-1]) if "--" in sys.argv else 1
s.frame_set(1)
props = [o for o in s.objects if o.type == "MESH" and o.name.startswith(("Market ·", "Cart"))]
actors = [o for o in s.objects if o.name.startswith("pedestrian_") and not o.parent]
children = {a: [o for o in a.children_recursive if o.type == "MESH"] for a in actors}


def tree(o, dg):
    obj = o.evaluated_get(dg)
    mesh = obj.data
    world = obj.matrix_world.copy()
    return BVHTree.FromPolygons(
        [world @ v.co for v in mesh.vertices], [p.vertices[:] for p in mesh.polygons]
    )


def bounds(o):
    points = [o.matrix_world @ V(corner) for corner in o.bound_box]
    return [(min(coord), max(coord)) for coord in zip(*points)]


deps = bpy.context.evaluated_depsgraph_get()
geo = {o: tree(o, deps) for o in props}
area = {o: bounds(o) for o in props}
result = {}
nearest = (1e10, "", 0)
for f in range(1, s.frame_end + 1, stride):
    s.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    for i, a in enumerate(actors):
        pos = a.matrix_world.translation
        for b in actors[:i]:
            nearest = min(
                nearest, ((pos - b.matrix_world.translation).length, a.name + " / " + b.name, f)
            )
        suspects = [
            o
            for o in props
            if all(lo - 0.94 < p < hi + 0.94 for (lo, hi), p in zip(area[o][:2], pos.xy))
        ]
        if not suspects:
            continue
        for part in children[a]:
            span = bounds(part)
            test = [
                o
                for o in suspects
                if all(x <= hi and y >= lo for (x, y), (lo, hi) in zip(span, area[o]))
            ]
            if not test:
                continue
            shape = tree(part, dg)
            for o in test:
                contacts = geo[o].overlap(shape)
                if contacts:
                    key = a.name + " / " + part.name + " / " + o.name
                    result.setdefault(key, []).append(f)
output = {
    "shot": s.name,
    "frames": len(range(1, s.frame_end + 1, stride)),
    "tested_props": len(props),
    "closest_pair_m": nearest,
    "contacts": result,
}
print("STAGING", str(output)[:1680])
if stride == 1:
    Path("review", s.name + "-staging.json").write_text(json.dumps(output, indent=2))
    assert not result
