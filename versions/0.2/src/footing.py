"""Actual mesh-to-road distances on the scene, after procedural deformation."""

import bpy, sys, json
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plan import *

args = sys.argv[sys.argv.index("--") + 1 :]
scene = bpy.context.scene
stride = int(args[1]) if len(args) > 1 else 1
foot = [
    bpy.data.objects[o["footing"]]
    for o in scene.objects
    if o.get("role") in ("walk", "robe", "street")
    and o.get("footing")
    and (54 <= o.get("person", 0) < 535 or 741 <= o.get("person", 0) < 765)
]
cargo = [o for o in scene.objects if "hanging load" in o.name]
donkey = [o for o in scene.objects if "four-beat gait" in o.name]
lo = {}
hi = {}


def report(table, key, d, name, f, s):
    if key not in table or s * d > s * table[key][0]:
        table[key] = [round(float(d), 5), name, f]


def points(o):
    v = np.empty((len(o.data.vertices), 3), np.float32)
    o.data.vertices.foreach_get("co", v.ravel())
    return v


def check(o, p):
    m = np.asarray(o.matrix_world)
    x = p @ m[0, :3] + m[0, 3]
    z = p @ m[2, :3] + m[2, 3]
    h = H + (B["summit"] - H) * 0.5 * (1 + np.cos(np.pi * np.minimum(1.0, abs(x) / B["approach"])))
    return (z - h).min()


fixed = [(o, points(o)) for o in cargo]
cc = 0
for f in range(1, LAST + 1, stride):
    scene.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    for o, p in fixed:
        report(lo, "basket", check(o, p), o.parent.name, f, -1)
    for o in foot + donkey:
        if abs(o.matrix_world.translation.x) > 18.29:
            continue
        ob = o.evaluated_get(dg)
        q = points(ob)
        d = check(ob, q[q[:, 2] < 0.31])
        k = "person" if o in foot else "donkey"
        report(lo, k, d, o.parent.name, f, -1)
        report(hi, k, d, o.parent.name, f, 1)
        cc += 1
    if f % (FPS * 5) == 1:
        print("ground", f, lo, hi, flush=True)
out = {"stride": stride, "samples": cc, "minimum_m": lo, "maximum_m": hi}
print(out, flush=True)
Path(args[0]).write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n")
