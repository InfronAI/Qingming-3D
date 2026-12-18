"""An alternate five-second water-level camera, based on the saved opening shot."""

import bpy
import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from core import S, V, ROOT, key, ease, mix, pi, cos, sin, fps

assert S.name == "creek" and S.frame_end == 120
S.name = "ducks"
S["source_scene"] = "creek"
S["build_command"] = "./build ducks"
S.render.filepath = "//renders/ducks/frame_"
S.cycles.samples = 48
old = S.camera
old.name = "Original camera · creek"
group = bpy.data.collections.new("11 · Water study")
S.collection.children.link(group)


def link(name, data=None):
    o = bpy.data.objects.new(name, data)
    group.objects.link(o)
    return o


def track():
    focus = link("Shift focus between heads")
    focus.empty_display_size = 0.047
    lens = bpy.data.cameras.new("Water level · 41 mm")
    lens.lens = 41
    lens.clip_start = 0.015
    lens.clip_end = 500
    lens.dof.use_dof = True
    lens.dof.focus_object = focus
    lens.dof.aperture_fstop = 3.85
    lens.dof.aperture_blades = 8
    camera = link("Water level", lens)
    S.camera = camera
    for f in range(-2, 125):
        t = f / fps
        u = (f - 1) / (S.frame_end - 1)
        ride = sin(u * pi)
        az = 0.37 - 0.536 * ease(u)
        distance = 2.828 - 0.588 * ride - 0.109 * ease(u)
        x, y = 2.47 - 0.542 * t, -5.32 + 0.207 * t
        # Follow the mean track, never the individual oscillating heads.
        # Give the hen's tail room to turn while the second ring opens.
        follow = ease((f - 43) / 32) * (1 - ease((f - 85) / 31))
        framing = 0.424 + 0.05 * sin(2 * pi * u) + 0.149 * follow
        target = V((x + framing, y - 0.28, 0.147 + 0.023 * cos(2 * pi * u)))
        p = target + V((-distance * sin(az), -distance * cos(az), 0.346 + 0.242 * ride))
        rot = (target - p).to_track_quat("-Z", "Y").to_euler()
        if f > -2:
            rot.make_compatible(camera.rotation_euler)
        key(camera, f, location=p, rotation_euler=rot)
        shift = ease((f - 43) / 19) - 0.51 * ease((f - 86) / 31)
        eye = (x - 0.184 + 0.918 * shift, y + 0.064 - 0.54 * shift, 0.183)
        key(focus, f, location=eye)
    for marker in list(S.timeline_markers):
        S.timeline_markers.remove(marker)
    for label, f in [("Drake dips", 37), ("Drake lifts", 43), ("Hen dips", 66), ("Hen lifts", 71)]:
        S.timeline_markers.new(label, frame=f)


track()
import water_study

water_study.build()
for part in list(S.collection.objects):
    group.objects.link(part)
    S.collection.objects.unlink(part)
for bead in [o for o in group.objects if o.name.startswith("Drip · bead")]:
    S.timeline_markers.new("Droplet · " + bead["bird"], frame=round(bead["impact"]))
S.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "ducks.blend"))
