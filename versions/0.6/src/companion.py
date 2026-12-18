"""An optional, vertically paired reading of the finished film and the
source. The main image remains uncropped and in continuous real time.
One static letterpress plate per cut, composited by FFmpeg after grading.
"""

import argparse
import subprocess as sp
import tempfile
import time
from pathlib import Path
import cv2
import numpy as np

from production import ROOT, OUTPUT, REVIEW, WORK, demand, exclusive, save, sha, token
from negatives import read
from story import FILM, ACTS, FPS, LENGTH, LAST
from printing import WEB, SPACE
from checks import structure
from small_print import audio_hash, MAX_BYTES
from lettering import jobs, text, rect, MONO, SANS
from contact_prints import FONT, GOLD, IVORY, INK, ORDINAL, RUST, clock
from scrollbook import details, window, EDGE, DETAIL, LOG
from parallel_text import LINES
import deliver as lab

BOOK = OUTPUT / "Qingming-Scroll.mp4"
REPORT = REVIEW / "reading-print.json"
TMP = WORK / "reader"
W, H, TOP, PAINT = 1080, 1920, 156, 944
RAIL = (126, 1666, 828, 40)
SIZE = (W, H)
CUT = (W, W // 2, 0, TOP)
LEAF = (W, W // 2, 0, PAINT)
FF = [*lab.COMMON, "-xerror", "-filter_threads", "2", "-filter_complex_threads", "2"]
cv2.setNumThreads(1)


def index_box(s):
    x, y, w, h = window(s.slug)
    start, stop = EDGE
    x0, y0, span, hh = RAIL
    a = x0 + round((x - start) / (stop - start) * span)
    b = x0 + round((x + w - start) / (stop - start) * span)
    demand(x0 <= a < b <= x0 + span, s.slug)
    return a, b


def ink(s):
    """All geometric inputs use top-left registration in the 9:16 raster."""
    start, end = index_box(s)
    chapter = ACTS[s.chapter - 1][0]
    label = "第" + ORDINAL[s.chapter - 1] + "章"
    action, source = LINES[s.slug]
    layers = [
        rect(0, 0, W, H, IVORY),
        rect(0, TOP, W, PAINT - TOP, INK),
        rect(47, 30, 51, 92, RUST, 4),
        text("汴", 72, 69, 37, "fff4d9", face=FONT),
        text("河", 72, 109, 37, "fff4d9", face=FONT),
        text("清明上河图", 119, 99, 63, INK, "start", face=FONT, tracking=6),
        text(label, 783, 94, 34, RUST, "end", face=SANS, tracking=4),
        text(chapter, 1035, 98, 49, INK, "end", face=FONT, tracking=5),
        text(f"{s.order:02d}", 49, 799, 49, GOLD, "start", face=MONO),
        rect(142, 753, 2, 52, "668176"),
        text(s.title, 178, 800, 64, IVORY, "start", face=FONT, tracking=6),
        text(
            clock(s.start) + " – " + clock(s.end),
            1030,
            794,
            34,
            "d1d7c2",
            "end",
            face=MONO,
        ),
        text("推演", 48, 887, 36, GOLD, "start", face=SANS, tracking=6),
        rect(142, 855, 2, 38, "668176"),
        text(action, 178, 888, 44, IVORY, "start", face=SANS, maxWidth=855),
        text("原卷", 48, 1583, 36, RUST, "start", face=SANS, tracking=6),
        rect(142, 1550, 2, 38, "a59475"),
        text(source, 178, 1584, 44, INK, "start", face=SANS, maxWidth=855),
        text("卷尾", 47, 1698, 30, "5c5444", "start", face=SANS, tracking=1),
        text("卷首", 1035, 1698, 30, "5c5444", "end", face=SANS, tracking=1),
        rect(47, 1768, 986, 2, "cfc2aa"),
        text(
            "北宋　张择端《清明上河图》卷",
            46,
            1837,
            34,
            INK,
            "start",
            face=FONT,
            tracking=2,
        ),
        text("故宫博物院藏", 1033, 1836, 32, INK, "end", face=SANS, tracking=3),
        text(
            "宋本局部取自维基共享资源",
            48,
            1884,
            27,
            "6e6554",
            "start",
            face=SANS,
            tracking=1,
        ),
        text(
            "卷轴自右向左展开", 1034, 1884, 27, "6e6554", "end", face=SANS, tracking=1
        ),
    ]
    for c in range(6):
        layers.append(
            rect(
                c * 180,
                147,
                176 if c < 5 else 180,
                9,
                RUST if s.chapter == c + 1 else "d4cbb7",
            )
        )
    for yy in [1653, 1711]:
        layers.append(rect(start - 5, yy, end - start + 10, 8, RUST))
    return layers


def compose(where, items):
    # Make one opaque card for each duration in the concat list. There
    # are no temporal filters on the 24 fps feature, only on the cards.
    jobs([(where / f"t{s.order}.png", W, H, ink(s)) for s in items])
    x, y, w, h = RAIL
    for s in items:
        a, b = index_box(s)
        layers = [
            "[0:v]format=rgb24[page]",
            f"[1:v]scale={W}:{W // 2}:flags=lanczos:in_range=pc:out_range=pc,setsar=1,format=rgb24[view]",
            f"[2:v]scale={w}:{h}:flags=lanczos:in_range=pc:out_range=pc,setsar=1,format=rgb24[rail]",
            f"[page][view]overlay=0:{PAINT}:format=rgb[base]",
            f"[base][rail]overlay={x}:{y}:format=rgb,"
            + f"drawbox=x={a - 4}:y={y - 5}:w={b - a + 8}:h={h + 10}:color=0x{INK}:t=3,"
            + f"drawbox=x={a - 1}:y={y - 2}:w={b - a + 2}:h={h + 4}:color=0xffffe0:t=4,format=rgb24[out]",
        ]
        sp.run(
            [
                *FF,
                "-threads",
                "1",
                "-i",
                where / f"t{s.order}.png",
                "-threads",
                "1",
                "-i",
                DETAIL / (s.slug + ".jpg"),
                "-threads",
                "1",
                "-i",
                DETAIL / "route.jpg",
                "-filter_complex",
                ";".join(layers),
                "-map",
                "[out]",
                "-frames:v",
                "1",
                "-threads:v",
                "1",
                "-compression_level",
                "2",
                where / f"p{s.order}.png",
            ],
            check=True,
        )
    playlist = where / "cards.ffconcat"
    rows = ["ffconcat version 1.0"]
    for s in items:
        rows.extend(
            [f"file p{s.order}.png", f"option framerate {FPS}", f"duration {s.seconds}"]
        )
    rows.extend([f"file p{items[-1].order}.png", f"option framerate {FPS}"])
    playlist.write_text("\n".join(rows) + "\n")
    return playlist


def encode(src, out, where, items, kbps):
    begin = time.monotonic()
    playlist = where / "cards.ffconcat"
    seek = items[0].start
    length = items[-1].end - seek
    edits = ",".join(str(s.start - seek) for s in items)
    colour = lab.TAG.copy()
    colour[5] = SPACE
    graph = [
        f"[0:v]scale={W}:{W // 2}:flags=lanczos+accurate_rnd:in_range=tv:out_range=tv,setsar=1,format=yuv420p[live]",
        f"[1:v]scale={W}:{H}:in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1,fps={FPS}[notes]",
        f"[notes][live]overlay=0:{TOP}:format=yuv420:shortest=1,format=yuv420p[book]",
    ]
    # Both inputs are local. A trial may start after t=0 while the actual
    # companion copies all soundtrack packets and the six chapter markers.
    subset = ["-ss", str(seek), "-t", str(length)] if seek else []
    stop = (
        ["-t", str(length)]
        if (seek or items[-1].end < LENGTH)
        and int(float(lab.probe(src)["format"]["duration"])) > length
        else []
    )
    params = [
        *FF,
        "-threads",
        "2",
        *subset,
        "-i",
        src,
        "-threads",
        "1",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        playlist,
        "-filter_complex",
        ";".join(graph),
        "-map",
        "[book]",
        *stop,
        "-c:v",
        "libx264",
        "-threads:v",
        lab.THREADS,
        "-profile:v",
        "high",
        "-level:v",
        "4.1",
        "-preset",
        "medium",
        "-b:v",
        f"{kbps}k",
        "-maxrate:v",
        "5300k",
        "-bufsize:v",
        "9500k",
        "-g",
        str(3 * FPS),
        "-keyint_min",
        "1",
        "-force_key_frames",
        edits,
        "-x264-params",
        "open-gop=0:scenecut=0:aq-mode=3:aq-strength=0.82",
        "-pix_fmt",
        "yuv420p",
        "-fps_mode",
        "passthrough",
        *colour,
        "-passlogfile",
        where / "rate",
    ]
    print("CARDS", len(items), "RUN", seek, length, kbps, flush=True)
    sp.run([*params, "-pass", "1", "-an", "-f", "null", "-"], check=True)
    print("PAIR", round(time.monotonic() - begin, 1), flush=True)
    sp.run(
        [
            *params,
            "-pass",
            "2",
            "-map",
            "0:a:0",
            "-c:a",
            "copy",
            "-map_metadata",
            "0",
            "-map_chapters",
            "0",
            "-metadata",
            "title=清明上河图 · 宋本对读",
            "-video_track_timescale",
            lab.FMT,
            "-movflags",
            "+faststart+write_colr",
            out,
        ],
        check=True,
    )
    print(
        "SIZE",
        out.stat().st_size,
        "bytes",
        round(time.monotonic() - begin, 1),
        flush=True,
    )


def gray(inputs, filters, w, h):
    cmd = [
        *FF,
        "-threads:v",
        "2",
        *inputs,
        "-an",
        "-map",
        "0:v:0",
        "-vf",
        filters + f"extractplanes=y,scale={w}:{h}:flags=area,format=gray",
        "-threads:v",
        "1",
        "-fps_mode",
        "passthrough",
        "-f",
        "rawvideo",
        "pipe:1",
    ]
    with sp.Popen(cmd, stdout=sp.PIPE, bufsize=1 << 20) as proc:
        try:
            while True:
                page = proc.stdout.read(w * h)
                if not page:
                    break
                demand(len(page) == w * h, "Incomplete comparison")
                yield np.frombuffer(page, np.uint8).reshape(h, w)
            demand(proc.wait() == 0, "Reader decoder")
        finally:
            if proc.poll() is None:
                proc.stdout.close()
                proc.terminate()
                proc.wait()


def alignment(p, q, section):
    """Check both directions at selected moving pixels in the paired print."""
    result = []
    for i in range(len(p)):
        for j in (i - 1, i + 1):
            if not 0 <= j < len(p):
                continue
            edge = cv2.absdiff(p[i], p[j]) >= 30
            n = int(edge.sum())
            demand(n >= 25, (section, "Too few edge samples", i, n))
            current = q[i][edge].astype(np.float32) - p[i][edge]
            next_one = p[j][edge].astype(np.float32) - p[i][edge]
            error = float(np.linalg.norm(current) / np.linalg.norm(current - next_one))
            proj = float(np.sum(current * next_one) / np.sum(next_one * next_one))
            result.append([i + 1, j - i, n, round(error, 6), round(proj, 6)])
    worst = max(r[-2] for r in result)
    overlap = max(abs(r[-1]) for r in result)
    demand(worst < 0.5 and overlap < 0.25, (section, worst, overlap))
    return dict(pairs=len(p) - 1, worst_ratio=worst, projection=overlap, tests=result)


def compare(src, path, where, items):
    length = items[-1].end - items[0].start
    origin = items[0].start
    original = gray(["-ss", str(origin), "-t", str(length), "-i", src], "", 540, 270)
    paired = gray(["-i", path], "", 540, 960)
    cards = gray(
        ["-start_number", str(items[0].order), "-i", where / "p%d.png"],
        f"scale={W}:{H}:in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p,",
        540,
        960,
    )
    runs = []
    tests = {}
    prev = None
    last = 0
    t = TOP // 2
    y = PAINT // 2
    z = t + 270
    for s in items:
        psnr = []
        plate = next(cards)
        title = []
        folio = []
        margins = []
        x = []
        u = []
        for _ in range(s.count):
            a, b = next(original), next(paired)
            live = b[t:z]
            psnr.append(cv2.PSNR(a, live))
            if prev is not None:
                demand(cv2.norm(live, prev, cv2.NORM_L1) > 0, (s.slug, last))
            prev = live
            title.append(cv2.PSNR(plate[z:y], b[z:y]))
            folio.append(cv2.PSNR(plate[y : y + 270], b[y : y + 270]))
            margins.append(cv2.PSNR(plate[y + 270 :], b[y + 270 :]))
            last += 1
            if s.slug == "hull":
                x.append(a)
                u.append(live.copy())
        if x:
            tests["hull"] = alignment(x, u, s.slug)
        report = dict(
            name=s.slug,
            first=s.first,
            last=s.last,
            average=round(float(np.mean(psnr)), 3),
            min_film=round(min(psnr), 3),
            min_legend=round(min(title), 3),
            min_painting=round(min(folio), 3),
            min_caption=round(min(margins), 3),
        )
        print("COMPARE", s.order, s.slug, *list(report.values())[3:], flush=True)
        demand(
            min(psnr) > 28
            and min(title) > 32
            and min(folio) > 27
            and min(margins) > 32,
            ("Check cut, picture, caption or source detail", report),
        )
        runs.append(report)
    for track in [original, paired, cards]:
        demand(next(track, None) is None, "Extra frames")
    demand(last == length * FPS, "Clock")
    return dict(
        frames=last,
        metric="Minimum and average luma PSNR (dB), 540 px wide",
        film=list(CUT),
        source=list(LEAF),
        shots=runs,
        motion=tests,
    )


def proof(movie, picture, start=0):
    # Same instant as the poster and the chapter comparison.
    from contact_prints import frame

    second, which = divmod(frame("scroll") - 1, FPS)
    sp.run(
        [
            *FF,
            "-ss",
            str(second - start),
            "-i",
            movie,
            "-vf",
            f"select=eq(n\\,{which}),scale={W}:{H}:in_color_matrix=bt709:out_color_matrix=bt601:in_range=tv:out_range=pc,format=yuvj444p",
            "-frames:v",
            "1",
            "-q:v",
            "1",
            picture,
        ],
        check=True,
    )
    demand(picture.stat().st_size > 100000, picture)


def dependencies():
    return dict(
        source=sha(WEB),
        origin=sha(LOG),
        signature=token(
            [
                sha(ROOT / "src" / p)
                for p in [
                    "companion.py",
                    "parallel_text.py",
                    "contact_prints.py",
                    "lettering.py",
                    "metal/Ink.mm",
                    "story.py",
                ]
            ]
        ),
    )


SAMPLE = REVIEW / "reading-sample.jpg"


def verify():
    a = read(REPORT)
    demand(
        a["inputs"] == dependencies()
        and a["file"]["sha256"] == sha(BOOK)
        and a["file"]["frames"] == LAST
        and a["file"]["dimensions"] == list(SIZE)
        and a["sample"] == sha(SAMPLE)
        and a["comparison"]["frames"] == LAST,
        "Refresh companion",
    )
    demand(
        a["comparison"]["motion"]["hull"]["pairs"] == FILM["hull"].count - 1,
        "Motion in vertical film",
    )
    demand(a["audio"] == audio_hash(WEB) == audio_hash(BOOK), "Synchronous AAC")
    for k, r in zip(FILM, a["comparison"]["shots"], strict=True):
        demand(
            k == r["name"]
            and FILM[k].first == r["first"]
            and FILM[k].last == r["last"],
            k,
        )
    return a


def run(test=False):
    details()
    TMP.mkdir(exist_ok=True, parents=True)
    if not test and BOOK.exists() and REPORT.exists() and SAMPLE.exists():
        doc = read(REPORT)
        if (
            doc.get("inputs") == dependencies()
            and sha(BOOK) == doc["file"]["sha256"]
            and sha(SAMPLE) == doc["sample"]
        ):
            verify()
            print("Verified", BOOK)
            return
    src = REVIEW / "progress/to-bridge.mp4" if test else WEB
    items = [s for s in FILM.values() if not test or s.chapter <= 3]
    with tempfile.TemporaryDirectory(dir=TMP) as tmp:
        where = Path(tmp)
        out = where / BOOK.name
        sample = where / SAMPLE.name
        compose(where, items)
        kbps = 2220
        encode(src, out, where, items, kbps)
        if not test and out.stat().st_size >= MAX_BYTES:
            kbps = int(kbps * MAX_BYTES / out.stat().st_size * 0.97)
            encode(src, out, where, items, kbps)
        demand(out.stat().st_size < MAX_BYTES, "Companion size")
        sound = audio_hash(src)
        demand(sound == audio_hash(out), "Match AAC, including first and last packets")
        media = structure(out, SIZE) if not test else {}
        report = compare(src, out, where, items)
        proof(out, sample)
        if test:
            out.replace(TMP / "study.mp4")
            sample.replace(TMP / "study.jpg")
            save(TMP / "study.json", report)
            return
        out.replace(BOOK)
        sample.replace(SAMPLE)
        save(
            REPORT,
            dict(
                inputs=dependencies(),
                file=media,
                sample=sha(SAMPLE),
                audio=sound,
                comparison=report,
                target_kbps=kbps,
            ),
        )
    verify()
    print("COMPANION", BOOK)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--test", action="store_true")
    args = p.parse_args()
    with exclusive("companion"):
        run(args.test)
