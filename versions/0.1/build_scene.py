import sys, os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "scripts"))
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
from core import *
from camera import camera, light

shot = sys.argv[sys.argv.index("--") + 1]
random.seed(C["seed"])
S.name = shot
S.unit_settings.system = "METRIC"
S.render.resolution_x = 1920
S.render.resolution_y = 1080
S.render.resolution_percentage = 100
S.render.fps = fps
S.frame_end = 240
S.render.image_settings.file_format = "PNG"
S.render.image_settings.color_mode = "RGB"
S.render.image_settings.compression = 15
S.render.filepath = "//renders/" + shot + "/frame_"
S.render.engine = "CYCLES"
S.cycles.samples = C["samples_detail"] if shot in C["detail_shots"] else C["samples"]
S.render.use_motion_blur = True
S.render.motion_blur_shutter = 0.32
S.cycles.max_bounces = 3
S.cycles.use_denoising = True
S.render.use_persistent_data = True
S.view_settings.look = "AgX - Medium High Contrast"
light()
if shot == "gray":
    import gray

    gray.build()
    camera(C["bridge_path"])
    S.render.engine = "BLENDER_WORKBENCH"
    S.render.use_motion_blur = False
    S.display.shading.color_type = "SINGLE"
    S.display.shading.show_shadows = True
    S.display.shading.show_cavity = True
    S.display.render_aa = "FXAA"
    S.render.resolution_x = 1280
    S.render.resolution_y = 720
else:
    import scenes

    scenes.build(shot)
from organize import organize

organize()
S.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / (shot + ".blend")))
