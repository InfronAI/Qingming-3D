"""A time-locked, same-crop comparison. Never interpolate the slow motion."""

import subprocess as sp
import sys, json
from lettering import text, rect, jobs, MONO, HEAVY
from story import FILM
from production import ROOT, REVIEW, save, sha

DEST = ROOT / "review/oars-in-motion.mp4"
WORK = ROOT / "work/comparison"
before = ROOT.parent / "0.2/output/Rainbow-Bridge.mp4"
cut = FILM["hull"]
first = cut.origin
count = cut.count
old_record = ROOT / "review/sweeps-before.json"
dark = "0b2124"
ink = "fcf2d8"
ochre = "eba85c"
pale = "abccc4"


def captions():
    bad = set(
        i
        for r in json.loads(old_record.read_text())
        for i in r["tip_over_5cm"]
        if first <= i < first + count
    )
    page = [
        rect(0, 0, 2160, 112, dark),
        rect(0, 0, 1080, 6, "a65f3f"),
        rect(1080, 0, 1080, 6, "85b9b1"),
    ]
    for shift, title, version, colour in [
        (0, "原片", "0.2", ochre),
        (1080, "修复后", "0.4", pale),
    ]:
        page.extend(
            [
                text(
                    title,
                    shift + 42,
                    77,
                    52,
                    ink,
                    "start",
                    tracking=4,
                    face="SongtiSC-Bold",
                ),
                text(
                    "V" + version,
                    shift + 1032,
                    76,
                    32,
                    colour,
                    "end",
                    face=MONO,
                    tracking=3,
                ),
            ]
        )
    overlays = [(WORK / "heading.png", 2160, 112, page)]
    for step in (0, 1, 2):
        for f in [298] if step == 2 else range(first, first + count):
            k = len(overlays) - 1
            shade = ochre if f in bad else pale
            pace = ("原速", "慢放", "定格")[step]
            note = ("1×", "1/4×", "")[step]
            span = (f - first) / (count - 1)
            content = [
                rect(0, 0, 2160, 106, dark),
                rect(42, 19, 2076, 3, "355050"),
                rect(42, 18, 2076 * span, 5, pale),
            ]
            for i in sorted(bad):
                content.append(
                    rect(
                        round(42 + 2076 * (i - first) / (count - 1)) - 2,
                        13,
                        5,
                        16,
                        ochre,
                    )
                )
            pos = cut.start + (f - first) / 24
            content.extend(
                [
                    text(pace, 42, 80, 39, ink, "start", face=HEAVY, tracking=2),
                    text(note, 171, 80, 35, pale, "start", face=MONO),
                    text(
                        "船桨动作对照　·　正片时码",
                        1080,
                        79,
                        34,
                        ink,
                        tracking=4,
                        face=HEAVY,
                    ),
                    text(
                        f"{int(pos) // 60:02d}:{pos % 60:06.3f}",
                        1662,
                        80,
                        34,
                        ink,
                        "start",
                        face=MONO,
                    ),
                    text(
                        "F " + format(cut.first + f - first, "04d"),
                        2117,
                        80,
                        34,
                        shade,
                        "end",
                        face=MONO,
                    ),
                ]
            )
            overlays.append((WORK / f"base-{k:03d}.png", 2160, 106, content))
    jobs(overlays)


