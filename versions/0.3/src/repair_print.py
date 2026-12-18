"""Contact print of four corrected actions, at identical source times.
Requires the previous cut of the opening in the local work folder.
"""

import argparse
import subprocess as sp
import tempfile
from pathlib import Path

from contact_prints import BLUE, FF, FONT, GOLD, INK, IVORY, RUST
from lettering import MONO, SANS, jobs, rect, text
from production import OUTPUT, REVIEW, ROOT, WORK, demand, save, sha
from story import FILM, FPS

SHORT = OUTPUT / "Rainbow-Bridge.mp4"
PRIOR = ROOT.parent / "0.2/output/Rainbow-Bridge.mp4"
FIRST = WORK / "tailor/before/first-flight.mp4"
NEW = REVIEW / "first-flight.mp4"
FEATURE = OUTPUT / "Paper-Swallow.mp4"
LINES = [
    ("hull", "收桨", 298, (1728, 864, 432, 102), "近处的桨叶翻面"),
    ("tails", "松手", 1310, (1296, 648, 864, 0), "画面右侧的红袖"),
    ("reveal", "举燕", 1370, (1424, 712, 692, 144), "阿公抬起的青袖"),
    ("carry", "过街", 1503, (2160, 1080, 0, 0), "路人从镜头前经过"),
]


def tag(n):
    second, f = divmod(n - 1, FPS)
    return f"{second // 60:02}:{second % 60:02}:{f:02}"


def still(movie, f, crop, target, cell):
    second, frame = divmod(f - 1, FPS)
    filters = [
        f"select=eq(n\\,{frame})",
        "crop=" + ":".join(map(str, crop)),
        f"scale={cell}:{cell // 2}:flags=lanczos",
        "format=rgb24",
    ]
    sp.run(
        FF
        + [
            "-ss",
            str(second),
            "-i",
            str(movie),
            "-map",
            "0:v:0",
            "-vf",
            ",".join(filters),
            "-frames:v",
            "1",
            "-c:v",
            "png",
            str(target),
        ],
        check=True,
    )
    demand(target.is_file(), target)


def card(release=False):
    base = FEATURE if release else NEW
    final = REVIEW / "repairs.jpg"
    cell, gap = 840, 12
    side, top = 376, 218
    w, h = side + cell * 2 + gap + 36, top + 4 * (cell // 2 + gap) + 24
    layers = [
        rect(0, 0, w, h, INK),
        rect(0, 0, w, 132, IVORY),
        text("纸燕过虹桥", 42, 88, 62, INK, "start", tracking=6),
        rect(418, 35, 2, 61, "c2b49a"),
        text("四处动作修整", 464, 83, 41, RUST, "start", face=FONT, tracking=5),
        text(
            "同一时刻　·　相同取景", w - 39, 61, 27, INK, "end", face=SANS, tracking=2
        ),
        text(
            "24 FPS    /    MM : SS : FF",
            w - 39,
            98,
            20,
            "776047",
            "end",
            face=MONO,
            tracking=0.8,
        ),
        text("影片　／　帧号", 43, 191, 25, BLUE, "start", face=SANS, tracking=2),
        text("修复前", side + 1, 192, 34, IVORY, "start", face=FONT, tracking=5),
        text(
            "修复后",
            side + cell + gap + 1,
            192,
            34,
            GOLD,
            "start",
            face=FONT,
            tracking=5,
        ),
    ]
    records = []
    with tempfile.TemporaryDirectory(dir=WORK) as root:
        root = Path(root)
        for i, (slug, label, n, crop, description) in enumerate(LINES):
            shot = FILM[slug]
            bridge = slug == "hull"
            dest_frame = shot.first + n - shot.origin if bridge else n
            after = dest_frame if release else n
            left, right = (
                (PRIOR, FEATURE if release else SHORT) if bridge else (FIRST, base)
            )
            demand(shot.first <= dest_frame <= shot.last, slug)
            j = top + i * (cell // 2 + gap)
            film = "短片" if bridge else "长片"
            layers.extend(
                [
                    text(
                        f"{film}　·　第 {n} 帧",
                        43,
                        j + 83,
                        26,
                        GOLD,
                        "start",
                        face=SANS,
                    ),
                    text(label, 41, j + 167, 54, IVORY, "start", face=FONT, tracking=5),
                    text(tag(n), 44, j + 228, 30, IVORY, "start", face=MONO),
                    text(
                        description,
                        44,
                        j + 297,
                        25,
                        BLUE,
                        "start",
                        face=SANS,
                        tracking=1,
                        maxWidth=310,
                    ),
                ]
            )
            if bridge:
                layers.append(
                    text(
                        "长片 " + tag(dest_frame),
                        44,
                        j + 349,
                        23,
                        BLUE,
                        "start",
                        face=SANS,
                    )
                )
            if i < 3:
                layers.append(rect(42, j + cell // 2 + gap // 2, 282, 1, "648077"))
            still(left, n, crop, root / f"{2 * i + 1}.png", cell)
            still(right, after, crop, root / f"{2 * i + 2}.png", cell)
            records.append(
                {
                    "shot": slug,
                    "left": left.name,
                    "right": right.name,
                    "frame_left": n,
                    "frame_right": after,
                    "feature_frame": dest_frame,
                    "crop": crop,
                }
            )
        page = root / "ink.png"
        jobs([(page, w, h, layers)])
        layout = (
            f"[1:v]tile=2x4:padding={gap}:color=0x{INK}[stills];"
            f"[0:v][stills]overlay=x={side}:y={top}:format=rgb,format=yuvj444p[m]"
        )
        temp = root / "print.jpg"
        sp.run(
            FF
            + [
                "-i",
                str(page),
                "-start_number",
                "1",
                "-framerate",
                "24",
                "-i",
                str(root / "%d.png"),
                "-filter_complex",
                layout,
                "-map",
                "[m]",
                "-frames:v",
                "1",
                "-q:v",
                "1",
                str(temp),
            ],
            check=True,
        )
        demand(temp.stat().st_size > 120000, temp)
        temp.replace(final)
    save(
        REVIEW / "repairs.json",
        {
            "before": [sha(PRIOR), sha(FIRST)],
            "after": [sha(base)] if release else [sha(SHORT), sha(NEW)],
            "image": sha(final),
            "feature": release,
            "records": records,
        },
    )
    print("SHEET", final, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", action="store_true")
    card(parser.parse_args().release)
