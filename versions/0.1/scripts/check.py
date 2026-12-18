"""Verify evaluated, world-space animation in an open Blender project."""

import bpy, math, json, hashlib, sys
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from pathlib import Path

s = bpy.context.scene


def at(f):
    s.frame_set(f)
    return bpy.context.evaluated_depsgraph_get()


def xyz(o):
    return o.matrix_world.translation.copy()


def near(a, b):
    return (a - b).length


def bounds(o):
    return [tuple(round(v, 7) for row in o.matrix_world for v in row)]


def digest(f):
    at(f)
    data = [bounds(o) for o in s.objects]
    return hashlib.sha256(json.dumps(data).encode()).hexdigest()


def repeat():
    f = round(0.83 * s.frame_end)
    a = digest(f)
    for k in range(max(1, f - 24), f):
        at(k)
    assert a == digest(f)
    return [f, a]


def verify_city():
    prev = None
    roots = [o for o in s.objects if o.name.startswith("pedestrian_")]
    assert len(roots) == 39
    assert len([o for o in s.objects if o.name.startswith("Sampan")]) == 3
    assert len([o for o in s.objects if o.name.startswith("Shop")]) == 10
    walkers = [o for o in roots if o["mps"]]
    max_d = 0
    gap = 1e3
    clearance = 1e3
    steps = []
    shoes = {
        o: sorted((k for k in o.children if k.name.startswith("Shoe")), key=lambda k: k.name)
        for o in walkers
    }
    old = {}
    for f in range(1, s.frame_end + 1):
        dg = at(f)
        p = xyz(s.camera)
        if f > 1:
            steps.append(near(prev, p))
        prev = p
        if abs(p.y) < 3.5:
            clearance = min(clearance, 6.65 - 5 * (p.x / 14) ** 2 - 1.3 - p.z)
        for i, a in enumerate(roots):
            for b in roots[:i]:
                gap = min(gap, near(xyz(a), xyz(b)))
        for o in walkers:
            for j, k in enumerate(shoes[o]):
                phase = ((f - 1) / 24 / o["period"] + o["phase"] + 0.5 * j) % 1
                if f > 1 and 1 / 24 / o["period"] < phase < 0.5:
                    max_d = max(max_d, near(old[k], xyz(k)))
                old[k] = xyz(k)
    return dict(
        walkers=len(walkers),
        actors=len(roots),
        root_min_m=gap,
        foot_drift_m=max_d,
        bridge_clearance_m=clearance,
        max_camera_step_m=max(steps),
        max_delta_m=max(abs(a - b) for a, b in zip(steps, steps[1:])),
    )


def verify_coin():
    prev = old = None
    cash, give, take = (s.objects[k] for k in ["Cash", "Giver", "Receiver"])
    assert len(cash.children) == 4 and all(len(o.data.vertices) > 0 for o in cash.children)
    distances = {}
    speed = []
    spin = []
    for f in range(1, 73):
        dg = at(f)
        p = xyz(cash)
        q = cash.matrix_world.to_quaternion()
        if f <= 40:
            assert near(p, xyz(give)) < 1e-6
        if f >= 43:
            assert near(p, xyz(take) + V((0, 0, 0.00095))) < 1e-6
        if f > 1:
            speed.append(near(p, prev))
            spin.append(old.rotation_difference(q).angle)
        prev = p
        old = q
        if f in (39, 40, 41, 42, 43, 44, 52, 68):
            vals = []
            for name, parent in [("Pinching hand", give), ("Open palm", take)]:
                ob = s.objects[name]
                bvh = BVHTree.FromObject(ob, dg)
                gaps = []
                for v in cash.data.vertices:
                    point = ob.matrix_world.inverted() @ cash.matrix_world @ v.co
                    hit, n, _, d = bvh.find_nearest(point)
                    gaps.append(1000 * math.copysign(d, (point - hit).dot(n)))
                vals.append(round(min(gaps), 4))
            distances[f] = vals
    return dict(closest_mm=distances, max_step_m=max(speed), max_angle_rad=max(spin))


result = {"shot": s.name, "repeat": repeat()}
if s.name == "city":
    result.update(verify_city())
if s.name == "coin":
    result.update(verify_coin())
print("CHECK", json.dumps(result))
Path("review", s.name + "-check.json").write_text(json.dumps(result, indent=2))
