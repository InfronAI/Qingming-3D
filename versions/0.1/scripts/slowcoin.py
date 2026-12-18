"""Open the finished payment scene and retime geometry for a 105 mm insert.

The 288 fps take spans 1/4 second. Preserve the original animation (including
its exact release tangent and collision impulse) by affinely transforming all
Bezier points and both handles. Both takes land on local frame 43 at 24 fps.
"""

import bpy
from pathlib import Path
from mathutils import Matrix, Vector as V

s = bpy.context.scene
assert s.name == "coin" and s.frame_end == 72
s.name = "slowcoin"
s["source_scene"] = "coin"
s["build_command"] = "./build slowcoin"
s["source_rate"] = 288
s["source_impact"] = 43
s["slow_motion_factor"] = 12
s["source_release"] = s.objects["Giver"]["release_frame"]
s.render.filepath = "//renders/slowcoin/frame_"
s.cycles.samples = 64


def k(t):
    return 43.0 + (t - 43.0) * 12.0


# Convert handles to free handles before editing any coordinates. Automatic
# recalculation at one key would also change its neighbouring slow-motion pose.
for a in bpy.data.actions:
    for fc in a.fcurves:
        pts = [
            tuple(q.copy() for q in (p.co, p.handle_left, p.handle_right))
            for p in fc.keyframe_points
        ]
        for p, (base, left, right) in zip(fc.keyframe_points, pts):
            p.handle_left_type = "FREE"
            p.handle_right_type = "FREE"
            p.co = (k(base.x), base.y)
            p.handle_left = (k(left.x), left.y)
            p.handle_right = (k(right.x), right.y)
        fc.update()

s.timeline_markers.clear()
release = k(float(s["source_release"]))
s.objects["Giver"]["release_frame"] = release
for f, label in [
    (1, "指间"),
    (round(release), "离手"),
    (30, "腾空"),
    (43, "落掌"),
    (52, "缓冲"),
    (71, "回升"),
]:
    s.timeline_markers.new(label, frame=f)
old = s.camera
old.name = "同步原机位 · 46 mm"
group = bpy.data.collections.new("11 · Slow motion")
s.collection.children.link(group)
lens = bpy.data.cameras.new("Payment · 105 mm")
lens.lens = 105
lens.dof.use_dof = True
lens.dof.aperture_fstop = 25
lens.dof.aperture_blades = 9
lens.dof.focus_object = s.objects["Cash"]
lens.clip_start = 0.003
lens.clip_end = 300
o = bpy.data.objects.new("钱文 · 288 帧", lens)
group.objects.link(o)
s.camera = o
for f in range(-2, 76):
    u = (f - 1) / 71
    p = V((0.099 + u * 0.009, -0.191 + u * 0.003, 0.402 - u * 0.002))
    center = V((0, 0, 0.121 - 0.003 * u))
    o.location = p
    # Project table X into the film plane so the inscription stays upright.
    d = (p - center).normalized()
    y = d.cross(V((1, 0, 0))).normalized()
    x = y.cross(d).normalized()
    o.rotation_euler = Matrix((x, y, d)).transposed().to_euler()
    o.keyframe_insert("location", frame=f)
    o.keyframe_insert("rotation_euler", frame=f)
s.frame_set(30)
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        area.spaces.active.camera = o
bpy.ops.wm.save_as_mainfile(filepath=str(Path("slowcoin.blend").resolve()))
