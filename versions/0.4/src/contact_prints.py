"""Contact sheets and frame grabs, drawn only from the actual prints."""

from pathlib import Path
import subprocess as sp
import tempfile
from production import WORK, REVIEW, OUTPUT, save, demand, sha
from story import FILM, ACTS, LENGTH, FPS, WIDTH
from printing import WEB
from lettering import jobs, text, rect, SANS, MONO
from margins import MARGINS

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


def clock(t):
    return f"{t // 60:02}:{t % 60:02}"


def headings(width, height, label, sub, detail):
    return [
        rect(0, 0, width, height, INK),
        rect(0, 0, width, 128, IVORY),
        text("清明上河图", 46, 87, 64, INK, "start", face=FONT, tracking=6),
        rect(417, 39, 2, 53, "b7ab95"),
        text(label, 455, 81, 40, RUST, "start", face=FONT, tracking=5),
        text(sub, width - 43, 59, 25, INK, "end", face=SANS, tracking=2),
        text(detail, width - 43, 96, 20, "776047", "end", face=MONO, tracking=1.1),
    ]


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


# Frame choices are one-based, counted locally within each shot.
PICKS = dict(
    brook=126,
    train=86,
    hoof=66,
    hamlet=35,
    copse=88,
    sedan=118,
    retinue=68,
    byway=33,
    inlet=118,
    rope=37,
    plank=82,
    stack=87,
    tally=53,
    tables=80,
    moored=41,
    rigging=67,
    cable=82,
    pull=79,
    reach=94,
    tow=66,
    hull=58,
    street=90,
    look=53,
    bow=71,
    coil=31,
    scroll=24,
    haul=59,
    step=61,
    align=75,
    belly=66,
    out=72,
    relief=60,
    wake=70,
    part=61,
    landing=100,
    barrow=43,
    inn=27,
    balcony=39,
    bend=62,
    canopy=66,
    cartroad=83,
    crossroad=82,
    screen=96,
    footbridge=49,
    tower=51,
    outside=93,
    inside=64,
    wine=76,
    counter=71,
    chairs=77,
    stalls=82,
    well=98,
    pail=69,
    avenue=162,
)
PANEL = [
    "train",
    "sedan",
    "byway",
    "plank",
    "stack",
    "pull",
    "hull",
    "scroll",
    "haul",
    "barrow",
    "inn",
    "cartroad",
    "footbridge",
    "tower",
    "outside",
    "wine",
    "pail",
    "avenue",
]
assert list(PICKS) == list(FILM) and all(
    0 < f <= FILM[s].count for s, f in PICKS.items()
)


def frame(slug):
    return FILM[slug].first + PICKS[slug] - 1


def grab(movie, t, target, w=672):
    """Decode the closest previous key and select a presentation frame."""
    source = ["-i", str(movie)]
    filt = []
    if t:
        block, k = divmod(t - 1, FPS)
        source = ["-ss", str(block)] + source
        filt = [
            f"select=eq(n\\,{k})",
            f"scale={w}:{w // 2}:flags=lanczos:in_color_matrix=bt709:in_range=tv:out_color_matrix=bt601:out_range=pc",
        ]
    else:
        filt = [f"scale={w}:{w // 2}:flags=lanczos:out_color_matrix=bt601:out_range=pc"]
    filt += ["format=yuvj444p", "setsar=1"]
    target.parent.mkdir(parents=True, exist_ok=True)
    sp.run(
        FF
        + source
        + [
            "-map",
            "0:v:0",
            "-vf",
            ",".join(filt),
            "-q:v",
            "2",
            "-frames:v",
            "1",
            str(target),
        ],
        check=True,
    )
    demand(target.stat().st_size > 12000, target)


