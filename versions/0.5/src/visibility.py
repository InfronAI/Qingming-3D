"""Locate rapid accelerations relative to the actual cameras.
Some actors stop moving just after their shot ends. Keep such events
distinguishable from jumps on screen.
"""

import sys, bpy
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view

sys.path.insert(0, str(Path(__file__).resolve().parent))
from production import REVIEW, save, sha
from negatives import BRIDGE, read
from story import FPS, OFFSET, RIVER
from mathutils import Vector

scene = bpy.context.scene
checks = read(REVIEW / "movement.json")
items = []
assert sha(BRIDGE) == checks["bridge"]["key"][0]
for r in checks["bridge"]["flags"]:
    frames = []
    centre = r["change"][1]
    for f in range(centre - 2, centre + 3):
        scene.frame_set(f)
        slug = next(name for name, (a, z) in RIVER.items() if a <= f <= z)
        ob = scene.objects[r["name"]]
        cam = scene.camera
        box = [
            world_to_camera_view(scene, cam, ob.matrix_world @ Vector(p))
            for p in ob.bound_box
        ]
        u, v, z = zip(*box)
        outside = (
            max(z) < 0.0 or min(u) > 1.0 or max(u) < 0.0 or min(v) > 1.0 or max(v) < 0.0
        )
        frames.append(
            dict(
                plate=f,
                feature=OFFSET * FPS + f,
                slug=slug,
                camera=cam.name,
                uv=[min(u), max(u), min(v), max(v)],
                min_z=min(z),
                max_z=max(z),
                hidden=ob.hide_render,
                offscreen=bool(outside),
            )
        )
    items.append(dict(name=r["name"], frames=frames))
    print(
        r["name"],
        [(k["plate"], k["offscreen"], k["hidden"]) for k in frames],
        flush=True,
    )
save(REVIEW / "field-of-view.json", dict(source=sha(BRIDGE), items=items))
