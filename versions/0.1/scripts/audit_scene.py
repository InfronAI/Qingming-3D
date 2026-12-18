"""Inspect shot properties, camera trajectory, world-space contacts and random access."""

from pathlib import Path
import bpy, json, sys, math, hashlib
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view

s = bpy.context.scene
timeline = {k: d * 24 for k, d, _ in json.loads(Path("timeline.json").read_text())}
timeline["ducks"] = timeline["creek"]
timeline["slowcoin"] = timeline["coin"]
assert s.frame_start == 1 and s.frame_end == timeline[s.name]
assert s.render.fps == 24 and s.render.fps_base == 1
assert s.unit_settings.system == "METRIC" and s["random_seed"] == 87177
assert s.camera and s.camera.animation_data
assert not any(im.source == "FILE" and not im.packed_file for im in bpy.data.images)
focus = s.camera.data.dof.focus_object
names = [o.name for o in s.objects]


def read_frame(f):
    s.frame_set(f)
    vectors = [list(o.matrix_world.to_translation()) for o in s.objects]
    orientations = [list(o.matrix_world.to_quaternion()) for o in s.objects]
    keys = [b.value for k in bpy.data.shape_keys for b in k.key_blocks]
    return hashlib.sha256(json.dumps([vectors, orientations, keys]).encode()).hexdigest()


probe = min(200, s.frame_end - 3)
direct = read_frame(probe)
path = []
visible = []
dist = []
clear = []
touch = []
for f in range(1, s.frame_end + 1):
    s.frame_set(f)
    pos = s.camera.matrix_world.translation.copy()
    path.append(pos)
    if f == probe:
        assert direct == read_frame(probe)
    if focus:
        uv = world_to_camera_view(s, s.camera, focus.matrix_world.translation)
        visible.append((uv.x, uv.y, uv.z))
        dist.append((pos - focus.matrix_world.translation).length)
    if s.name in ["cups", "toast"]:
        vessels = [o for o in s.objects if o.name.startswith("Celadon cup") and o.parent]
        assert len(vessels) == 2
        a, b = [o.matrix_world.translation for o in vessels]
        touch.append((a - b).length - 2 * 0.0804 * 0.56)
    if s.name in ["city", "gate", "street", "market", "return", "creek", "shop", "ducks"]:
        dg = bpy.context.evaluated_depsgraph_get()
        # Short rays detect near-plane or lens collisions. Rays do not certify every silhouette.
        for dx, dy in ((0, 0), (-0.5, -0.256), (0.5, -0.256), (-0.5, 0.256), (0.5, 0.256)):
            ray = s.camera.matrix_world.to_3x3() @ V((dx, dy, -1))
            hit, p, _, _, o, _ = s.ray_cast(dg, pos, ray, distance=0.85)
            if hit:
                clear.append(((p - pos).length, o.name, f))
d = [(a - b).length for a, b in zip(path, path[1:])]
assert all(math.isfinite(x) for x in d)
result = {
    "name": s.name,
    "fps": 24,
    "frames": len(path),
    "objects": len(s.objects),
    "meshes": len(bpy.data.meshes),
    "active_collections": len(s.collection.children),
    "peak_meter_per_frame": max(d),
    "near_hits": len(clear),
    "nearest": min(clear) if clear else None,
    "direct_probe": probe,
    "evaluated_hash": direct,
}
if visible:
    result["focus"] = focus.name
    result["out_of_frame"] = [
        i + 1 for i, (x, y, z) in enumerate(visible) if not (0 < x < 1 and 0 < y < 1 and z > 0)
    ]
if touch:
    result["rim_gap_mm"] = min(touch) * 1000
    result["closest"] = touch.index(min(touch)) + 1
    if s.name == "cups":
        assert abs(min(touch)) < 0.0001 and result["closest"] == 33
print("AUDIT", json.dumps(result), flush=True)
Path("review", s.name + "-audit.json").write_text(json.dumps(result, indent=2))
