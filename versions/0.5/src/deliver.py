"""Reel assembly, timecode, and verification for the film (outside Blender)."""

import json
import os
import shutil
import subprocess as sp
import tempfile
from fractions import Fraction
from pathlib import Path

from dailies import BYTES, finish, product, signature
from production import (
    CUTS,
    EDITION,
    EDL,
    FPS,
    HEIGHT,
    LAST,
    LENGTH,
    OUTPUT,
    REVIEW,
    ROOT,
    WIDTH,
    WORK,
    demand,
    publish,
    save,
    scene_key,
    sha,
    verify_frames,
)

WAV = OUTPUT / "Rainbow-Bridge.wav"
MOVIE = OUTPUT / "Rainbow-Bridge.mp4"
MASTER = OUTPUT / "Rainbow-Bridge.mov"
CUES = OUTPUT / "captions"
TEMP = WORK / "post"

# Keep the display-referred grade. Convert RGB into narrow-range Y'CbCr
# explicitly, so the video never inherits the SD matrix used by some tools.
CONVERT = "scale=iw:ih:flags=lanczos+accurate_rnd+full_chroma_int:in_range=pc:out_range=tv:out_color_matrix=bt709:sws_dither=ed"
TAG = [
    "-colorspace",
    "bt709",
    "-color_primaries",
    "bt709",
    "-color_trc",
    "bt709",
    "-color_range",
    "tv",
    "-chroma_sample_location",
    "left",
]
COMMON = ["ffmpeg", "-hide_banner", "-v", "error", "-nostdin", "-y"]
INPUT = [
    "-f",
    "rawvideo",
    "-video_size",
    f"{WIDTH}x{HEIGHT}",
    "-framerate",
    str(FPS),
    "-pixel_format",
    "bgr48le",
    "-i",
    "pipe:0",
]
THREADS = str(max(1, int(os.getenv("POST_THREADS", "4"))))
FMT = str(1000 * FPS)


def check_sound():
    log = json.loads((REVIEW / "sound.json").read_bytes())
    demand(
        log["scene"] == scene_key() and WAV.is_file() and sha(WAV) == log["mix_sha256"],
        "请先完成 ./make sound",
    )
    for r in log["tracks"]:
        p = OUTPUT / "audio" / r["file"]
        demand(p.is_file() and r["sha256"] == sha(p), f"分轨不完整 {p}")
    return log


def protect(s):
    s = str(s).replace("\\", "\\\\").replace("\n", " ")
    for k in "=;#":
        s = s.replace(k, "\\" + k)
    return s


def metadata(path, slugs):
    title = EDITION["title"]
    info = [
        ";FFMETADATA1",
        "title=" + protect(title),
        "album=汴河 · " + protect(EDITION["id"]),
        "comment=《清明上河图》桥市段三维演绎 · 原创配乐《汴河短引》",
        "genre=Animation",
    ]
    n = 0
    for i, (slug, sec, name, _) in enumerate(EDL):
        if slug in slugs:
            info.extend(
                [
                    "[CHAPTER]",
                    f"TIMEBASE=1/{FPS}",
                    f"START={n}",
                    f"END={n + sec * FPS}",
                    f"title={i + 1:02}  " + protect(name),
                ]
            )
            n += sec * FPS
    publish(path, "\n".join(info) + "\n")


