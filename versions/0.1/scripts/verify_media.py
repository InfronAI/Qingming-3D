"""Decode the delivered reels and check frame order, colour tags, sound and playback."""

from fractions import Fraction
import json
from pathlib import Path
import subprocess

import numpy as np

from film import checksum, clip_keys, offset, run

entries = {
    "gray": (10, 720, False),
    "environment": (10, 720, False),
    "contact-test": (1, 1080, False),
    "city-preview": (10, 720),
    "Bian-River-draft": (60, 360),
    "ducks-draft": (5, 360),
    "slowcoin-draft": (3, 360, False),
    "Bian-River": (60, 1080),
    "Bian-River-comparison": (60, 1080),
    "city": (10, 1080),
    "coin": (3, 1080),
    "ducks": (5, 1080),
    "slowcoin": (3, 1080, False),
}


def probe(file, *args):
    return json.loads(
        subprocess.check_output(["ffprobe", "-v", "error", *args, "-of", "json", file])
    )


def atoms(f, start, end):
    """Yield a box type and its payload bounds, skipping the media bytes."""
    while start < end:
        f.seek(start)
        n = int.from_bytes(f.read(4), "big")
        tag = f.read(4)
        if n == 1:
            n = int.from_bytes(f.read(8), "big")
        elif n == 0:
            n = end - start
        if len(tag) != 4 or not f.tell() <= start + n <= end:
            raise ValueError(f"Invalid atom at byte {start}")
        yield tag, f.tell(), start + n
        start += n


def boxes(file):
    with file.open("rb") as f:
        return [tag for tag, _, _ in atoms(f, 0, file.stat().st_size)]


def verify_movie(file, duration, height, sound=True, *, cut_starts=None):
    file = Path(file)
    v, *rest = probe(file, "-show_streams")["streams"]
    assert v["width"] == height * 16 // 9 and v["height"] == height
    assert v["pix_fmt"] == "yuv420p" and v["color_range"] == "tv"
    assert all(v.get(k) == "bt709" for k in ("color_space", "color_primaries", "color_transfer")), (
        file
    )
    assert v["codec_name"] == "h264" and Fraction(v["avg_frame_rate"]) == 24
    n = round(duration * 24)
    assert abs(n - duration * 24) < 1e-6
    assert int(v["nb_frames"]) == n and abs(float(v["duration"]) - duration) < 0.0001
    assert float(v["start_time"]) == 0 and len(rest) == int(sound)
    if sound:
        (a,) = rest
        assert a["codec_name"] == "aac" and a["channels"] == 2 and int(a["sample_rate"]) == 48000
        assert float(a["start_time"]) == 0 and abs(float(a["duration"]) - duration) < 0.024
    atoms = boxes(file)
    assert atoms.index(b"moov") < atoms.index(b"mdat"), file
    run(["ffmpeg", "-xerror", "-v", "error", "-i", str(file), "-f", "null", "-"])
    # H.264 B-pictures need not be stored in presentation order. Check the
    # actual decoded timeline, without sorting away a backwards or repeated PTS.
    frames = probe(
        file,
        "-select_streams",
        "v:0",
        "-show_frames",
        "-show_entries",
        "frame=best_effort_timestamp_time,key_frame",
    )["frames"]
    assert len(frames) == n
    pts = np.array([float(f["best_effort_timestamp_time"]) for f in frames])
    error = float(np.abs(pts - np.arange(n) / 24).max())
    assert error < 0.000001 and (np.diff(pts) > 0).all()
    if cut_starts is None and duration == 60:
        cut_starts = [t * 24 for t in offset.values()]
    elif cut_starts is None and file.stem in entries:
        cut_starts = [k - 1 for k in clip_keys(file.stem)]
    if cut_starts is not None:
        assert all(0 <= i < n and frames[i]["key_frame"] for i in cut_starts)
    return {
        "seconds": duration,
        "frames": len(frames),
        "fps": 24,
        "width": v["width"],
        "height": height,
        "sha256": checksum(file),
        "audio": sound,
        "audio_hz": 48000 if sound else None,
        "max_pts_error_seconds": error,
        "keyframes": [i + 1 for i, f in enumerate(frames) if f["key_frame"]],
        "colour": "BT.709 / video range",
        "fast_start": True,
    }


if __name__ == "__main__":
    report = {
        name: verify_movie(Path("output", name + ".mp4"), *args) for name, args in entries.items()
    }
    Path("review/media.json").write_text(json.dumps(report, indent=2))
    print("Decoded", sum(v["frames"] for v in report.values()), "frames in", len(report), "movies")
