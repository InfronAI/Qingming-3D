"""Build a non-destructive VSE edit referencing PNG sequences and three WAV stems."""

import bpy, json, sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
profile = sys.argv[-1]
assert profile in ("edit", "draft", "proxy", "final")
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.name = "汴水一日"
size = {"final": (1920, 1080), "proxy": (1280, 720)}.get(profile, (640, 360))
s.render.resolution_x, s.render.resolution_y = size
s.render.fps = 24
s.render.resolution_percentage = 100
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_mode = "RGB"
s.render.dither_intensity = 0
s.render.ffmpeg.audio_mixrate = 48000
s.render.ffmpeg.audio_channels = "STEREO"
s["profile"] = profile
s["film"] = "汴水一日"
s.render.filepath = "//renders/master/"
s.view_settings.view_transform = "Standard"
s.frame_end = 1440
ed = s.sequence_editor_create()
strips = ed.strips if hasattr(ed, "strips") else ed.sequences
# Name the actual editor channels. Colour groups mirror the settings in the cut.
channel_names = ("画面", "环境", "动作", "配乐")
for index, label in enumerate(channel_names, 1):
    ed.channels[index].name = label
colors = dict.fromkeys(("creek", "city", "return"), "COLOR_06")
colors.update(dict.fromkeys(("market", "shop", "gate", "street"), "COLOR_04"))
colors.update(dict.fromkeys(("fruit", "flour", "steam", "soup"), "COLOR_03"))
colors.update(coin="COLOR_01", toast="COLOR_07", cups="COLOR_07")
poster = json.loads((root / "assets/stills.json").read_text())["city"]
at = 1
for shot, d, title in json.loads((root / "timeline.json").read_text()):
    folder = root / "renders" / profile / shot
    if profile == "proxy":
        file = folder.with_suffix(".mp4")
        assert file.is_file(), shot
        clip = strips.new_movie(title, str(file), 1, at)
        assert clip.frame_duration == d * 24, (shot, clip.frame_duration)
    else:
        files = [folder / f"frame_{i:04}.png" for i in range(1, d * 24 + 1)]
        assert all(f.is_file() for f in files), shot
        clip = strips.new_image(title, str(files[0]), 1, at)
        for f in files[1:]:
            clip.elements.append(f.name)
    clip["shot"] = shot
    clip.color_tag = colors[shot]
    if shot == "city":
        start_preview = at + poster - 1
        active = clip
    clip.frame_final_duration = d * 24
    s.timeline_markers.new(shot + " · " + title, frame=at)
    # Keep the clip index and the action markers in the same timebase.
    beats = {
        "creek": {37: "探水", 66: "啄水"},
        "steam": {17: "落箸"},
        "coin": {41: "松指", 43: "接钱"},
        "cups": {33: "碰盏"},
    }
    for local, action in beats.get(shot, {}).items():
        s.timeline_markers.new(action, frame=at + local - 1)
    if shot in ("creek", "return"):
        for frame, opacity in [(1, 0), (13, 1)] if shot == "creek" else [(1417, 1), (1440, 0)]:
            clip.blend_alpha = opacity
            clip.keyframe_insert("blend_alpha", frame=frame)
        clip.blend_type = "ALPHA_OVER"
    at += 24 * d
assert at == 1441
# Match the 12/23-frame linear ramps of the encoded master exactly.
for curve in s.animation_data.action.fcurves:
    if curve.data_path.endswith("blend_alpha"):
        for k in curve.keyframe_points:
            k.interpolation = "LINEAR"
for i, name in enumerate(["ambience", "foley", "music"]):
    a = strips.new_sound(name, str(root / "output" / "audio" / (name + ".wav")), 2 + i, 1)
    a.volume = float((root / "output/audio/gain.txt").read_text())
    a.frame_final_duration = 1440
    a.show_waveform = True
    a.color_tag = ("COLOR_04", "COLOR_02", "COLOR_08")[i]
# Open on a visible picture, with one strip selected instead of all 17.
for strip in strips:
    strip.select = strip == active
ed.active_strip = active
s.frame_set(start_preview)
screen = bpy.context.screen
if screen:
    area = max(screen.areas, key=lambda a: a.width * a.height)
    area.type = "SEQUENCE_EDITOR"
    area.spaces.active.view_type = "SEQUENCER_PREVIEW"
    space = area.spaces.active
    space.show_region_ui = False
    space.show_region_channels = True
    space.show_markers = True
    space.show_overlays = True
    space.timeline_overlay.show_strip_tag_color = True
    space.timeline_overlay.show_strip_name = True
    space.timeline_overlay.show_strip_source = False
    space.timeline_overlay.show_thumbnails = True
bpy.ops.wm.save_as_mainfile(
    filepath=str(root / ("Edit-" + profile + ".blend")), relative_remap=True
)
bpy.ops.file.make_paths_relative()
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