def settings(
    codec,
    out,
    duration,
    markers,
    chapters=True,
    video="0:v:0",
    transfer="iec61966-2-1",
    fade=False,
):
    common = [
        "-map",
        video,
        "-map",
        "1:a:0",
        "-map_metadata",
        "2",
        "-map_chapters",
        "2" if chapters else "-1",
        "-t",
        str(duration),
        "-metadata:s:a:0",
        "language=und",
        "-metadata:s:a:0",
        "title=汴河短引 · 原声",
        "-movflags",
        "+faststart+write_colr",
        "-video_track_timescale",
        FMT,
        "-fps_mode",
        "passthrough",
    ]
    if fade:
        common += [
            "-af",
            f"afade=t=in:st=0:d=0.14,afade=t=out:st={duration - 0.245}:d=0.245",
        ]
    tags = TAG.copy()
    tags[5] = transfer
    if codec == "web":
        options = [
            "-c:v",
            "libx264",
            "-threads:v",
            THREADS,
            "-profile:v",
            "high",
            "-preset",
            "slow",
            "-crf",
            "14",
            "-maxrate",
            "46M",
            "-bufsize",
            "80M",
            "-pix_fmt",
            "yuv420p",
            "-g",
            str(2 * FPS),
            "-keyint_min",
            "1",
            "-x264-params",
            "open-gop=0:scenecut=0:aq-mode=3:aq-strength=0.9:deblock=-1,-1",
            "-force_key_frames",
            ",".join(map(str, markers)),
            "-c:a",
            "aac",
            "-b:a",
            "320k",
            "-ar",
            "48000",
            "-ac",
            "2",
        ]
    else:
        options = [
            "-c:v",
            "prores_ks",
            "-threads:v",
            THREADS,
            "-profile:v",
            "3",
            "-pix_fmt",
            "yuv422p10le",
            "-c:a",
            "pcm_s24le",
            "-ar",
            "48000",
            "-ac",
            "2",
        ]
    return [*common, *tags, *options, str(out)]


def send(cmd, paths):
    # One uninterrupted raw stream avoids rounding each short take separately.
    with sp.Popen(cmd, stdin=sp.PIPE) as child:
        try:
            for item in paths:
                print("合成", item.name, flush=True)
                with item.open("rb") as file:
                    shutil.copyfileobj(file, child.stdin, length=1 << 20)
            child.stdin.close()
            code = child.wait()
        except BaseException:
            if child.poll() is None:
                child.terminate()
            raise
        if code:
            raise sp.CalledProcessError(code, cmd)


def encode(slugs, web, master=None, transfer="iec61966-2-1"):
    TEMP.mkdir(parents=True, exist_ok=True)
    start = (CUTS[slugs[0]][0] - 1) / FPS
    end = CUTS[slugs[-1]][1] / FPS
    duration = end - start
    markers = [(CUTS[slug][0] - 1) / FPS - start for slug in slugs]
    sheet = TEMP / "chapters.ffmeta"
    metadata(sheet, slugs)
    audio = [
        "-ss",
        str(start),
        "-t",
        str(duration),
        "-i",
        str(WAV),
        "-f",
        "ffmetadata",
        "-i",
        str(sheet),
    ]
    mark = (
        "setparams=range=limited:color_primaries=bt709:color_trc="
        + transfer
        + ":colorspace=bt709"
    )
    a = CONVERT + ",format=yuv420p," + mark + "[web]"
    b = CONVERT + ",format=yuv422p10le," + mark + "[mezz]"
    filters = "[0:v]split=2[a][b];[a]" + a + ";[b]" + b if master else "[0:v]" + a
    cmd = [
        *COMMON,
        "-filter_complex_threads",
        THREADS,
        "-threads:v",
        "1",
        *INPUT,
        *audio,
        "-filter_complex",
        filters,
    ]
    cmd += settings(
        "web",
        web,
        duration,
        markers,
        video="[web]",
        transfer=transfer,
        fade=len(slugs) == 1,
    )
    if master:
        cmd += settings(
            "mezz", master, duration, markers, video="[mezz]", transfer=transfer
        )
    paths = [product(s) for s in slugs]
    demand(
        sum(p.stat().st_size for p in paths) == round(duration * FPS) * BYTES,
        "合成时长与缓存不符",
    )
    send(cmd, paths)


def probe(path):
    return json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_format",
                "-show_streams",
                "-show_chapters",
                "-of",
                "json",
                str(path),
            ]
        )
    )


def sample(slug):
    demand(slug in CUTS, f"无此镜头 {slug}")
    check_sound()
    finish(slug)
    path = REVIEW / "progress" / f"{slug}.mp4"
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".partial.mp4")
    encode([slug], tmp)
    v = probe(tmp)
    a, b = CUTS[slug]
    demand(int(v["streams"][0]["nb_frames"]) == b - a + 1, "预览帧数不符")
    tmp.replace(path)
    print("预览已生成", path.relative_to(ROOT))