def compare(study=False):
    captions()
    after = ROOT / ("output/Rainbow-Bridge.mp4" if study else "output/Qingming.mp4")
    start = (first - 1) // 24 if study else cut.start
    trim = "trim=end_frame=96,settb=1/24,setpts=N,"
    standard = "crop=1440:1080:x=max(0\\,718-5.04*n):y=0,scale=1080:810:flags=lanczos:out_color_matrix=bt709,format=yuv420p"
    # Only the proof reel repeats frames. Its fourfold slow-down consists
    # of exact holds, with no motion synthesis, flow or blended fields.
    graph = (
        f"[0:v]{trim}{standard}[old];[1:v]{trim}{standard}[new];"
        "[old][new]hstack=2:shortest=1,drawbox=x=1078:y=0:w=4:h=810:color=0x0c2426:t=fill,"
        "split=3[run][review][still];[review]settb=1/24,setpts=N*4,fps=24,tpad=stop_mode=clone:stop=5,trim=end_frame=384[slow];"
        "[still]trim=start_frame=57:end_frame=58,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop=47[hold];"
        "[run][slow][hold]concat=n=3:v=1:a=0,settb=1/24,setpts=N,setsar=1[images];"
        "[2:v]scale=iw:ih:out_color_matrix=bt709,format=yuv420p,tpad=stop_mode=clone:stop=527[top];"
        "[3:v]scale=iw:ih:out_color_matrix=bt709,format=yuv420p,split=3[x][y][z];"
        "[x]trim=end_frame=96,settb=1/24,setpts=N[m];"
        "[y]trim=start_frame=96:end_frame=192,settb=1/24,setpts=N*4,fps=24,tpad=stop_mode=clone:stop=5,trim=end_frame=384[n];"
        "[z]trim=start_frame=192:end_frame=193,settb=1/24,setpts=N,tpad=stop_mode=clone:stop=47[o];"
        "[m][n][o]concat=n=3:v=1:a=0,settb=1/24,setpts=N[bottom];"
        "[top][images][bottom]vstack=3:shortest=1,setsar=1[v]"
    )
    path = WORK / "rowers.mp4"
    # Never carry the source movie's 70-second chapter track into the
    # demonstration. AVFoundation derives duration from the longest track.
    meta = WORK / "oar-proof.ffmeta"
    meta.write_text(
        ";FFMETADATA1\ntitle=船桨动作对照 · 清明上河图\n"
        + "".join(
            f"[CHAPTER]\nTIMEBASE=1/24\nSTART={a}\nEND={b}\ntitle={name}\n"
            for a, b, name in (
                (0, 96, "原速"),
                (96, 480, "四分之一速"),
                (480, 528, f"定格 · 正片第 {cut.first + 57} 帧"),
            )
        )
    )
    sp.run(
        [
            "ffmpeg",
            "-nostdin",
            "-hide_banner",
            "-v",
            "error",
            "-y",
            "-filter_complex_threads",
            "2",
            "-ss",
            "10",
            "-t",
            "4",
            "-threads",
            "2",
            "-i",
            str(before),
            "-ss",
            str(start),
            "-t",
            "4",
            "-threads",
            "3",
            "-i",
            str(after),
            "-framerate",
            "24",
            "-i",
            str(WORK / "heading.png"),
            "-framerate",
            "24",
            "-i",
            str(WORK / "base-%03d.png"),
            "-f",
            "ffmetadata",
            "-i",
            str(meta),
            "-map_metadata",
            "4",
            "-map_chapters",
            "4",
            "-filter_complex",
            graph,
            "-map",
            "[v]",
            "-an",
            "-force_key_frames",
            "0,4,20",
            "-c:v",
            "libx264",
            "-threads",
            "4",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "13",
            "-preset",
            "veryfast",
            "-color_primaries",
            "bt709",
            "-colorspace",
            "bt709",
            "-color_trc",
            "iec61966-2-1",
            "-movflags",
            "+faststart",
            "-r",
            "24",
            str(path),
        ],
        check=True,
    )
    n = sp.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=nb_frames",
            "-of",
            "csv=p=0",
            str(path),
        ],
        text=True,
    ).strip()
    if int(n) != 528:
        raise ValueError(n)
    info = json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_streams",
                "-show_chapters",
                "-of",
                "json",
                str(path),
            ]
        )
    )
    if len(info["chapters"]) != 3 or any(
        float(s["duration"]) != 22 for s in info["streams"]
    ):
        raise ValueError("Check comparison reel timecode")
    path.replace(DEST)
    save(
        REVIEW / "oar-match.json",
        dict(
            left=sha(before),
            right=sha(after),
            proof=sha(DEST),
            frames=528,
            rate=24,
            study=study,
            from_second=start,
            feature=[cut.first, cut.last],
            freeze=cut.first + 57,
        ),
    )
    print(DEST, n, flush=True)


if __name__ == "__main__":
    compare("--study" in sys.argv)
