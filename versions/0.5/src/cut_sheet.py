"""Review the actual edit points, two ends and the middle of every shot."""

from pathlib import Path
import subprocess as sp
import tempfile
from production import REVIEW, WORK, sha, save, demand
from story import FILM, ACTS, FPS
from printing import WEB
from lettering import jobs, text, rect, SANS, MONO
from contact_prints import (
    FF,
    BLUE,
    IVORY,
    GOLD,
    INK,
    FONT,
    headings,
    tag,
    ORDINAL,
    clock,
)

FOLDER = REVIEW / "edits"


def sheet(root, act):
    name, en, start = ACTS[act - 1]
    shots = [s for s in FILM.values() if s.chapter == act]
    index = [[s.first, (s.first + s.last) // 2, s.last] for s in shots]
    cell, gap, side, top = 492, 12, 322, 208
    row = cell // 2 + gap
    width = side + cell * 3 + 2 * gap + 46
    bottom = top + len(shots) * row
    height = bottom + 96
    lines = headings(
        width,
        height,
        "第" + ORDINAL[act - 1] + "章　" + name,
        "正片剪接点",
        f"{clock(start)}  —  {clock(shots[-1].end)}    /    24 FPS",
    )
    for i, t in enumerate(["首帧", "中帧", "末帧"]):
        lines.append(
            text(
                t,
                side + i * (cell + gap),
                top - 27,
                27,
                GOLD,
                "start",
                face=FONT,
                tracking=3,
            )
        )
    lines.append(
        text("镜号与时码", 46, top - 27, 26, GOLD, "start", face=FONT, tracking=3)
    )
    for i, s in enumerate(shots):
        y = top + i * row
        if i:
            lines.append(rect(46, y - 6, 241, 1, "49635b"))
        lines += [
            text(f"{s.order:02}", 46, y + 48, 28, GOLD, "start", face=MONO),
            text(f"{s.seconds} 秒", 284, y + 48, 23, BLUE, "end", face=SANS),
            text(s.title, 45, y + 110, 38, IVORY, "start", face=FONT, tracking=2),
            text("入", 46, y + 165, 21, BLUE, "start", face=SANS),
            text("末", 46, y + 207, 21, BLUE, "start", face=SANS),
            text(tag(s.first), 97, y + 165, 23, IVORY, "start", face=MONO),
            text(tag(s.last), 97, y + 207, 23, IVORY, "start", face=MONO),
        ]
    lines += [
        rect(46, bottom + 16, width - 92, 1, "49635b"),
        text(
            "末帧为这一镜最后一格，下一格切入下一镜。",
            46,
            bottom + 63,
            21,
            BLUE,
            "start",
            face=SANS,
        ),
        text(
            "QINGMING     /     2160 × 1080",
            width - 46,
            bottom + 63,
            19,
            BLUE,
            "end",
            face=MONO,
        ),
    ]
    plate = root / "type.png"
    jobs([(plate, width, height, lines)])
    origin = start * FPS + 1
    choose = "+".join(f"eq(n\\,{f - origin})" for seq in index for f in seq)
    layout = (
        f"[1:v]select={choose},setpts=N/(24*TB),"
        f"scale={cell}:{cell // 2}:flags=area:in_color_matrix=bt709:in_range=tv:out_range=pc,"
        f"format=rgb24,setsar=1,tile=3x{len(shots)}:padding={gap}:color=0x{INK}[steps];"
        f"[0:v][steps]overlay={side}:{top}:format=rgb,format=yuvj444p[page]"
    )
    out = FOLDER / f"{act:02}.jpg"
    dest = root / out.name
    sp.run(
        FF
        + [
            "-i",
            plate,
            "-ss",
            str(start),
            "-t",
            str(shots[-1].end - start),
            "-threads:v",
            "3",
            "-i",
            WEB,
            "-filter_complex",
            layout,
            "-map",
            "[page]",
            "-frames:v",
            "1",
            "-q:v",
            "2",
            dest,
        ],
        check=True,
    )
    demand(dest.is_file() and dest.stat().st_size > 80000, out)
    dest.replace(out)
    print("EDIT", act, name, len(shots), len(shots) * 3, "frames", flush=True)
    return dict(
        chapter=act, file=str(out.relative_to(REVIEW)), sha256=sha(out), positions=index
    )


def inspect():
    FOLDER.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        data = [sheet(Path(tmp), k) for k in range(1, len(ACTS) + 1)]
    save(REVIEW / "edits.json", dict(source=sha(WEB), sheets=data))


if __name__ == "__main__":
    inspect()
