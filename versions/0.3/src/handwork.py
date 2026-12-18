"""Matching pairs from the early rehearsals and reshoots.

Both columns come from the same 12-bit camera format, before grading
and lettering. Omit this optional study if no early takes are available.
"""

import subprocess as sp
import tempfile
from pathlib import Path

from contact_prints import BLUE, FF, FONT, GOLD, INK, IVORY, headings
from lettering import MONO, SANS, jobs, rect, text
from negatives import read, take
from production import REVIEW, WORK, demand, save, sha
from repair_print import still, tag

EARLY = WORK / "glove/before"
SHOTS = [
    ("patch", 80, "裁青布", "两指扣进剪环", "食指稳住剪柄"),
    ("sew", 16, "补翅", "拇指和食指捏针", "另一只手压住翅尖"),
]


REUNION = [
    ("embrace", 14, "接住", "爹把胳膊放低", "从红袖下面抱住她"),
    ("embrace", 132, "松开", "小满先抬手", "再从肩上收回来"),
    ("together", 16, "同握", "小手握着木柄", "大手从上面合拢"),
]
WINDOWS = {
    ("embrace", 14): (1512, 756, 296, 220),
    ("embrace", 132): (1512, 756, 148, 300),
    ("together", 16): (1664, 832, 0, 158),
}


def compose(root, destination, w, h, layers, side, top, gap, count):
    page = root / "labels.png"
    jobs([(page, w, h, layers)])
    layout = (
        f"[1:v]tile=2x{count}:padding={gap}:color=0x{INK}[ab];"
        f"[0:v][ab]overlay=x={side}:y={top}:format=rgb,format=yuvj444p[page]"
    )
    temp = root / destination.name
    sp.run(
        FF
        + [
            "-i",
            str(page),
            "-framerate",
            "24",
            "-start_number",
            "1",
            "-i",
            str(root / "%d.png"),
            "-filter_complex",
            layout,
            "-map",
            "[page]",
            "-frames:v",
            "1",
            "-q:v",
            "1",
            str(temp),
        ],
        check=True,
    )
    demand(temp.stat().st_size > 50000, temp)
    temp.replace(destination)


def plate(name, lines, heading, chapter):
    destination = REVIEW / (name + ".jpg")
    cell, side, top, gap = 912, 362, 220, 12
    w, h = side + cell * 2 + gap + 36, top + (cell // 2 + gap) * len(lines) + 24
    layers = headings(
        w, h, heading, chapter + "　·　重拍前后", "24 FPS    /    MM : SS : FF"
    )
    layers.extend(
        [
            text("正片　／　帧号", 46, 191, 25, BLUE, "start", face=SANS, tracking=2),
            text("初拍", side, 191, 34, IVORY, "start", face=FONT, tracking=5),
            text(
                "重拍", side + cell + gap, 191, 34, GOLD, "start", face=FONT, tracking=5
            ),
        ]
    )
    record = []
    with tempfile.TemporaryDirectory(dir=WORK) as directory:
        root = Path(directory)
        for i, (slug, number, title, first, second) in enumerate(lines):
            reel = take(slug)
            base = {
                "embrace": WORK / "hug/before",
                "together": WORK / "reel/before",
            }.get(slug, EARLY)
            early = base / (slug + ".mkv")
            old = read(base / ("takes/" + slug + ".json"))
            new = reel.verify()
            demand(sha(early) == old["sha256"], early)
            for match in ("frames", "first", "last", "slug"):
                demand(old[match] == new[match], match)
            for match in ("settings", "fps", "spatial_samples", "render_sha256"):
                demand(old["source"][match] == new["source"][match], match)
            demand(
                old["exposures"][number - 1]["hash"]
                != new["exposures"][number - 1]["hash"],
                slug,
            )
            screen = reel.shot.first + number - 1
            y = top + i * (cell // 2 + gap)
            layers.extend(
                [
                    text(
                        f"第 {reel.shot.order} 镜　·　第 {screen} 帧",
                        45,
                        y + 84,
                        24,
                        GOLD,
                        "start",
                        face=SANS,
                    ),
                    text(title, 43, y + 172, 53, IVORY, "start", face=FONT, tracking=5),
                    text(tag(screen), 46, y + 235, 30, IVORY, "start", face=MONO),
                    text(first, 45, y + 316, 27, BLUE, "start", face=SANS, tracking=1),
                    text(second, 45, y + 358, 27, BLUE, "start", face=SANS, tracking=1),
                ]
            )
            if i + 1 < len(lines):
                layers.append(rect(46, y + cell // 2 + gap // 2, 265, 1, "648077"))
            for j, movie in enumerate((early, reel.can)):
                still(
                    movie,
                    number,
                    WINDOWS.get((slug, number), (2160, 1080, 0, 0)),
                    root / f"{i * 2 + j + 1}.png",
                    cell,
                )
            record.append(
                {
                    "shot": slug,
                    "frame": number,
                    "feature_frame": screen,
                    "crop": WINDOWS.get((slug, number), (2160, 1080, 0, 0)),
                    "early": old["sha256"],
                    "reshot": new["sha256"],
                }
            )
        compose(root, destination, w, h, layers, side, top, gap, len(lines))
    print("SHEET", destination, flush=True)
    return {"source": "FFV1 camera takes", "records": record, "image": sha(destination)}


def print_reunion():
    save(
        REVIEW / "reunion-study.json",
        plate("reunion-study", REUNION, "大手和小手", "两人一线"),
    )


def print_gestures():
    record = plate("handwork", SHOTS, "剪与缝", "拾燕")
    # Show the needle rising, the loop of thread tightening, and the
    # next two stitches. Each row begins a different phase of the work.
    points = [8, 11, 13, 16, 20, 23, 26, 30, 34, 38, 43, 48, 58, 63, 70, 100]
    select = "+".join(f"eq(n\\,{n - 1})" for n in points)
    seam = REVIEW / "seam.jpg"
    thumb = WORK / "glove/needle-print.jpg"
    sp.run(
        FF
        + [
            "-i",
            str(take("sew").can),
            "-vf",
            f"select={select},scale=456:228:flags=lanczos,format=gbrp,tile=4x4:padding=4:color=0x{INK},format=yuvj444p",
            "-frames:v",
            "1",
            "-q:v",
            "1",
            str(thumb),
        ],
        check=True,
    )
    demand(thumb.stat().st_size > 50000, thumb)
    thumb.replace(seam)
    save(
        REVIEW / "handwork.json",
        {
            **record,
            "detail": sha(seam),
            "sew_frames": points,
        },
    )


if __name__ == "__main__":
    import sys

    if "reunion" in sys.argv:
        print_reunion()
    else:
        print_gestures()