def stamp(time, sep="."):
    n = round(time * 1000)
    return (
        f"{n // 3600000:02}:{n // 60000 % 60:02}:{n // 1000 % 60:02}{sep}{n % 1000:03}"
    )


def subs():
    captions = json.loads((ROOT / "assets/captions.json").read_bytes())
    for (slug, (first, last)), (a, b, zh, en) in zip(
        CUTS.items(), captions, strict=True
    ):
        demand((first - 1) / FPS <= a < b <= last / FPS, "字幕跨越切点 " + slug)
        demand(zh.strip() and en.strip(), "空白字幕")
    return captions


def captions():
    import textwrap

    data = subs()
    for idx, code in enumerate(("zh-Hans", "en"), 2):
        for ext, sep in [("srt", ","), ("vtt", ".")]:
            entries = []
            for i, line in enumerate(data, 1):
                start, end = line[:2]
                words = (
                    line[idx]
                    if idx == 2
                    else textwrap.fill(line[idx], 42, break_long_words=False)
                )
                entries.append(
                    f"{i}\n{stamp(start, sep)} --> {stamp(end, sep)}\n{words}"
                )
            text = ("WEBVTT\n\n" if ext == "vtt" else "") + "\n\n".join(entries) + "\n"
            publish(CUES / f"Rainbow-Bridge.{code}.{ext}", text)


def tc(n):
    return f"{n // (3600 * FPS):02}:{n // (60 * FPS) % 60:02}:{n // FPS % 60:02}:{n % FPS:02}"


def edit_lists():
    import csv
    import io

    from folio import decisions

    doc = io.StringIO()
    writer = csv.writer(doc)
    writer.writerow(
        [
            "镜",
            "镜头",
            "代号",
            "起帧",
            "末帧",
            "入点",
            "出点（不含）",
            "画面",
            "参考资料",
        ]
    )
    lines = ["TITLE: RAINBOW BRIDGE " + EDITION["id"], "FCM: NON-DROP FRAME", ""]
    for i, row in enumerate(decisions()[1], 1):
        first, last = row["first"], row["last"]
        a, b = tc(first - 1), tc(last)
        writer.writerow(
            [
                row["number"],
                row["name"],
                row["slug"],
                first,
                last,
                a,
                b,
                row["line"],
                " ".join(row["refs"]),
            ]
        )
        lines.extend(
            [
                f"{i:03}  BRIDGE   V     C        {a} {b} {a} {b}",
                "* FROM CLIP NAME: " + MASTER.name,
                "* COMMENT: " + row["slug"],
                "",
            ]
        )
    publish(OUTPUT / "shots.csv", "\ufeff" + doc.getvalue())
    publish(OUTPUT / "Rainbow-Bridge.edl", "\r\n".join(lines) + "\r\n")
    metadata(OUTPUT / "chapters.ffmeta", list(CUTS))
    cues = ["WEBVTT", ""]
    for row in decisions()[1]:
        cues.extend(
            [
                f"{stamp(row['start'])} --> {stamp(row['end'])}",
                row["number"] + "  " + row["name"],
                "",
            ]
        )
    publish(CUES / "chapters.vtt", "\n".join(cues) + "\n")


