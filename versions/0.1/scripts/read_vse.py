"""Render a saved timeline and its mix into a disposable directory, never saving the .blend."""

import json
from pathlib import Path
import sys

import bpy


def require_media(strip):
    if strip.type == "IMAGE":
        folder = Path(bpy.path.abspath(strip.directory))
        files = (folder / e.filename for e in strip.elements)
    elif strip.type == "MOVIE":
        files = [Path(bpy.path.abspath(strip.filepath))]
    elif strip.type == "SOUND":
        if strip.sound and strip.sound.packed_file:
            return
        if not strip.sound:
            raise ValueError(f"找不到声音素材 {strip.name}")
        files = [Path(bpy.path.abspath(strip.sound.filepath))]
    else:
        return
    for path in files:
        if not path.is_file():
            raise FileNotFoundError(f"{strip.name} 缺少素材 {path}")


def render(folder, bounds):
    s = bpy.context.scene
    r = s.render
    editor = s.sequence_editor
    if not editor or not editor.strips or not r.use_sequencer:
        raise ValueError("请打开含有画面和剪辑轨道的剪辑工程")
    if r.fps != 24 or r.fps_base != 1 or r.resolution_x * 9 != r.resolution_y * 16:
        raise ValueError("本片导出使用 24 fps 和 16:9 画幅")
    if r.resolution_y % 2 or r.resolution_x % 2 or r.use_border:
        raise ValueError("请使用宽高均为偶数的完整画幅")
    first, last = bounds or (s.frame_start, s.frame_end)
    if not (s.frame_start <= first <= last <= s.frame_end):
        raise ValueError(f"导出范围应在第 {s.frame_start} 到 {s.frame_end} 帧之间")
    for strip in editor.strips_all:
        if (
            not strip.mute
            and (strip.parent_meta() or not editor.channels[strip.channel].mute)
            and strip.frame_final_start <= last
            and strip.frame_final_end > first
        ):
            require_media(strip)

    # A higher channel ending may also reveal the shot underneath it.
    visible = [
        strip
        for strip in editor.strips
        if not strip.mute
        and strip.type != "SOUND"
        and not editor.channels[strip.channel].mute
        and strip.frame_final_start <= last
        and strip.frame_final_end > first
    ]
    if not visible:
        raise ValueError("所选范围内没有启用的画面")
    starts = sorted(
        {0}
        | {
            edge - first
            for strip in visible
            for edge in (strip.frame_final_start, strip.frame_final_end)
            if first < edge <= last
        }
    )
    s.use_preview_range = False
    s.frame_start, s.frame_end, s.frame_step = first, last, 1
    s.frame_set(first)
    r.resolution_percentage = 100
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.image_settings.color_depth = "8"
    # A modest lossless level more than halves the working set on this film.
    r.image_settings.compression = 28
    r.use_file_extension = True
    r.filepath = str(folder / "cut-######")
    result = bpy.ops.sound.mixdown(
        filepath=str(folder / "edit.flac"),
        container="FLAC",
        codec="FLAC",
        format="S24",
        channels="STEREO",
        mixrate=48000,
        accuracy=1024,
        split_channels=False,
    )
    if result != {"FINISHED"}:
        raise RuntimeError("剪辑混音未完成")
    if bpy.ops.render.render(animation=True) != {"FINISHED"}:
        raise RuntimeError("时间线渲染未完成")
    (folder / "cut.json").write_text(
        json.dumps(
            dict(first=first, last=last, starts=starts, size=[r.resolution_x, r.resolution_y])
        )
    )


if __name__ == "__main__":
    folder, *frames = sys.argv[sys.argv.index("--") + 1 :]
    render(Path(folder), tuple(map(int, frames)))
