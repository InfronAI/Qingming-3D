"""Read delivered GLBs back through Blender and compare to the film source."""

import bpy, sys, json
import numpy as np
from pathlib import Path
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plan import LAST, FPS, SHIP

work, dest = map(Path, sys.argv[sys.argv.index("--") + 1 :])
scene = bpy.context.scene
times = sorted(
    {
        0,
        144,
        245,
        367,
        408,
        504,
        624,
        660,
        714,
        720,
        743,
        768,
        812,
        873,
        900,
        926,
        950,
        963,
        990,
        1009,
        1020,
        1060,
        1204,
        1415,
        LAST - 1,
    }
)
hull = next(o for o in scene.objects if o.name.startswith("漕舟   "))
labels = ("船橹 ", "尾舵", "杉桅", "后索", "索 · ", "走绳 ")
ref = [o.name for o in hull.children_recursive if o.name.startswith(labels)]
assert len(ref) == 19, ref


def measure(scene, anchor=None):
    mat = anchor.matrix_world.inverted() if anchor else None
    deps = bpy.context.evaluated_depsgraph_get()
    ret = {}
    for name in ref:
        o = scene.objects[name]
        M = mat @ o.matrix_world if mat else o.matrix_world
        if name.startswith(("船橹 ", "尾舵", "杉桅")):
            mark = (
                (0, 0, SHIP["mast"])
                if "桅" in name
                else (0, 0, 2.7)
                if "橹" in name
                else (0, -1.4, 0)
            )
            ret[name] = np.array(M @ Vector(mark))
        else:
            mesh = o.evaluated_get(deps).data
            buf = np.empty(3 * len(mesh.vertices), np.float32)
            mesh.vertices.foreach_get("co", buf)
            ret[name] = (
                buf.reshape(-1, 3) @ np.asarray(M)[:3, :3].T + np.asarray(M)[:3, 3]
            )
    return ret


expected = {}
for n in times:
    scene.frame_set(n + 1)
    expected[n] = measure(scene, hull)


def reopen(filename):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    bpy.ops.import_scene.gltf(filepath=str((work / (filename + ".glb")).resolve()))
    return sc


scene = reopen("Barge")
assert len(scene.objects) == 31
stats = {}
for n in times:
    scene.frame_set(n)
    measurements = measure(scene)
    for name, arr in expected[n].items():
        actual = measurements[name]
        assert arr.shape == actual.shape
        if arr.ndim == 1:
            gap = float(np.linalg.norm(arr - actual))
            group = "rotation"
        else:
            # Importers may reorder indices while rebuilding their loops.
            diff = np.linalg.norm(arr[:, None, :] - actual[None, :, :], axis=-1)
            gap = float(max(diff.min(axis=0).max(), diff.min(axis=1).max()))
            group = "cord"
        if group not in stats or gap > stats[group]["metres"]:
            stats[group] = dict(metres=gap, node=name, frame=n + 1)

scene = reopen("Weave")
assert len(scene.objects) == 35
scene.frame_set(FPS * 9)
active = [obj for obj in scene.objects if obj.location.length > 0.01]
assert len(active) == 21
for o in active:
    if o.name.startswith("贯木"):
        assert abs(o.location.y - 9.72) < 0.001
scene.frame_set(FPS * 18)
assert max(o.location.length for o in scene.objects) < 0.0005
result = dict(
    metres_max=stats,
    compared_frames=[t + 1 for t in times],
    separated_parts=len(active),
)
dest.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
print("DONE", stats, flush=True)
assert stats["rotation"]["metres"] < 0.005 and stats["cord"]["metres"] < 0.0081