def frames(draft=False, force=False):
    view = WORK / "web" if draft else REVIEW
    cards = view / "stills"
    if not draft:
        demand(WEB.is_file(), WEB)
    from negatives import read

    if not draft:
        proof = REVIEW / "stills.json"
        prev = read(proof) if proof.exists() and not force else {}
        sd = sha(WEB)
        if (
            prev.get("file") == sd
            and prev.get("frames") == PICKS
            and all(
                (view / k).is_file() and sha(view / k) == x
                for k, x in prev["files"].items()
            )
        ):
            return
    for slug, s in FILM.items():
        f = frame(slug)
        dest = cards / (slug + ".jpg")
        if draft:
            if dest.exists() and not force:
                continue
            if s.bridge:
                grab(OUTPUT / "Rainbow-Bridge.mp4", s.origin + PICKS[slug] - 1, dest)
            else:
                options = sorted((WORK / "boards").glob(slug + "-*.png"))
                stills = [
                    o
                    for o in options
                    if not (slug == "cable" and o.stem.endswith("0060"))
                ]
                nearest = min(
                    stills, key=lambda p: abs(int(p.stem.split("-")[-1]) - PICKS[slug])
                )
                grab(nearest, None, dest)
        else:
            grab(WEB, f, dest, 768)
        print("STILL", s.order, slug, f, flush=True)
    main = FILM["scroll"]
    grab(
        OUTPUT / "Rainbow-Bridge.mp4" if draft else WEB,
        (main.origin if draft else main.first) + PICKS["scroll"] - 1,
        view / "cover.jpg",
        WIDTH,
    )
    if not draft:
        files = [view / "cover.jpg", *[cards / (s + ".jpg") for s in PICKS]]
        save(
            proof,
            dict(
                file=sd,
                frames=PICKS,
                absolute={s: frame(s) for s in PICKS},
                files={str(x.relative_to(view)): sha(x) for x in files},
            ),
        )


# At this size the sheets are legible at phone width when zoomed to
# one column. Position the rasters with FFmpeg, leave the type vector
# until the last pass. No labels or borders are ever burnt into the movie.
def montage(out, width, height, layers, pictures):
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=WORK) as scratch:
        root = Path(scratch)
        base = root / "sheet.png"
        jobs([(base, width, height, layers)])
        args = ["-i", str(base)]
        steps = ["[0:v]format=rgba[page0]"]
        for n, (path, x, y, size) in enumerate(pictures):
            demand(path.is_file(), path)
            args += ["-threads", "1", "-i", str(path)]
            steps += [
                f"[{n + 1}:v]scale={size}:{size // 2}:flags=lanczos:in_range=pc:out_range=pc,setsar=1,format=rgba[p{n}]"
            ]
        # xstack with a transparent background keeps text in the gutters intact.
        layout = "|".join(f"{x}_{y}" for _, x, y, _ in pictures)
        steps += [
            "".join(f"[p{i}]" for i in range(len(pictures)))
            + f"xstack=inputs={len(pictures)}:layout={layout}:fill=black@0[photographs]",
            "[page0][photographs]overlay=0:0:format=rgb,format=yuvj444p[print]",
        ]
        dest = root / out.name
        sp.run(
            FF
            + args
            + [
                "-filter_complex",
                ";".join(steps),
                "-map",
                "[print]",
                "-frames:v",
                "1",
                "-q:v",
                "2",
                str(dest),
            ],
            check=True,
        )
        demand(dest.stat().st_size > 100000, dest)
        dest.replace(out)


TEXTS = [
    ("溪桥外，驴队上路。", "轿子从柳下经过。"),
    ("河埠上有人卸货。", "一根长纤牵向岸柳。"),
    ("长橹分水，桅杆放低。", "船头探入桥影。"),
    ("岸上人群散开。", "独轮车经过脚店。"),
    ("沿街过一座平桥。", "城门里走出驼队。"),
    ("正店前车轿往来。", "井边又提起一桶水。"),
]
ORDINAL = "一二三四五六"


def panorama(home):
    side, top, cell, gap, pitch = 368, 168, 568, 12, 364
    w = side + cell * 3 + gap * 2 + 46
    h = top + pitch * 6 + 10
    layers = headings(
        w,
        h,
        "六章选帧",
        "从郊外的小桥到城内的井台",
        "05:00    /    54 SHOTS    /    24 FPS",
    )
    pictures = []
    for row, (chapter, en, start) in enumerate(ACTS):
        y = top + row * pitch
        end = ACTS[row + 1][2] if row < 5 else LENGTH
        layers += [
            text(
                "第" + ORDINAL[row] + "章",
                46,
                y + 43,
                24,
                GOLD,
                "start",
                face=SANS,
                tracking=4,
            ),
            text(chapter, 44, y + 116, 48, IVORY, "start", face=FONT, tracking=4),
            text(
                f"{clock(start)}  —  {clock(end)}",
                47,
                y + 163,
                21,
                BLUE,
                "start",
                face=MONO,
            ),
            text(TEXTS[row][0], 46, y + 226, 24, IVORY, "start", face=SANS),
            text(TEXTS[row][1], 46, y + 265, 24, IVORY, "start", face=SANS),
        ]
        if row:
            layers.append(rect(46, y - 19, w - 92, 1, "48605a"))
        for col, s in enumerate(PANEL[3 * row : 3 * row + 3]):
            left = side + col * (cell + gap)
            shot = FILM[s]
            demand(shot.chapter == row + 1, s)
            pictures.append((home / f"stills/{s}.jpg", left, y, cell))
            layers += [
                text(
                    f"{shot.order:02d}", left + 1, y + 321, 21, GOLD, "start", face=MONO
                ),
                text(
                    shot.title,
                    left + 51,
                    y + 322,
                    24,
                    IVORY,
                    "start",
                    face=SANS,
                    tracking=3,
                ),
                text(
                    tag(frame(s)), left + cell - 4, y + 321, 20, BLUE, "end", face=MONO
                ),
            ]
    dest = home / "story.jpg"
    montage(dest, w, h, layers, pictures)
    return dest


