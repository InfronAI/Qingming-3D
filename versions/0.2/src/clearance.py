"""Read-only measurements on the actual Blender scene, after evaluation.

Under-arch certification uses the minimum cross-section over the 21 alternating
rows for every x. This envelope is more restrictive than the gaps between rows.
It is a film blocking test, not a calculation of load-bearing capacity.
"""

import bpy
import sys, json, math
from mathutils import Vector as V
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plan import *
from arch import THREE, FOUR, TIES, T, R

args = sys.argv[sys.argv.index("--") + 1 :]
target = Path(args[0])
every = int(args[1]) if len(args) > 1 else 1
s = bpy.context.scene
root = next(o for o in s.objects if o.name.startswith("漕舟   "))


def meshes(o):
    return [q for q in o.children_recursive if q.type == "MESH"]


spar = next(o for o in root.children if "Heel" in o.name)
rod = next(o for o in root.children if "quant" in o.name)
heads = [o for o in meshes(root) if "面 · " in o.name]
arms = [o for o in meshes(root) if "臂与手" in o.name]
sweeps = [o for o in root.children if o.name.startswith("船橹")]
hull = next(o for o in root.children if o.name.startswith("舷板"))
ropes = [o for o in s.objects if "running coil" in o.name]
A = np.linspace(-10.0, 10.0, 4001)
BOL = np.full_like(A, 12.0)
for P in (THREE, FOUR):
    for (a, za), (b, zb) in zip(P, P[1:]):
        slope = (zb - za) / (b - a)
        keep = (A >= a - 0.08) & (A <= b + 0.08)
        BOL[keep] = np.minimum(BOL[keep], za + slope * (A[keep] - a) - R * math.hypot(1, slope))
for a, z in TIES:
    keep = np.abs(A - a) < T
    BOL[keep] = np.minimum(BOL[keep], z - np.sqrt(np.maximum(0, T * T - (A[keep] - a) ** 2)))
worst = {}


def minimum(which, val, f, name):
    if which not in worst or val < worst[which][0]:
        worst[which] = [round(float(val), 5), f, name]


def check(which, pts, name):
    x, y, z = pts.T
    under = (abs(y) < 4.41) & (abs(x) < 9.61)
    if np.any(under):
        a = np.rint((x[under] + 10) * 200).astype(np.int32)
        gap = np.min(BOL[a] - z[under])
        minimum(which, gap, f, name)
    near = (abs(y) < 6.54) & (z < 1.00)
    if np.any(near):
        minimum("quay", 8.44 - np.abs(x[near]).max(), f, name)


def verts(o):
    mesh = o.data
    pts = np.empty((len(mesh.vertices), 3), np.float32)
    mesh.vertices.foreach_get("co", pts.reshape(-1))
    return pts


fixed = [(o, verts(o)) for o in [*heads, *sweeps, hull, rod, *meshes(spar)]]


def apply(o, v):
    m = np.asarray(o.matrix_world, dtype=np.float32)
    return v @ m[:3, :3].T + m[:3, 3]


def tool(x):
    return (
        "mast"
        if x.parent == spar
        else "pole"
        if x is rod
        else "head"
        if "面 · " in x.name
        else "hull"
    )


print("Sampling evaluated scene, stride", every, flush=True)
along = []
focus = []
for f in range(21 * FPS + 1, 62 * FPS + 1, every):
    t = seconds(f)
    s.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    for o, v in fixed:
        check(tool(o), apply(o, v), o.name)
    if 31 < t < 59:
        for arm in arms:
            ob = arm.evaluated_get(dg)
            check("hands", apply(ob, verts(ob)), arm.parent.name)
    top = rod.matrix_world @ V((0, 0, float(rod["length"])))
    if 27.5 <= t <= 31.35:
        d = (top - V(SOCKET)).length
        along.append(d)
    if 27 < t < 45:
        for rope in ropes:
            ob = rope.evaluated_get(dg)
            v = verts(ob)
            inv = np.array(root.matrix_world.inverted())
            loc = v @ inv[:3, :3].T + inv[:3, 3]
            # Upper bound of the boat envelope. Report only samples that
            # approach deck height, in order to check the hanging ends.
            near = (abs(loc[:, 1]) < 7.81) & (loc[:, 2] < 1.62)
            if np.any(near):
                minimum("rope_centerline_x", np.abs(loc[near, 0]).min(), f, ob.name)
    if f % (FPS * 5) == 1:
        print("checked", f, flush=True)
print(worst, flush=True)
info = {
    "frame_range": [21 * FPS + 1, 62 * FPS],
    "stride": every,
    "clearance_m": worst,
    "pole_target_residual_max_m": max(along, default=None),
    "arch": dict(four=FOUR, three=THREE, ties=TIES),
}
target.write_text(json.dumps(info, indent=2, ensure_ascii=False) + "\n")