def structure(path):
    web = path.suffix == ".mp4"
    doc = probe(path)
    v, a = doc["streams"][:2]
    demand(
        Fraction(v["avg_frame_rate"]) == FPS and Fraction(v["r_frame_rate"]) == FPS,
        path,
    )
    demand(
        int(v["nb_frames"]) == LAST and (v["width"], v["height"]) == (WIDTH, HEIGHT),
        path,
    )
    demand(v["pix_fmt"] == ("yuv420p" if web else "yuv422p10le"), v["pix_fmt"])
    demand(v["codec_name"] == ("h264" if web else "prores"), v["codec_name"])
    demand(
        v["color_space"] == v["color_primaries"] == "bt709"
        and v["color_transfer"] == "iec61966-2-1",
        f"颜色标签需要复核 {path}",
    )
    demand(
        a["channels"] == 2
        and a["sample_rate"] == "48000"
        and a["codec_name"] == ("aac" if web else "pcm_s24le"),
        path,
    )
    demand(
        all(abs(float(o["duration"]) - LENGTH) < 0.001 for o in [v, a, doc["format"]]),
        "时长不符",
    )
    for chapter, (i, entry) in zip(doc["chapters"], enumerate(EDL), strict=True):
        start, last = CUTS[entry[0]]
        demand(abs(float(chapter["start_time"]) - (start - 1) / FPS) < 0.0001, chapter)
        demand(abs(float(chapter["end_time"]) - last / FPS) < 0.0001, chapter)
        demand(chapter["tags"]["title"] == f"{i + 1:02}  " + entry[2], chapter)
    packets = json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_packets",
                "-show_entries",
                "packet=pts,flags",
                "-of",
                "json",
                str(path),
            ]
        )
    )["packets"]
    frames = [
        (Fraction(v["time_base"]) * int(r["pts"]) * FPS, "K" in r["flags"])
        for r in packets
    ]
    demand(sorted(f for f, _ in frames) == list(range(LAST)), "视频时间戳不连续")
    keys = [int(n) + 1 for n, ok in frames if ok]
    demand(all(x in keys for x, _ in CUTS.values()), "切点未对齐到关键帧")
    # A front-loaded movie atom allows seeking before the entire file loads.
    with path.open("rb") as fp:
        head = fp.read(1024 * 1024)
    demand(
        0 < head.find(b"moov")
        and (b"mdat" not in head or head.find(b"moov") < head.find(b"mdat")),
        "需要快速起播",
    )
    return dict(
        format=path.suffix,
        sha256=sha(path),
        bytes=path.stat().st_size,
        fps=FPS,
        frames=LAST,
        video=v["codec_name"],
        profile=v["profile"],
        pixels=v["pix_fmt"],
        dimensions=[WIDTH, HEIGHT],
        color=[v["color_space"], v["color_transfer"], v["color_primaries"]],
        keyframes=len(keys),
        rate=int(v["bit_rate"]),
        audio=a["codec_name"],
        seconds=LENGTH,
        chapters=len(doc["chapters"]),
    )


def decode_sound(path):
    import numpy as np
    import soundfile as sf

    from audio.mix import measured

    temp = TEMP / (path.suffix.lstrip(".") + "-extract.wav")
    sp.run(
        [
            *COMMON,
            "-xerror",
            "-threads",
            "1",
            "-i",
            str(path),
            "-map",
            "0:a:0",
            "-vn",
            "-c:a",
            "pcm_s24le",
            str(temp),
        ],
        check=True,
    )
    src, sr = sf.read(WAV, dtype="float32")
    aud, _ = sf.read(temp, dtype="float32")
    demand(len(src) <= len(aud) < len(src) + 1024, "音频采样长度异常")
    out = aud[: len(src)]
    residual = float(np.max(abs(src - out)))
    rho = float(
        np.sum(src * out, dtype="float64")
        / np.sqrt(np.sum(src**2, dtype="float64") * np.sum(out**2, dtype="float64"))
    )
    if path.suffix == ".mov":
        demand(residual == 0, "母版音频不同")
    else:
        demand(rho > 0.984, "声画时间或压缩误差异常")
    energy = measured(temp)
    demand(
        energy["tp"] < -0.15 and abs(energy["i"] + 17.5) < 1.1,
        f"最终响度超出范围 {energy}",
    )
    return dict(
        length=len(aud),
        rate=sr,
        correlation=rho,
        max_residual=residual,
        measured=energy,
    )


def movie_frames(path, w=480, h=240):
    import numpy as np

    cmd = [
        *COMMON,
        "-xerror",
        "-threads",
        "3",
        "-i",
        str(path),
        "-map",
        "0:v:0",
        "-filter_threads",
        "2",
        "-vf",
        f"scale={w}:{h}:flags=area:in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24",
        "-fps_mode",
        "passthrough",
        "-f",
        "rawvideo",
        "pipe:1",
    ]
    size = w * h * 3
    with sp.Popen(cmd, stdout=sp.PIPE) as proc:
        try:
            while True:
                buf = proc.stdout.read(size)
                if not buf:
                    break
                demand(len(buf) == size, "解码出不完整的一帧")
                yield np.frombuffer(buf, dtype=np.uint8).reshape(h, w, 3)
            demand(proc.wait() == 0, "视频解码失败")
        finally:
            if proc.poll() is None:
                proc.terminate()


