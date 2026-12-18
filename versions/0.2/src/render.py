"""Background renderer for the baked, cross-platform Blender scene."""

import time, hashlib, json, struct
import bpy, sys, os
from pathlib import Path

args = sys.argv[sys.argv.index("--") + 1 :]
folder, height, samples, engine, *frames = args
height = int(height)
samples = int(samples)
dest = Path(folder).resolve()
dest.mkdir(parents=True, exist_ok=True)
s = bpy.context.scene
expected = os.getenv("FILM_SCENE_KEY")
if expected and s.get("scene_key") != expected:
    raise RuntimeError("Scene key mismatch, rebuild the scene.")
depth = 16 if height >= 960 and engine == "cycles" else 8
s.render.image_settings.color_depth = str(depth)
s.render.image_settings.compression = 28


def checksum(p):
    data = p.read_bytes()
    if (
        data[:8] != b"\x89PNG\r\n\x1a\n"
        or data[-8:-4] != b"IEND"
        or struct.unpack(">IIB", data[16:25]) != (height * 2, height, depth)
    ):
        raise ValueError(f"Wrong format or incomplete frame {p}")
    return hashlib.sha256(data).hexdigest()


def manifest(f):
    return dest / "ledger" / f"{f:04d}.json"


(dest / "ledger").mkdir(exist_ok=True)
s.render.resolution_x = height * 2
s.render.resolution_y = height
s.render.resolution_percentage = 100
s.render.use_motion_blur = height >= 960
s.render.use_persistent_data = False
if engine == "cycles":
    device = os.environ.get("DEVICE", "METAL" if sys.platform == "darwin" else "CPU")
    s.render.engine = "CYCLES"
    s.cycles.samples = samples
    if device != "CPU":
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = device
        devs = prefs.get_devices_for_type(device)
        if not any(d.type == device for d in devs):
            raise ValueError(device)
        for d in devs:
            d.use = d.type == device
        s.cycles.device = "GPU"
    else:
        s.cycles.device = "CPU"
elif engine == "draft":
    s.render.engine = "BLENDER_WORKBENCH"
    s.use_nodes = False
    s.display.shading.color_type = "MATERIAL"
    s.display.shading.show_shadows = True
    s.display.shading.show_cavity = True
    s.display.render_aa = "FXAA"
    s.render.film_transparent = False
    s.world.color = (0.72, 0.72, 0.72)
elif engine == "eevee":
    s.render.engine = "BLENDER_EEVEE_NEXT"
    s.eevee.taa_render_samples = samples
    s.eevee.use_raytracing = True
    s.render.film_transparent = False
    s.use_nodes = False
else:
    raise ValueError(engine)
cams = sorted((m.frame, m.camera) for m in s.timeline_markers if m.camera)
for spec in frames or [f"1-{s.frame_end}"]:
    f0, *end = spec.split("-")
    lo = int(f0)
    hi = int(end[0]) if end else lo
    if lo < 1 or hi > s.frame_end or lo > hi:
        raise ValueError(spec)
    for f in range(lo, hi + 1):
        target = dest / f"{f:04}.png"
        if target.exists() and os.environ.get("FORCE") != "1":
            try:
                saved = json.loads(manifest(f).read_text())
                if (
                    saved["sha256"] == checksum(target)
                    and saved["samples"] == samples
                    and saved["scene_key"] == s.get("scene_key")
                    and saved["engine"] == engine
                ):
                    continue
            except (OSError, ValueError, KeyError, struct.error):
                pass
        start = time.monotonic()
        s.frame_set(f)
        if cams:
            active = next(c for first, c in reversed(cams) if first <= f)
            if s.camera != active:
                raise RuntimeError(f"camera cut {s.camera.name} != {active.name} at {f}")
        tmp = target.with_suffix(".part.png")
        s.render.filepath = str(tmp)
        outcome = bpy.ops.render.render(write_still=True)
        if "FINISHED" not in outcome or not tmp.exists():
            raise RuntimeError(f"Rendering interrupted at frame {f}. Rerun to resume.")
        row = dict(
            frame=f,
            camera=s.camera.name,
            scene_key=s.get("scene_key"),
            height=height,
            depth=depth,
            samples=samples,
            engine=engine,
            device=s.cycles.device,
            seconds=round(time.monotonic() - start, 3),
            sha256=checksum(tmp),
        )
        note = manifest(f).with_suffix(".partial")
        note.write_text(json.dumps(row, ensure_ascii=False) + "\n")
        tmp.replace(target)
        note.replace(manifest(f))
        print("FRAME", f, s.camera.name, round(time.monotonic() - start, 3), flush=True)
