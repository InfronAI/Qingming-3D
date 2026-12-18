"""Camera contact prints, made from the encoded files.

The chapter overview uses three handpicked stills in each row. In the
technical sheets each row brackets one shot with its first and last frame.
"""

from pathlib import Path
import subprocess as sp
import tempfile
from production import WORK, REVIEW, save, demand, sha
from story import FILM, ACTS, LENGTH, FPS, ROOT
from printing import WEB
from lettering import jobs, text, rect, SANS, MONO
from projection import FOLDER, PREVIS, rows

IVORY = "f1ebdc"
INK = "18332d"
GOLD = "f0c27d"
BLUE = "b6ccc4"
RUST = "a03a23"
FONT = "SongtiSC-Bold"
FF = [
    "ffmpeg",
    "-v",
    "error",
    "-xerror",
    "-nostdin",
    "-y",
    "-threads",
    "2",
    "-filter_threads",
    "2",
    "-filter_complex_threads",
    "2",
]
SHEETS = REVIEW / "sequence"
PICKS = [
    "willow",
    "sign",
    "brush",
    "reveal",
    "launch",
    "aloft",
    "snap",
    "choice",
    "caught",
    "hull",
    "scroll",
    "belly",
    "rescue",
    "recognize",
    "sew",
    "return",
    "embrace",
    "home",
]


def clock(t):
    return f"{t // 60:02}:{t % 60:02}"


def headings(width, height, label, sub, detail):
    return [
        rect(0, 0, width, height, INK),
        rect(0, 0, width, 128, IVORY),
        text("纸燕过虹桥", 46, 87, 64, INK, "start", tracking=6),
        rect(417, 39, 2, 53, "b7ab95"),
        text(label, 455, 81, 40, RUST, "start", face=FONT, tracking=5),
        text(sub, width - 43, 59, 25, INK, "end", face=SANS, tracking=2),
        text(detail, width - 43, 96, 20, "776047", "end", face=MONO, tracking=1.1),
    ]


def compose(root, dest, pattern, letters, metadata, n, cell=554):
    # Each row is exactly three photographic prints.
    pitch = cell // 2 + 8
    ox, oy = 354, 162
    w = ox + cell * 3 + 16 + 34
    h = oy + n * pitch + 26
    base = root / (dest.stem + "-paper.png")
    jobs([(base, w, h, headings(w, h, *metadata) + letters)])
    body = (
        f"[1:v]scale={cell}:{cell // 2}:flags=lanczos,format=rgb24,"
        f"tile=3x{n}:padding=8:color=0x{INK}[stills];"
        f"[0:v][stills]overlay=x={ox}:y={oy}:format=rgb,format=yuvj444p[out]"
    )
    temp = root / dest.name
    sp.run(
        FF
        + [
            "-i",
            str(base),
            "-framerate",
            "24",
            "-start_number",
            "1",
            "-i",
            str(pattern),
            "-filter_complex",
            body,
            "-map",
            "[out]",
            "-frames:v",
            "1",
            "-q:v",
            "2",
            str(temp),
        ],
        check=True,
    )
    demand(temp.is_file() and temp.stat().st_size > 15000, dest)
    dest.parent.mkdir(exist_ok=True, parents=True)
    temp.replace(dest)


