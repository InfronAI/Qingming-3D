"""Batch rebuild. Avoid context-dependent operators when composing geometry."""

import bpy, os, sys, time
from pathlib import Path
import json

t0 = time.monotonic()
sys.path.insert(0, str(Path(__file__).resolve().parent))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
from form import *
import silk, lens, river, arch, junk

S.name = "汴河   •   " + CONF["title"]
S.unit_settings.system = "METRIC"
S.render.resolution_x = WIDTH
S.render.resolution_y = HEIGHT
S.render.resolution_percentage = 100
S.render.fps = FPS
S.frame_start = 1
S.frame_end = LAST
S.render.image_settings.file_format = "PNG"
S.render.image_settings.color_mode = "RGB"
S.render.image_settings.compression = 22
S.render.engine = "CYCLES"
S.cycles.samples = CONF["samples"]
S.cycles.max_bounces = 3
S.cycles.diffuse_bounces = 2
S.cycles.glossy_bounces = 2
S.cycles.use_denoising = True
S.cycles.use_adaptive_sampling = False
S.render.use_motion_blur = False
S.render.motion_blur_shutter = CONF["shutter"]
S.render.use_persistent_data = False
S.view_settings.look = "AgX - Medium High Contrast"
S["title"] = CONF["title"]
S["version"] = EDITION["id"]
S["scene_key"] = os.environ.get("FILM_SCENE_KEY", "preview")
S["motion"] = "Z up, flow +Y. 1 Blender unit = 1 m. Marker cuts. No drivers or external scripts."
S["note"] = "依据长卷桥市的三维演绎。结构尺度与行动时序含推算。"
S.render.filepath = "//../work/individual/"
(ROOT / "work").mkdir(exist_ok=True)
S["sources"] = "S01 S02 S04 S05 · R01 R04 R07 R10 · V01 V04 V09"


def status(name):
    print(name, round(time.monotonic() - t0, 2), "s", len(S.objects), "objects", flush=True)


silk.light()
water = river.shoreline() if TYPE != "fit" else None
arch.structure()
status("Banks & bridge")
boat = junk.ship()
if TYPE in ("world", "town", "shore", "street", "current", "park", "crowd"):
    import town

    town.streets()
    status("Shops")
    import bazaar

    vendors = bazaar.market()
    status("Market")
    import quay

    quay.build()
    status("Quays")
    import spring

    spring.build()
    status("Willows")
    import swallows

    swallows.build()
    import fleet

    fleet_roots = fleet.build()
    import outskirts

    outskirts.build()
    status("Fleet")
if TYPE in ("world", "shore"):
    import tow

    tow.build()
    status("Tow")
if TYPE in ("world", "street", "crowd"):
    import traffic

    traffic.traders(vendors)
    traffic.bridge(heroes_only=TYPE == "crowd")
    status("Traders and passers-by")
    import caravan

    caravan.passage()
    status("Pack animal")
    import banks

    banks.margins()
    status("Shore")
if not ROUGH and TYPE not in ("town", "shore", "park", "crowd"):
    import deck, figure

    deck.build(boat)
    if water:
        import wake

        wake.build(water, boat)
        status("Wake")
    if TYPE != "ship":
        import watch

        watch.onlookers()
        status("Rail crowd")
    (ROOT / "work/actors.json").write_text(json.dumps(figure.STATS, ensure_ascii=False, indent=1))
status("Vessels")
lens.cameras()
S.frame_set(1)
saves = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
saves.parent.mkdir(exist_ok=True, parents=True)
for window in bpy.data.screens:
    for area in window.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.region_3d.view_perspective = "CAMERA"
            area.spaces.active.overlay.show_overlays = False
            area.spaces.active.shading.color_type = "MATERIAL"
            area.spaces.active.clip_end = 410
            area.spaces.active.clip_start = 0.03
status("Built")
print("vertices", sum(len(m.vertices) for m in bpy.data.meshes), flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(saves), compress=True)
status(f"Wrote {saves.name}")
meta = dict(
    scene=S.name,
    version=EDITION["id"],
    stage=TYPE,
    scene_key=S["scene_key"],
    blender=bpy.app.version_string,
    objects=len(S.objects),
    meshes=len(bpy.data.meshes),
    vertices=sum(len(m.vertices) for m in bpy.data.meshes),
    faces=sum(len(m.polygons) for m in bpy.data.meshes),
    actors=sum(1 for o in S.objects if o.get("person")),
    cameras=len(bpy.data.cameras),
    frames=LAST,
    timing=dict(CUTS),
    materials=len(bpy.data.materials),
    shape_keys=len(bpy.data.shape_keys),
    external=sorted(bpy.utils.blend_paths(absolute=True, packed=False)),
)
(ROOT / "work" / (saves.stem + ".json")).write_text(
    json.dumps(meta, indent=2, ensure_ascii=False) + "\n"
)