def pair_lines(phrase, n=20):
    if len(phrase) <= n:
        return [phrase]
    p = next((j for j in range(n, n // 2, -1) if phrase[j - 1] in "，。）、”"), n)
    if phrase[p] in "，。）、”":
        p += 1
    demand(len(phrase[p:]) <= n, (phrase, p))
    return [phrase[:p], phrase[p:]]


def comparison(home, number):
    chapter, en, start = ACTS[number - 1]
    group = [s for s in FILM.values() if s.chapter == number]
    side, top, cell, gap, pitch = 46, 211, 704, 16, 388
    col = side + 2 * cell + gap + 40
    w = col + 556
    h = top + pitch * len(group) + 59
    layers = headings(
        w,
        h,
        "第" + ORDINAL[number - 1] + "章　" + chapter,
        "宋本局部与三维分镜",
        f"{clock(start)}  —  {clock(group[-1].end)}    /    {len(group):02d} SHOTS",
    )
    for x, t in (
        (side, "画中所见"),
        (side + cell + gap, "正片选帧"),
        (col, "从画面到动作"),
    ):
        layers += [text(t, x, 185, 28, GOLD, "start", face=FONT, tracking=3)]
    pictures = []
    for r, shot in enumerate(group):
        s = shot.slug
        y = top + r * pitch
        if r:
            layers.append(rect(side, y - 18, w - 2 * side, 1, "48605a"))
        pictures += [
            (REVIEW / f"scroll/{s}.jpg", side, y, cell),
            (home / f"stills/{s}.jpg", side + cell + gap, y, cell),
        ]
        layers += [
            text(f"{shot.order:02d}", col, y + 46, 28, GOLD, "start", face=MONO),
            text(
                shot.title, col + 66, y + 47, 38, IVORY, "start", face=FONT, tracking=3
            ),
            text(tag(frame(s)), w - 46, y + 45, 22, BLUE, "end", face=MONO),
        ]
        for i, (label, copy) in enumerate(zip(["原卷", "推演"], MARGINS[s][:2])):
            yy = y + 102 + i * 136
            layers.append(
                text(label, col, yy, 22, GOLD, "start", face=SANS, tracking=5)
            )
            for j, line in enumerate(pair_lines(copy)):
                layers.append(
                    text(line, col, yy + 41 + j * 37, 24, IVORY, "start", face=SANS)
                )
    layers += [
        rect(side, h - 66, w - 2 * side, 1, "48605a"),
        text(
            "北宋　张择端《清明上河图》卷　故宫博物院藏　｜　图版取自维基共享资源",
            side,
            h - 24,
            21,
            BLUE,
            "start",
            face=SANS,
        ),
        text(
            "时码为分、秒、帧　·　每秒 24 帧",
            w - 46,
            h - 24,
            21,
            BLUE,
            "end",
            face=SANS,
        ),
    ]
    dest = home / "sequence" / f"{number:02d}.jpg"
    montage(dest, w, h, layers, pictures)
    return dest


def sheets(draft=False):
    from scrollbook import details

    details()
    home = WORK / "web" if draft else REVIEW
    products = [panorama(home)]
    print("TABLE", products[0], flush=True)
    for n in range(1, len(ACTS) + 1):
        products.append(comparison(home, n))
        print("PAIR", products[-1], flush=True)
    if not draft:
        save(
            REVIEW / "sequence.json",
            dict(
                stills=sha(REVIEW / "stills.json"),
                plates=sha(REVIEW / "scroll.json"),
                overview=PANEL,
                frames={k: frame(k) for k in PICKS},
                files={str(p.relative_to(home)): sha(p) for p in products},
            ),
        )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--draft", action="store_true")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--stills-only", action="store_true")
    args = parser.parse_args()
    frames(args.draft, args.force)
    if not args.stills_only:
        sheets(args.draft)
