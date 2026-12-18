"""Compare a 288 fps insert with the source payment, including sampled hand meshes."""

from pathlib import Path
import json, math
from itertools import product

import bpy
from mathutils import Vector
import numpy as np

poses = {i / 2 for i in range(2, 145)}
shutter = {i + dt for i in range(1, 73) for dt in (-0.16, 0.16)}
vertices = {1, 14.5, 15, 26, 37.5, 42, 43, 44, 52, 72}


def load(name):
    bpy.ops.wm.open_mainfile(filepath=str(Path(name + ".blend").resolve()))
    scene = bpy.context.scene
    assert scene.name == name and scene.frame_end == 72
    return scene


def sample(s, t):
    s.frame_set(math.floor(t), subframe=t - math.floor(t))
    coords = np.stack([np.array(s.objects[key].matrix_world) for key in subjects])
    shapes = [k.value for name in deformers for k in s.objects[name].data.shape_keys.key_blocks]
    return coords, np.array(shapes)


def mesh(s):
    graph = bpy.context.evaluated_depsgraph_get()
    points = []
    for name in deformers:
        o = s.objects[name].evaluated_get(graph)
        a = np.empty(3 * len(o.data.vertices), np.float32)
        o.data.vertices.foreach_get("co", a)
        points.append(a.reshape(-1, 3))
    return np.concatenate(points)


def frame_check(s, t):
    graph = bpy.context.evaluated_depsgraph_get()
    cash = s.objects["Cash"]
    camera = s.camera
    origin = camera.matrix_world.translation
    proj = (
        camera.calc_matrix_camera(graph, x=1920, y=1080)
        @ camera.matrix_world.inverted()
        @ cash.matrix_world
    )
    bound = np.array([list(q) + [1] for q in cash.bound_box]) @ np.array(proj).T
    assert np.min(bound[:, 3]) > 0
    edge = (1 - np.max(np.abs(bound[:, :2] / bound[:, 3:]))) * 0.5
    assert {o.name for o in cash.children} == set("宋元通寶")
    if int(t) == t:
        # The four raised characters have a central witness and four outer
        # witnesses. Stop at their front plane. Look for foreground occlusion.
        for letter in cash.children:
            for dx, dy in [(0, 0), *product((-0.0025, 0.0025), repeat=2)]:
                aim = cash.matrix_world @ (letter.location + Vector((dx, dy, 0.00065)))
                ray = aim - origin
                hit, _, _, _, obj, _ = s.ray_cast(
                    graph, origin, ray.normalized(), distance=ray.length
                )
                if hit and not (obj == cash or obj.parent == cash):
                    occlusions.append((t, letter.name, obj.name))
    return float(edge)


s = load("coin")
subjects = sorted(o.name for o in s.objects if o.type != "CAMERA")
deformers = sorted(o.name for o in s.objects if o.type == "MESH" and o.data.shape_keys)
actual_release = float(s.objects["Giver"]["release_frame"])
release = 43 + (actual_release - 43) * 12
times = sorted(poses | shutter | {release})
reference = {}
local = {}
for t in times:
    reference[t] = sample(s, 43 + (t - 43) / 12)
    if t in vertices:
        local[t] = mesh(s)

s = load("slowcoin")
markers = {m.name: m.frame for m in s.timeline_markers}
bookmarks = json.loads(Path("assets/moments.json").read_text())["slowcoin"]
assert [f for f, _ in bookmarks] == sorted(markers.values())
assert s["source_scene"] == "coin" and s["source_rate"] == 288 and s["slow_motion_factor"] == 12
assert s.camera.data.dof.focus_object == s.objects["Cash"] and s.camera.data.lens == 105
assert abs(s.objects["Giver"]["release_frame"] - release) < 1e-6
world = []
shapes = []
local_deltas = []
visible = []
occlusions = []
free = []
following = []
for t in times:
    xyz, w = sample(s, t)
    original, weights = reference[t]
    world.append((float(np.abs(xyz - original).max()), t))
    shapes.append((float(np.abs(w - weights).max()), t))
    if t in vertices:
        delta = mesh(s) - local.pop(t)
        local_deltas.append((float(np.linalg.norm(delta, axis=1).max()) * 1000, t))
    if t in poses:
        visible.append((frame_check(s, t), t))
    pos = s.objects["Cash"].matrix_world.translation
    if release <= t <= 43:
        z = 0.144 - 4.905 * ((t - release) / 288) ** 2
        free.append((1000 * abs(pos.z - z), t))
    if t >= 43:
        p = s.objects["Receiver"].matrix_world @ Vector((0, 0, 0.00095))
        following.append((1000 * (pos - p).length, t))
result = dict(
    poses=len(times),
    source_frames=[39.5, 43 + (72 - 43) / 12],
    speed=1 / 12,
    source_rate=288,
    release=release,
    landing=43,
    air_ms=(43 - release) / 288 * 1000,
    first_free_frame=math.ceil(release),
    objects=len(subjects),
    shape_meshes=deformers,
    mesh_samples=sorted(vertices),
    vertices_per_sample=len(delta),
    max_local_difference_mm=max(local_deltas),
    max_transform_error=max(world),
    max_weight_error=max(shapes),
    max_ballistic_error_mm=max(free),
    max_parent_error_mm=max(following),
    minimum_frame_margin=min(visible),
    visibility_rays=72 * 20,
    obstructions=occlusions,
)
print("COIN MACRO", str(result)[:1410], flush=True)
assert max(world)[0] < 0.00001 and max(shapes)[0] < 0.00005
assert max(local_deltas)[0] < 0.002 and max(free + following)[0] < 0.001
assert min(visible)[0] > 0.04 and not occlusions
Path("review/slowcoin-detail.json").write_text(json.dumps(result, indent=2, ensure_ascii=False))
