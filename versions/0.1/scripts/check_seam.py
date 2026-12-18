"""Compare independent Blender projects in the overlapping handles at a cut."""

import bpy, json, math, sys
import numpy as np
from pathlib import Path

root = Path.cwd()
names = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else ["gate", "street"]
assert len(names) == 2
history = []
frames = (-1, 0, 0.5, 1, 2)
for i, name in enumerate(names):
    bpy.ops.wm.open_mainfile(filepath=str(root / (name + ".blend")))
    s = bpy.context.scene
    seq = []
    for t in frames:
        frame = t + (s.frame_end if i == 0 else 0)
        s.frame_set(math.floor(frame), subframe=frame - math.floor(frame))
        objects = {
            o.name: tuple(val for row in o.matrix_world for val in row)
            for o in s.objects
            if o.type not in {"CAMERA", "LIGHT"}
        }
        shapes = {k.name: tuple(b.value for b in k.key_blocks) for k in bpy.data.shape_keys}
        cam = tuple(v for row in s.camera.matrix_world for v in row)
        # Check all local evaluated vertices too, since two projects can share
        # channel weights while having different base shapes or key positions.
        vertices = {}
        if names == ["toast", "cups"]:
            deps = bpy.context.evaluated_depsgraph_get()
            for o in s.objects:
                if o.type != "MESH":
                    continue
                mesh = o.evaluated_get(deps).data
                coords = np.empty(len(mesh.vertices) * 3, dtype=np.float32)
                mesh.vertices.foreach_get("co", coords)
                vertices[o.name] = coords
        seq.append((objects, shapes, cam, vertices))
    history.append(seq)


def diff(a, b):
    assert a.keys() == b.keys(), str(a.keys() ^ b.keys())[:300]
    score = []
    for k in a:
        assert len(a[k]) == len(b[k])
        score.append((max(abs(x - y) for x, y in zip(a[k], b[k])), k))
    return max(score, default=(0, ""))


report = []
for t, (objects1, shapes1, cam1, va), (objects2, shapes2, cam2, vb) in zip(frames, *history):
    assert va.keys() == vb.keys()
    vertex_error = max(((float(np.max(np.abs(va[k] - vb[k]))), k) for k in va), default=(0, ""))
    report.append(
        {
            "relative_frame": t,
            "objects": len(objects1),
            "keys": len(shapes1),
            "world_error": diff(objects1, objects2),
            "shape_error": diff(shapes1, shapes2),
            "evaluated_vertices": sum(len(a) // 3 for a in va.values()),
            "max_local_error_m": vertex_error,
            "camera_error": max(abs(x - y) for x, y in zip(cam1, cam2)),
        }
    )
print("SEAM", report)
Path("review", "-".join(names) + "-seam.json").write_text(json.dumps(report, indent=2))
assert all(rec["world_error"][0] < 0.00005 and rec["shape_error"][0] < 0.0001 for rec in report)
assert all(rec["max_local_error_m"][0] < 0.000003 for rec in report)
if names == ["gate", "street"]:
    assert all(rec["camera_error"] < 0.00005 for rec in report)
