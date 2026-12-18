import bpy, sys, os, time, json
from pathlib import Path

s = bpy.context.scene
args = sys.argv[sys.argv.index("--") + 1 :]
folder, height, engine, samples, *frames = args
s.render.resolution_x = int(height) * 16 // 9
s.render.resolution_y = int(height)
s.render.engine = engine
s.render.use_motion_blur = int(height) >= 1080
s.render.motion_blur_shutter = 0.32
if engine == "CYCLES":
    s.cycles.samples = int(samples)
    prefs = bpy.context.preferences.addons["cycles"].preferences
    device = os.environ.get("DEVICE", json.loads(Path("config.json").read_text())["device"])
    if device != "CPU":
        prefs.compute_device_type = device
        devices = prefs.get_devices_for_type(device)
        assert any(d.type == device for d in devices)
        for d in devices:
            d.use = d.type == device
        s.cycles.device = "GPU"
    else:
        s.cycles.device = "CPU"
elif engine == "BLENDER_WORKBENCH":
    s.use_nodes = False
    s.display.shading.color_type = "MATERIAL"
    s.display.shading.show_shadows = True
    s.display.shading.show_cavity = True
    s.display.render_aa = "FXAA"
    for o in s.objects:
        if o.name.startswith("Vapour"):
            o.hide_render = True
elif engine == "BLENDER_EEVEE_NEXT":
    s.eevee.taa_render_samples = int(samples)
out = Path(folder).resolve()
out.mkdir(parents=True, exist_ok=True)
for spec in frames or ["1-" + str(s.frame_end)]:
    bounds = list(map(int, spec.split("-")))
    for f in range(bounds[0], bounds[-1] + 1):
        dest = out / f"frame_{f:04}.png"
        if dest.exists():
            continue
        s.frame_set(f)
        tmp = dest.with_suffix(".part.png")
        s.render.filepath = str(tmp)
        start = time.monotonic()
        bpy.ops.render.render(write_still=True)
        tmp.replace(dest)
        print("FRAME", f, round(time.monotonic() - start, 3), flush=True)
