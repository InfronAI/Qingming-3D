"""Check the portable VSE edit, every dissolve step and a real audio mixdown."""

import bpy
import json
import numpy as np
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess


def stereo(path):
    # Decode the lossless mixdown and reference without resampling or remixing.
    fmt = json.loads(
        subprocess.check_output(["ffprobe", "-v", "error", "-of", "json", "-show_streams", path])
    )["streams"][0]
    assert int(fmt["sample_rate"]) == 48000 and fmt["channels"] == 2
    data = subprocess.check_output(
        ["ffmpeg", "-xerror", "-v", "error", "-i", path, "-f", "f32le", "-"]
    )
    return np.frombuffer(data, dtype="<f4").reshape(-1, 2)


s = bpy.context.scene
profile = s["profile"]
width, height = {"final": (1920, 1080), "proxy": (1280, 720)}.get(profile, (640, 360))
assert (s.render.resolution_x, s.render.resolution_y) == (width, height)
assert s.render.resolution_percentage == 100 and s.render.fps == 24 and s.render.fps_base == 1
assert s.frame_start == 1 and s.frame_end == 1440
assert s.render.use_sequencer and s.view_settings.view_transform == "Standard"
ed = s.sequence_editor
strips = ed.strips if hasattr(ed, "strips") else ed.sequences
media_type = "MOVIE" if profile == "proxy" else "IMAGE"
clips = sorted((o for o in strips if o.type == media_type), key=lambda o: o.frame_final_start)
sounds = sorted((o for o in strips if o.type == "SOUND"), key=lambda o: o.channel)
assert len(clips) == 14 and len(sounds) == 3 and len(strips) == 17
channel_names = [ed.channels[i].name for i in range(1, 5)]
assert channel_names == ["画面", "环境", "动作", "配乐"], channel_names
poster_frame = s.frame_current
assert (
    poster_frame
    == clips[1].frame_final_start - 1 + json.loads(Path("assets/stills.json").read_text())["city"]
)
assert [o["shot"] for o in strips if o.select] == ["city"]
assert ed.active_strip == clips[1]
assert all(o.color_tag != "NONE" for o in strips) and all(o.show_waveform for o in sounds)
markers = {m.name: m.frame for m in s.timeline_markers}
pos = 1
for clip, (shot, duration, name) in zip(clips, json.loads(Path("timeline.json").read_text())):
    assert clip.name == name and clip.channel == 1 and not clip.mute
    assert markers[shot + " · " + name] == pos
    assert clip.frame_final_start == pos and clip.frame_final_duration == duration * 24
    assert clip["shot"] == shot
    if profile == "proxy":
        assert clip.filepath.startswith("//")
        file = Path(bpy.path.abspath(clip.filepath)).resolve()
        assert file.is_file() and file == Path("renders", "proxy", shot + ".mp4").resolve()
        assert clip.frame_duration == duration * 24 and abs(clip.fps - 24) < 0.001
    else:
        assert len(clip.elements) == duration * 24
        assert clip.directory.startswith("//"), clip.directory
        files = Path(bpy.path.abspath(clip.directory)).resolve()
        assert files == Path("renders", profile, shot).resolve()
        for i, element in enumerate(clip.elements, 1):
            assert element.filename == f"frame_{i:04}.png" and (files / element.filename).is_file()
    pos += duration * 24
assert pos == 1441 and markers["接钱"] == 715 and markers["碰盏"] == 1305
gain = float(Path("output/audio/gain.txt").read_text())
for o, name in zip(sounds, ("ambience", "foley", "music")):
    assert not o.mute and abs(o.volume - gain) < 0.000001
    assert o.sound.filepath.startswith("//")
    path = Path(bpy.path.abspath(o.sound.filepath)).resolve()
    assert path.is_file() and path == Path("output", "audio", name + ".wav").resolve()
    assert o.frame_final_duration == 1440 and o.frame_final_start == 1
for f in [*range(1, 14), *range(1417, 1441)]:
    s.frame_set(f)
    alpha = (clips[-1] if f >= 1417 else clips[0]).blend_alpha
    expected = (f - 1) / 12 if f < 1417 else (1440 - f) / 23
    assert abs(alpha - expected) < 0.00001, (f, alpha, expected)

s.frame_set(1)
with TemporaryDirectory() as temp:
    # The 48 kHz minute fits FLAC blocks exactly. Blender's temporary WAV
    # path writes an extra half block of 512 samples on the production Mac.
    target = Path(temp, "from-edit.flac")
    result = bpy.ops.sound.mixdown(
        filepath=str(target),
        container="FLAC",
        codec="FLAC",
        format="S24",
        channels="STEREO",
        mixrate=48000,
        accuracy=1024,
        split_channels=False,
    )
    assert result == {"FINISHED"}
    actual = stereo(target)
reference = stereo(Path("output/audio/mix.wav"))
assert reference.shape == (2880000, 2)
padding = len(actual) - len(reference)
assert padding == 0, padding
max_error = float(np.abs(reference - actual).max())
data = {
    "profile": profile,
    "clips": len(clips),
    "frames": pos - 1,
    "audio_tracks": len(sounds),
    "relative_paths": True,
    "resolution": [width, height],
    "fps": s.render.fps,
    "markers": markers,
    "channels": channel_names,
    "open_frame": poster_frame,
    "fade_samples": 37,
    "samples_per_channel": len(reference),
    "stem_gain": gain,
    "audio_mix_max_error": max_error,
    "padding_samples": padding,
}
print("EDIT", str(data)[-300:])
assert max_error < 0.00001, max_error
Path("review", profile + "-edit.json").write_text(json.dumps(data, ensure_ascii=False, indent=2))
