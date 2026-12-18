"""Bounding geometry checks for focus and camera placement; no rendering."""

import bpy, math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

s = bpy.context.scene


def clearance():
    log = []
    for f in range(1, s.frame_end + 1, 2):
        s.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        p = s.camera.matrix_world.translation
        nearest = []
        for dx in [-0.5, 0, 0.5]:
            for dy in [-0.25, 0, 0.25]:
                ray = s.camera.matrix_world.to_3x3() @ Vector((dx, dy, -1))
                hit, q, _, _, o, _ = s.ray_cast(dg, p, ray)
                if hit:
                    nearest.append(((q - p).length, o.name))
        if nearest:
            log.append((*min(nearest), f))
    print("NEAREST", s.name, min(log) if log else None)


def cups():
    for f in (1, 27, 33, 36, 44, 72):
        s.frame_set(f)
        cups = [o for o in s.objects if o.name.startswith("Celadon cup") and o.parent]
        a, b = [o.matrix_world.translation.copy() for o in cups]
        print(
            "Cup rims",
            f,
            round((abs(a.x - b.x) - 2 * 0.0804 * 0.56) * 1000, 3),
            "mm",
            list(a),
            list(b),
        )


if s.name == "cups":
    cups()
else:
    clearance()
