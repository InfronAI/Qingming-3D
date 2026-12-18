"""Blender VSE project. One external movie, 47 packed vocal cuts, music
and effects, optional caption overlays and original production markers."""

from pathlib import Path
import bpy, sys, json

sys.path.insert(0, str(Path(__file__).resolve().parent))
from production import REVIEW, WORK, ROOT, OUTPUT, sha, demand, save
from story import ACTS, LAST, WIDTH, HEIGHT, FPS
from subtext import NOTE, LABEL

LAB = WORK / "lab"
TRIAL = "--trial" in sys.argv
MOVIE = LAB / "try.mp4" if TRIAL else OUTPUT / "Qingming.mp4"
BLEND = MOVIE.parent / "Qingming-Edit.blend"
DEST = LAB if TRIAL else REVIEW
FONT = ROOT / "assets/Voice-Serif.otf"
BED = OUTPUT / "stems/Music-Effects.wav"
HEADERS = ["画面 · 24 fps", "配乐与环境声", "对白 A", "对白 B", "中文", "人物与对白", "English"]
TAG = ["COLOR_05", "COLOR_03", "COLOR_02", "COLOR_01", "COLOR_04", "COLOR_06", "COLOR_07"]


def read(name):
    return json.loads((REVIEW / name).read_text())


def format_strip(item):
    item.color_tag = TAG[item.channel - 1]
    item.select = False
    if item.type == "SOUND":
        item.show_waveform = True
        item.volume = 1.0


def text(seq, name, font, c, lang, index):
    chan = 5 + index
    word = c[lang]
    strip = seq.strips.new_effect(name, "TEXT", chan, c["in"] + 1, frame_end=c["out"] + 1)
    strip.font = font
    strip.font_size = [56.0, 51.0, 50.0][index]
    strip.location = (0.5, 0.084)
    strip.wrap_width = 0.95
    strip.text = word
    strip.use_outline = True
    strip.outline_width = 0.052
    strip.outline_color = (0.009, 0.015, 0.012, 0.988)
    strip.use_shadow = True
    strip.shadow_color = (0.014, 0.023, 0.022, 0.9)
    strip.shadow_blur = 0.38
    strip.shadow_offset = 0.064
    strip.color = (1.0, 0.957, 0.851, 1.0)
    format_strip(strip)


def setup():
    bpy.ops.wm.read_homefile(app_template="Video_Editing", use_factory_startup=True)
    bpy.context.preferences.filepaths.save_version = 0
    sc = bpy.context.scene
    seq = sc.sequence_editor or sc.sequence_editor_create()
    sc.name = "汴河人声 · 剪辑"
    sc.frame_start = 1
    sc.frame_end = LAST
    sc.frame_step = 1
    sc.audio_volume = 1.0
    sc.sync_mode = "AUDIO_SYNC"
    sc.view_settings.view_transform = "Standard"
    sc.sequencer_colorspace_settings.name = "sRGB"
    r = sc.render
    r.resolution_x = WIDTH
    r.resolution_y = HEIGHT
    r.resolution_percentage = 100
    r.pixel_aspect_x = 1
    r.pixel_aspect_y = 1
    r.fps = FPS
    r.fps_base = 1.0
    r.use_sequencer = True
    r.use_motion_blur = False
    r.use_stamp = False
    r.use_compositing = False
    r.filepath = "//export/Bian-River-"
    r.image_settings.file_format = "FFMPEG"
    r.ffmpeg.format = "MPEG4"
    r.ffmpeg.codec = "H264"
    r.ffmpeg.constant_rate_factor = "HIGH"
    r.ffmpeg.audio_codec = "AAC"
    r.ffmpeg.audio_mixrate = 48000
    r.ffmpeg.audio_bitrate = 320
    r.ffmpeg.audio_channels = "STEREO"
    return sc, seq