def headings_by_row(labels, cell=554):
    layers = []
    for i, (idx, title, span, sub) in enumerate(labels):
        top = 162 + i * (cell // 2 + 8)
        layers += [
            text(idx, 46, top + 60, 23, GOLD, "start", face=SANS, tracking=3.1),
            text(
                title,
                43,
                top + 134,
                46,
                IVORY,
                "start",
                face=FONT,
                tracking=4,
                maxWidth=290,
            ),
            text(span, 46, top + 191, 24, BLUE, "start", face=MONO),
            text(
                sub,
                46,
                top + 233,
                20,
                BLUE,
                "start",
                face=SANS,
                tracking=1.4,
                maxWidth=275,
            ),
        ]
        if i + 1 < len(labels):
            layers.append(rect(43, top + cell // 2 + 3, 269, 1, "567167"))
    return layers


def book(preview=False):
    directory = PREVIS / "stills" if preview else FOLDER
    names = {s["slug"]: ROOT / s["picture"] for s in rows(directory)}
    out = PREVIS if preview else REVIEW
    labels = []
    for i, (z, en, a) in enumerate(ACTS):
        b = ACTS[i + 1][2] if i + 1 < len(ACTS) else LENGTH
        shots = [s for s in FILM.values() if s.chapter == i + 1]
        labels.append(
            (
                "第" + ("一二三四五六"[i]) + "章",
                z,
                clock(a) + " – " + clock(b),
                f"镜 {shots[0].order:02} – {shots[-1].order:02}",
            )
        )
    with tempfile.TemporaryDirectory(dir=WORK) as folder:
        folder = Path(folder)
        for i, k in enumerate(PICKS, 1):
            demand(FILM[k].chapter == (i - 1) // 3 + 1, k)
            (folder / f"art{i:02}.jpg").symlink_to(names[k])
        compose(
            folder,
            out / "story.jpg",
            folder / "art%02d.jpg",
            headings_by_row(labels),
            (
                "六章选帧",
                "汴河　·　三维动画短片",
                "05:00     /     24 fps     /     2160 × 1080",
            ),
            len(labels),
        )
    print("COMPOSED", out / "story.jpg", flush=True)


def sheets(movie=WEB, chapters=None, out=SHEETS):
    # Select by frame index to avoid timecode rounding at a hard cut.
    wanted = chapters or list(range(1, len(ACTS) + 1))
    gallery = rows()
    results = []
    for i in wanted:
        group = [s for s in gallery if s["chapter"] == i]
        groups = [group] if len(group) <= 10 else [group[:10], group[10:]]
        for selected in groups:
            start = selected[0]["start"]
            ids = []
            labels = []
            for row in selected:
                ids += [row["first"], row["frame"], row["last"]]
                span = clock(row["start"]) + " – " + clock(row["end"])
                labels.append(
                    (
                        f"镜 {row['number']}",
                        row["name"],
                        span,
                        f"{row['first']:04}  ·  {row['frame']:04}  ·  {row['last']:04}",
                    )
                )
            first, last = selected[0]["number"], selected[-1]["number"]
            demand(ids == sorted(set(ids)), ids)
            plate = out / f"{first}-{last}.jpg"
            with tempfile.TemporaryDirectory(dir=WORK) as folder:
                folder = Path(folder)
                pattern = folder / "still%03d.png"
                expr = "+".join(f"eq(n\\,{k - 1 - start * FPS})" for k in ids)
                vf = f"select={expr},scale=554:277:flags=lanczos:in_color_matrix=bt709,format=rgb24"
                sp.run(
                    FF
                    + [
                        "-ss",
                        str(start),
                        "-i",
                        str(movie),
                        "-an",
                        "-frames:v",
                        str(len(ids)),
                        "-vf",
                        vf,
                        "-fps_mode",
                        "passthrough",
                        "-threads",
                        "2",
                        "-compression_level",
                        "1",
                        str(pattern),
                    ],
                    check=True,
                )
                demand(len(list(folder.glob("still*.png"))) == len(ids), plate)
                compose(
                    folder,
                    plate,
                    pattern,
                    headings_by_row(labels),
                    (
                        ACTS[i - 1][0],
                        "首帧　　／　　选帧　　／　　末帧",
                        f"{first} – {last}     /     24 fps     /     2160 × 1080",
                    ),
                    len(selected),
                )
            print("SEQUENCE", first, last, flush=True)
            results.append(
                dict(file=str(plate.relative_to(ROOT)), frames=ids, sha256=sha(plate))
            )
    save(out / "index.json", dict(source=sha(movie), pictures=results))


if __name__ == "__main__":
    book()
    sheets()
    if (WORK / "tailor/before/first-flight.mp4").exists():
        from repair_print import card

        card(release=True)
