"""A synchronised two-print film with moving 2× detail windows and chapter marks."""

import argparse
from functools import lru_cache
import json
import io
from pathlib import Path
import subprocess
import math

from PIL import Image, ImageDraw, ImageFont
from film import count, offset, timeline, shotfile, video_filter, chapter_keys

OLD = Path("versions/edition-01/output/Bian-River.mp4")
CURRENT = Path("output/Bian-River.mp4")
TARGET = Path("output/Bian-River-comparison.mp4")
guide = json.loads(Path("assets/comparison.json").read_text())
assert list(count) == list(guide)
total = sum(count.values())
titles = {k: v for k, _, v in timeline}
W, H = 1920, 1080
w, h = 896, 504
padding, gutter = 48, 32
columns = (padding, padding + w + gutter)
ywide, yzoom = 146, 664
ivory = "#faefdc"
gold = "#e7c581"
dim = "#abbdb1"
rule = "#53665d"
base = "#12231f"
vermilion = "#bb573c"


@lru_cache(None)
def face(size):
    return ImageFont.truetype("assets/Labels.otf", size)


def label(draw, pos, text, size, color, anchor="lm"):
    draw.text(pos, text, anchor=anchor, font=face(size), fill=color)


def window(shot, f):
    """Focus is expressed in normalised sensor coordinates on the two aligned takes."""
    path = guide[shot][1]
    t = (f - 1) / (count[shot] - 1)
    for a, b in zip(path, path[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / (b[0] - a[0])
            factor = (1 - math.cos(math.pi * u)) / 2
            x, y = [v + (q - v) * factor for v, q in zip(a[1:], b[1:])]
            return min(0.75, max(0.25, x)), min(0.875, max(0.125, y))
    raise ValueError((shot, f))


@lru_cache(2)
def matte(shot):
    m = Image.new("RGB", (W, H), base)
    d = ImageDraw.Draw(m)
    label(d, (padding, 52), "汴水一日", 52, ivory)
    d.rounded_rectangle((277, 26, 409, 77), radius=4, fill=vermilion)
    label(d, (343, 51), "两版对照", 26, "#fff2e0", "mm")
    j = list(count).index(shot) + 1
    label(d, (W // 2 - 80, 51), f"{j:02d}", 35, gold, "rm")
    d.line((W // 2 - 56, 32, W // 2 - 56, 72), fill=rule, width=2)
    label(d, (W // 2 - 34, 51), titles[shot], 35, ivory)
    for i, (x, text) in enumerate(zip(columns, ["初版", "精修版"])):
        col = gold if i else dim
        d.line((x, 101, x, 127), width=5, fill=col)
        label(d, (x + 16, 112), text, 28, col)
        d.line((x + 76 + i * 29, 115, x + w, 115), fill=rule)
        d.line((x, yzoom + h // 2 + 19, x + w, yzoom + h // 2 + 19), fill=rule)
    label(d, (padding, 977), "局部  ×2", 28, gold)
    d.line((191, 962, 191, 998), fill=rule, width=2)
    label(d, (214, 977), guide[shot][0], 32, ivory)
    d.rectangle((padding, 1036, W - padding - 1, 1040), fill=rule)
    return m


def compose(shot, f, frames):
    index = offset[shot] * 24 + f - 1
    cx, cy = window(shot, f)
    m = matte(shot).copy()
    d = ImageDraw.Draw(m)
    for x0, im in zip(columns, frames):
        X, Y = im.size
        assert X * 9 == Y * 16
        m.paste(im.resize((w, h), Image.Resampling.LANCZOS), (x0, ywide))
        box = ((cx - 0.25) * X, (cy - 0.125) * Y, (cx + 0.25) * X, (cy + 0.125) * Y)
        m.paste(im.resize((w, h // 2), Image.Resampling.LANCZOS, box=box), (x0, yzoom))
        x = x0 + round((cx - 0.25) * w)
        y = ywide + round((cy - 0.125) * h)
        for u, v in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            a = x + (w // 2 - 1 if u < 0 else 0)
            b = y + (h // 4 - 1 if v < 0 else 0)
            pts = [(a + u * 12, b), (a, b), (a, b + v * 12)]
            d.line(pts, fill="#302819", width=4)
            d.line(pts, fill="#ffebbd", width=2)
    label(
        d, (W - padding, 52), f"00:{index // 24:02d}:{index % 24:02d}  /  01:00:00", 28, dim, "rm"
    )
    label(d, (W - padding, 978), f"{f:03d}  /  {count[shot]:03d} 帧", 25, dim, "rm")
    length = W - 2 * padding
    end = padding + round(length * (index + 1) / total)
    d.rectangle((padding, 1036, end - 1, 1040), fill=gold)
    for t in list(offset.values())[1:]:
        a = padding + round(length * t / 60)
        d.rectangle((a - 2, 1036, a + 2, 1040), fill=base)
    d.ellipse((end - 6, 1032, end + 6, 1044), fill=gold)
    return m


def samples():
    dest = Path("review/detail/compare")
    dest.mkdir(parents=True, exist_ok=True)
    for shot in count:
        for f in (1, count[shot] // 2, count[shot]):
            old = Path("versions/edition-01") / shotfile("final", shot, f)
            new = shotfile("keys", shot, f)
            # The portable archive contains the first master. Use a decoded
            # frame if its original ungraded PNG is not stored on this machine.
            if not old.exists():
                seconds = offset[shot] + (f - 1) / 24
                old = io.BytesIO(
                    subprocess.check_output(
                        [
                            "ffmpeg",
                            "-v",
                            "error",
                            "-ss",
                            f"{seconds:.9f}",
                            "-i",
                            OLD,
                            "-frames:v",
                            "1",
                            "-c:v",
                            "png",
                            "-f",
                            "image2pipe",
                            "-",
                        ]
                    )
                )
            with Image.open(old) as a, Image.open(new) as b:
                m = compose(shot, f, [a, b])
                m.save(dest / f"{shot}-{f:03d}.jpg", quality=94)


def decoder(file, frames=None):
    select = ""
    if frames is not None:
        select = "select='" + "+".join(f"eq(n,{f})" for f in frames) + "',"
    return subprocess.Popen(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-xerror",
            "-threads",
            "2",
            "-i",
            file,
            "-map",
            "0:v:0",
            "-vf",
            select + "scale=in_color_matrix=bt709:out_range=full,format=rgb24",
            "-fps_mode",
            "passthrough",
            "-f",
            "rawvideo",
            "-",
        ],
        stdout=subprocess.PIPE,
    )


def movie():
    tmp = TARGET.with_suffix(".partial.mp4")
    pipes = []
    try:
        for source in (OLD, CURRENT):
            assert source.exists(), source
            pipes.append(decoder(source))
        encoder = subprocess.Popen(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-xerror",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgb24",
                "-s",
                "1920x1080",
                "-framerate",
                "24",
                "-i",
                "-",
                "-i",
                CURRENT,
                "-map",
                "0:v:0",
                "-map",
                "1:a:0",
                "-c:a",
                "copy",
                "-c:v",
                "libx264",
                "-crf",
                "15",
                "-preset",
                "medium",
                "-threads",
                "5",
                "-vf",
                video_filter,
                "-force_key_frames",
                chapter_keys,
                "-colorspace",
                "bt709",
                "-color_primaries",
                "bt709",
                "-color_trc",
                "bt709",
                "-movflags",
                "+faststart",
                tmp,
            ],
            stdin=subprocess.PIPE,
        )
        pipes.append(encoder)
        for shot, n in count.items():
            for f in range(1, n + 1):
                pair = [Image.frombytes("RGB", (W, H), p.stdout.read(W * H * 3)) for p in pipes[:2]]
                canvas = compose(shot, f, pair)
                encoder.stdin.write(canvas.tobytes())
            print("Paired", shot, n, flush=True)
        encoder.stdin.close()
        for p in pipes[:2]:
            assert not p.stdout.read(1)
        for p in pipes:
            if p.wait() != 0:
                raise RuntimeError("Comparison subprocess failed")
        tmp.replace(TARGET)
    finally:
        for p in pipes:
            if p.poll() is None:
                p.terminate()
                p.wait()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument(
        "--samples", action="store_true", help="Prove the 42 framing choices with local keys"
    )
    if p.parse_args().samples:
        samples()
    else:
        movie()
