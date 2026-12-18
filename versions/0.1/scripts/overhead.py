"""Render an orthographic model view in memory. No edits are written to city.blend."""

from pathlib import Path
import bpy
import json
import os

scene = bpy.context.scene
assert scene.name == "city"
root = Path.cwd()
scene.frame_set(120)
cam = bpy.data.cameras.new("Site plan")
camera = bpy.data.objects.new("Site plan", cam)
scene.collection.objects.link(camera)
camera.location = (0, 0, 86)
cam.type = "ORTHO"
cam.ortho_scale = 84.0
cam.sensor_fit = "VERTICAL"
cam.clip_start = 0.1
cam.clip_end = 200
scene.camera = camera
scene.use_nodes = False
scene.render.film_transparent = False
scene.render.resolution_x = 1536
scene.render.resolution_y = 2304
scene.render.resolution_percentage = 100
scene.render.use_motion_blur = False
scene.render.engine = "CYCLES"
scene.cycles.samples = 32
device = os.environ.get("DEVICE", json.loads(Path("config.json").read_text())["device"])
if device != "CPU":
    pref = bpy.context.preferences.addons["cycles"].preferences
    pref.compute_device_type = device
    cards = pref.get_devices_for_type(device)
    assert any(d.type == device for d in cards)
    for d in cards:
        d.use = d.type == device
    scene.cycles.device = "GPU"
else:
    scene.cycles.device = "CPU"
corners = cam.view_frame(scene=scene)
assert abs(max(c.x for c in corners) - 28) < 1e-5
assert abs(max(c.y for c in corners) - 42) < 1e-5
out = Path("renders/guide")
out.mkdir(parents=True, exist_ok=True)
tmp = out / "overhead.partial.png"
scene.render.filepath = str(tmp.absolute())
bpy.ops.render.render(write_still=True)
tmp.replace(out / "overhead.png")
print("Verified orthographic bounds. X [-28,28] Y [-42,42]")