def compare():
    import cv2
    import numpy as np

    cuts = {lo for lo, hi in CUTS.values()}
    seen = []
    prev = None
    for f, (a, b) in enumerate(
        zip(movie_frames(MOVIE), movie_frames(MASTER), strict=True), 1
    ):
        y = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY)
        mean = float(np.mean(y))
        delta = float(cv2.absdiff(y, prev).mean()) if prev is not None else None
        change = round(delta, 5) if delta is not None else None
        diff = cv2.absdiff(a, b)
        rms = float(np.mean(diff.astype("f") ** 2)) ** 0.5
        psnr = float(20 * np.log10(255 / max(rms, 1.0e-6)))
        demand(
            psnr >= 32.0 and 2 < mean < 253 and delta != 0,
            f"复查影片帧 {f} psnr={psnr:.2f}",
        )
        seen.append(
            dict(
                frame=f,
                y=round(mean, 3),
                cut=f in cuts,
                change=change,
                rgb_psnr=round(psnr, 3),
            )
        )
        prev = y
    demand(len(seen) == LAST, "实际解码帧数不符")
    ranges = []
    for slug, (lo, hi) in CUTS.items():
        values = seen[lo - 1 : hi]
        j = max(values[1:], key=lambda k: k["change"])
        ranges.append(
            dict(
                slug=slug,
                first=lo,
                last=hi,
                max_motion=j["frame"],
                peak_y_delta=j["change"],
                psnr_min=min(r["rgb_psnr"] for r in values),
                average_luma=round(float(np.mean([r["y"] for r in values])), 3),
            )
        )
    return dict(proxy=[480, 240], shots=ranges, frames=seen)


def inspect():
    TEMP.mkdir(exist_ok=True, parents=True)
    cases = {}
    for path in [MOVIE, MASTER]:
        doc = structure(path)
        doc["checks"] = decode_sound(path)
        cases[path.name] = doc
        print(
            "已核对",
            path.name,
            doc["video"],
            doc["frames"],
            "帧",
            doc["checks"]["measured"],
        )
    data = compare()
    save(REVIEW / "cinema.json", dict(scene=scene_key(), files=cases, comparison=data))
    print("完整解码通过，已核对每帧时间戳、画幅、声音及章节。")


def assemble():
    check_sound()
    TEMP.mkdir(exist_ok=True, parents=True)
    clips = []
    for slug in CUTS:
        clips.append(finish(slug))
    verified = verify_frames()
    save(REVIEW / "frames.json", dict(scene_key=scene_key(), frames=verified))
    source = dict(
        scene_key=scene_key(),
        grade_key=signature(),
        encoder=sha(ROOT / "src/deliver.py"),
        mix=sha(WAV),
        takes=[r["sha256"] for r in clips],
    )
    ready = REVIEW / "post.json"
    prev = json.loads(ready.read_bytes()) if ready.exists() else {}
    for p in (MOVIE, MASTER):
        p.parent.mkdir(parents=True, exist_ok=True)
    if prev.get("input") != source or not all(
        p.exists() and sha(p) == prev.get("sha256", {}).get(p.name)
        for p in (MOVIE, MASTER)
    ):
        with tempfile.TemporaryDirectory(dir=TEMP) as scratch:
            files = [Path(scratch) / p.name for p in (MOVIE, MASTER)]
            encode(list(CUTS), *files)
            for p in files:
                structure(p)
            demand(
                source["grade_key"] == signature() and source["mix"] == sha(WAV),
                "合成时输入发生变化",
            )
            for tmp, path in zip(files, (MOVIE, MASTER), strict=True):
                tmp.replace(path)
    hashes = {p.name: sha(p) for p in (MOVIE, MASTER)}
    save(ready, dict(input=source, sha256=hashes, shots=clips))
    captions()
    edit_lists()
    print("已生成", MOVIE.name, "和", MASTER.name)
    inspect()
