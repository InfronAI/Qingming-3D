"""Exercise soft and hard splits without writing to the user's timeline."""

import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from uuid import uuid4

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conform import install

scene = bpy.context.scene
seq = scene.sequence_editor.strips
assert scene.get("profile") == "proxy"
source = Path(bpy.data.filepath)
temporary = source.with_name(".Test-" + uuid4().hex + ".blend")
assert not temporary.exists()
# Put the second halves on separate channels. Move one earlier and one later.
coin = seq["掌中钱"].split(715, "SOFT")
coin.channel = 5
coin.frame_start -= 15
cups = seq["举杯"].split(1305, "HARD")
cups.channel = 6
cups.frame_start += 9
cups.frame_offset_end = 2
seq["foley"].volume = 0.31
scene.sequence_editor.active_strip = coin
coin.select = True
coin_tag = coin.color_tag
coin_name = coin.name
targets = [(700, "coin", 43), (729, "coin", 72), (1314, "cups", 33), (1351, "cups", 70)]
rows = []


def read(file):
    img = bpy.data.images.load(str(file.resolve()), check_existing=False)
    try:
        assert tuple(img.size) == (1920, 1080)
        result = np.empty(len(img.pixels), dtype=np.float32)
        img.pixels.foreach_get(result)
        return result
    finally:
        bpy.data.images.remove(img)


try:
    install(temporary)
    bpy.ops.wm.open_mainfile(filepath=str(temporary))
    scene = bpy.context.scene
    seq = scene.sequence_editor.strips
    assert scene.sequence_editor.active_strip.name == coin_name
    assert seq[coin_name].select and seq[coin_name].color_tag == coin_tag
    assert scene.sequence_editor.channels[3].name == "动作"
    assert len(seq) == 19 and abs(seq["foley"].volume - 0.31) < 0.00001
    assert len(scene.animation_data.action.fcurves) == 2
    assert scene.timeline_markers["接钱"].frame == 715
    with TemporaryDirectory() as temp:
        for frame, shot, k in targets:
            path = Path(temp, f"{frame}.png")
            scene.frame_set(frame)
            scene.render.filepath = str(path)
            bpy.ops.render.render(write_still=True)
            ref = Path("renders/final", shot, f"frame_{k:04}.png")
            delta = float(np.max(abs(read(path) - read(ref))))
            rows.append(dict(frame=frame, shot=shot, source_frame=k, max_linear_difference=delta))
            print("LINK", rows[-1], flush=True)
            assert delta < 1e-7
finally:
    temporary.unlink(missing_ok=True)

Path("review/conform.json").write_text(json.dumps(rows, indent=2))
print("Matched four source frames after splitting and trimming both strips")
