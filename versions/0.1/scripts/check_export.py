"""Verify a real retake, the return to the track below it and a solo stem."""

from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from uuid import uuid4


def fixture(dest):
    import bpy

    scene = bpy.context.scene
    tracks = scene.sequence_editor.strips
    insert = tracks["举杯"].split(1305, "HARD")
    insert.channel = 5
    insert.frame_start -= 590
    insert.frame_final_duration = 15
    assert (insert.frame_final_start, insert.frame_final_end) == (715, 730)
    tracks["ambience"].mute = True
    tracks["music"].mute = True
    tracks["foley"].volume = 0.37
    scene.frame_start, scene.frame_end = 701, 735
    scene.frame_set(715)
    assert not dest.exists()
    status = bpy.ops.wm.save_as_mainfile(
        filepath=str(dest.resolve()), relative_remap=True, copy=True
    )
    assert status == {"FINISHED"}


def test_cut(tmp):
    import json
    import subprocess

    import numpy as np
    from PIL import Image
    import soundfile as sf

    from export_cut import export
    from film import checksum, run, shotfile

    def decoded(path, *args):
        return subprocess.check_output(["ffmpeg", "-v", "error", "-xerror", "-i", path, *args, "-"])

    track, rate = sf.read("output/audio/foley.wav", start=700 * 2000, stop=735 * 2000)
    assert rate == 48000 and track.shape == (70000, 2)
    frames = []
    for frame in range(701, 736):
        shot, k = ("cups", frame - 715 + 33) if 715 <= frame < 730 else ("coin", frame - 672)
        with Image.open(shotfile("final", shot, k)) as im:
            frames.append(np.array(im.convert("RGB").resize((320, 180), Image.Resampling.BOX)))
    reference = np.asarray(frames, np.float32)
    root = Path("Edit-proxy.blend")
    before = checksum(root)
    tag = ".验收 " + uuid4().hex
    proxy, hd = [Path(tag + name + ".blend") for name in (" 代理", " 高清")]
    rows = {}
    try:
        run(["./blend", root, "--python-exit-code", "1", "-P", __file__, "--", proxy])
        run(["./blend", proxy, "--python-exit-code", "1", "-P", "scripts/conform.py", "--", hd])
        for name, source, height in (("proxy", proxy, 720), ("final", hd, 1080)):
            movie = tmp / ("重新剪辑 " + name + ".mp4")
            info = export(source, movie, (701, 735) if name == "proxy" else None)
            assert info["frames"] == 35 and info["height"] == height
            assert {1, 15, 30}.issubset(info["keyframes"])
            raw = decoded(
                movie,
                "-vf",
                "scale=320:180:flags=area:in_color_matrix=bt709,format=rgb24",
                "-f",
                "rawvideo",
            )
            pixels = np.frombuffer(raw, "u1").reshape(reference.shape)
            errors = np.abs(pixels - reference).mean(axis=(1, 2, 3))
            wav = decoded(movie, "-vn", "-f", "f32le")
            output = np.frombuffer(wav, "<f4").reshape(-1, 2)[: len(track)]
            gains = (output * track).sum(0) / (track * track).sum(0)
            corr = [float(np.corrcoef(x, y)[0, 1]) for x, y in zip(track.T, output.T)]
            rows[name] = dict(
                height=height,
                keyframes=info["keyframes"],
                frames=len(frames),
                max_frame_mean_rgb_difference=float(errors.max()),
                solo_foley_gain=gains.tolist(),
                channel_correlation=corr,
            )
            print("RE-EDIT", name, rows[name], flush=True)
            assert errors.max() < 5 and min(corr) > 0.99 and max(abs(gains - 0.37)) < 0.0037
    finally:
        proxy.unlink(missing_ok=True)
        hd.unlink(missing_ok=True)
    assert checksum(root) == before
    Path("review/edited-export.json").write_text(json.dumps(rows, indent=2) + "\n")


if __name__ == "__main__":
    if "--" in sys.argv:
        fixture(Path(sys.argv[-1]))
    else:
        with TemporaryDirectory(prefix="汴水 重剪 ") as work:
            test_cut(Path(work))
