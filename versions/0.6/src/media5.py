"""Paths and timeline common to the public V5 media files."""

import subprocess as sp
from production import OUTPUT

WEB = OUTPUT / "Qingming.mp4"
PHONE = OUTPUT / "Qingming-Share.mp4"
BOOK = OUTPUT / "Qingming-Scroll.mp4"

PREVIEW = OUTPUT / "Qingming-Preview.mp4"
BRIDGE = OUTPUT / "Rainbow-Bridge.mp4"
# Zero-based frame offsets and frame counts, 24 fps. Every dialogue pair
# keeps its original duration and head movements, including breathing gaps.
SEQUENCE = [(1314, 60), (468, 156), (1602, 174), (3096, 204), (3408, 144), (3906, 198), (6336, 144)]
assert sum(n for _, n in SEQUENCE) == 1080

MASTER = OUTPUT / "Qingming.mov"
PROJECT = OUTPUT / "Qingming-Edit.blend"
FF = ["ffmpeg", "-v", "error", "-xerror", "-nostdin", "-threads", "4"]


def audio_id(path):
    data = sp.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-nostdin",
            "-i",
            str(path),
            "-map",
            "0:a:0",
            "-c:a",
            "copy",
            "-f",
            "hash",
            "-hash",
            "sha256",
            "-",
        ]
    )
    return data.decode("ascii").split("=")[1].strip()