def create():
    sc, seq = setup()
    asset = read("takes.json")
    cues = read("cues.json")
    book = read("exchanges.json")["set"]
    demand(asset["bed"] == sha(BED), "Music track has changed")
    bed = seq.strips.new_sound("汴京 · 配乐、水声与街市", str(BED), 2, 1)
    format_strip(bed)
    demand(bed.frame_duration == LAST, bed.frame_duration)
    font = bpy.data.fonts.load(str(FONT))
    font.name = "汴河 · 字幕宋体"
    mark = {}
    for record, c in zip(asset["lines"], cues):
        name = f"{c['n']:02d}　{c['role']}　{c['zh']}"
        src = OUTPUT / "takes" / record["unit"]
        demand(sha(src) == record["sha256"] and c["id"] == record["key"], src)
        clip = seq.strips.new_sound(name, str(src), record["track"], record["first"])
        format_strip(clip)
        demand(
            clip.frame_final_end == record["last"] + 1 and clip.frame_final_start == record["first"],
            (src, record["last"] + 1, clip.frame_final_end),
        )
        clip.sound.name = f"{c['n']:02d} · {c['role']} · {c['id']}"
        for j, k in enumerate(("zh", "who", "en")):
            text(seq, f"{c['n']:02d} · {k} · " + c[k], font, c, k, j)
        mark[record["key"]] = clip
    info = bpy.data.texts.new("00　剪辑与混音说明")
    info.write(
        LABEL
        + "\n"
        + NOTE
        + "\n\n"
        + "正片与本工程放在同一目录。按空格播放，画面从第 1 帧开始，每秒 24 帧。\n"
        + "第 1 轨为画面，第 2 轨为配乐与环境声。第 3、4 轨的 47 条对白已经带有远近与回声。\n"
        + "选择一条人声，按 N 调整音量。切换整轨静音可分听人声和背景。\n"
        + "第 5、6、7 轨分别为中文、人物与对白、英语。每次只打开需要的一种。\n"
        + "导出到 export 目录，原正片始终保留。工程以下资料连同声音和字幕字体已打包。\n"
    )
    for k, path in [
        ("01　对白本", OUTPUT / "Dialogue.md"),
        ("02　镜头与动作", OUTPUT / "shots.csv"),
        ("03　人声剪辑时码", OUTPUT / "takes/timing.csv"),
        ("04　字体使用说明", ROOT / "assets/FONT-NOTICE.txt"),
        ("05　字体许可", ROOT / "assets/OFL.txt"),
    ]:
        bpy.data.texts.new(k).write(path.read_text(encoding="utf-8-sig"))
    # Pack all sounds and the font before adding the externally linked movie.
    bpy.ops.file.pack_all()
    demand(len(bpy.data.sounds) == 48 and all(s.packed_file for s in bpy.data.sounds), "Packed voices")
    demand(font.packed_file, "Packed subtitle typeface")
    movie = seq.strips.new_movie("清明上河图 · 画面", str(MOVIE), 1, 1)
    format_strip(movie)
    demand(movie.frame_final_duration == LAST and movie.fps == FPS, (movie.frame_final_duration, movie.fps))
    for n, label in enumerate(HEADERS, 1):
        seq.channels[n].name = label
        seq.channels[n].mute = n in (5, 7)
    seq.channels[1].lock = True
    seq.channels[2].lock = True
    for j, (name, _, t) in enumerate(ACTS):
        sc.timeline_markers.new(f"{j + 1:02d} {name}", frame=round(t * FPS) + 1)
    for e in book:
        sc.timeline_markers.new(e["name"], frame=e["first"] // 2000 + 1)
    sc["作品"] = LABEL
    sc["声音"] = NOTE
    sc["对白"] = 47
    sc["参考画面"] = MOVIE.name
    sc["画面校验"] = sha(MOVIE)
    sc["原声校验"] = asset["mix"]
    # Keep the first view on the exchange across the bridge.
    sc.frame_set(3121)
    seq.active_strip = mark["mast"]
    seq.active_strip.select = True
    for area in bpy.context.screen.areas:
        if area.type != "SEQUENCE_EDITOR":
            continue
        space = area.spaces.active
        space.show_region_ui = False
        space.show_region_channels = True
        space.show_seconds = True
        space.show_markers = True
        space.use_proxies = False
        space.use_zoom_to_fit = True
        region = next((c for c in area.regions if c.type == "WINDOW"), None)
        if region and space.view_type == "SEQUENCER":
            with bpy.context.temp_override(area=area, region=region):
                if bpy.ops.sequencer.view_all.poll():
                    bpy.ops.sequencer.view_all()
    sc.render.filepath = "//export/Bian-River-"
    movie.filepath = "//" + MOVIE.name
    for clip in seq.strips:
        if clip.type == "SOUND":
            clip.sound.filepath = (
                "//stems/Music-Effects.wav"
                if clip.channel == 2
                else "//takes/" + Path(clip.sound.filepath).name
            )
    font.filepath = "//../assets/Voice-Serif.otf"
    tmp = BLEND.with_name("_" + BLEND.name)
    bpy.ops.wm.save_as_mainfile(filepath=str(tmp), relative_remap=False, compress=True)
    demand(tmp.is_file(), tmp)
    tmp.replace(BLEND)
    print("Saved and packed", BLEND, BLEND.stat().st_size, flush=True)


def verify():
    demand(Path(bpy.data.filepath).resolve() == BLEND.resolve(), bpy.data.filepath)
    sc = bpy.context.scene
    editor = sc.sequence_editor
    strips = list(editor.strips)
    (vid,) = [v for v in strips if v.type == "MOVIE"]
    sounds = [v for v in strips if v.type == "SOUND"]
    written = [v for v in strips if v.type == "TEXT"]
    demand((len(sounds), len(written)) == (48, 141) and len(strips) == 190, len(strips))
    demand(all(s.sound.packed_file and s.volume == 1.0 for s in sounds), "Unpacked audio")
    demand(all(t.font and t.font.packed_file for t in written), "Unpacked font")
    demand(not bpy.data.use_autopack, "Auto-pack on")
    demand(
        vid.frame_final_duration == LAST
        and vid.filepath == "//" + MOVIE.name
        and Path(bpy.path.abspath(vid.filepath)).resolve() == MOVIE.resolve(),
        vid.filepath,
    )
    demand(sc["画面校验"] == sha(MOVIE) and sc["原声校验"] == sha(OUTPUT / "Qingming.wav"), "Source mismatch")
    demand(sc.frame_start == 1 and sc.frame_end == LAST and sc.render.fps == 24, sc)
    demand(all(editor.channels[ch].mute == (ch in [5, 7]) for ch in range(1, 8)), "Caption defaults")
    labels = read("cues.json")
    for rec in read("takes.json")["lines"]:
        (clip,) = [s for s in sounds if s.channel > 2 and s.name[:2] == str(rec["order"]).zfill(2)]
        demand(
            (clip.frame_final_start, clip.frame_final_end, clip.channel)
            == (rec["first"], rec["last"] + 1, rec["track"]),
            clip.name,
        )
    for j, language in enumerate(("zh", "who", "en")):
        items = sorted((t for t in written if t.channel == 5 + j), key=lambda s: s.frame_final_start)
        demand(len(items) == len(labels), language)
        for word, cue in zip(items, labels):
            demand(
                word.text == cue[language]
                and word.frame_final_start == cue["in"] + 1
                and word.frame_final_end == cue["out"] + 1,
                (language, word.name),
            )
    demand(len(sc.timeline_markers) == 24, "Missing markers")
    LAB.mkdir(parents=True, exist_ok=True)
    sound = LAB / "Blender-Mix.wav"
    ok = bpy.ops.sound.mixdown(
        filepath=str(sound),
        check_existing=False,
        container="WAV",
        codec="PCM",
        mixrate=48000,
        channels="STEREO",
        format="F32",
        accuracy=512,
    )
    demand("FINISHED" in ok and sound.exists(), ok)
    r = sc.render
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.resolution_percentage = 100
    r.use_file_extension = True
    for n, mode in [(3121, 6), (565, 7), (6420, 5), (3145, 0)]:
        for ch in (5, 6, 7):
            editor.channels[ch].mute = ch != mode
        sc.frame_set(n)
        r.filepath = str(LAB / f"Edit-{n}.png")
        bpy.ops.render.render(write_still=True)
        demand(Path(r.filepath).stat().st_size > 60000, n)
    save(
        DEST / "desk.json",
        dict(
            video=sha(MOVIE),
            project=sha(BLEND),
            embedded_audio=len(sounds),
            captions=len(written),
            markers=len(sc.timeline_markers),
            languages=["zh", "who", "en"],
            spans=LAST,
            first=1,
            last=LAST,
            overlays=[3121, 565, 6420, 3145],
        ),
    )
    print("Verified edit project, data and captions", BLEND, flush=True)


if __name__ == "__main__":
    if "--read" in sys.argv:
        verify()
    else:
        create()
