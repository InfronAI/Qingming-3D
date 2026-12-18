"""Standalone 4:4:4 QuickTime intermediate, made directly from the production PNGs."""

import argparse
from fractions import Fraction
from hashlib import sha256
import json
import math
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import wave

from film import checksum, count, offset, shotfile, timeline, verify
from verify_media import atoms, boxes, probe


target = Path("output/Bian-River-master.mov")
mix = Path("output/audio/mix.wav")
manifest = Path("review/prores.json")
chapters = [
    (offset[s] * 24, (offset[s] + d) * 24, f"{i:02d} {label}")
    for i, (s, d, label) in enumerate(timeline, 1)
]
profile = (
    "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,"
    "format=yuv444p10le,setparams=range=limited:color_primaries=bt709:color_trc=bt709:"
    "colorspace=bt709"
)
ffmpeg = ["ffmpeg", "-y", "-v", "error", "-xerror"]


def metadata(cues):
    lines = [";FFMETADATA1", "title=汴水一日 · 精修版"]
    for start, end, title in cues:
        assert not set(title).intersection("=;#\\\n")
        lines.extend(
            ("[CHAPTER]", "TIMEBASE=1/24", f"START={start}", f"END={end}", f"title={title}")
        )
    return "\n".join(lines) + "\n"


def reference(folder):
    return ["-threads", "3", "-framerate", "24", "-start_number", "1", "-i", folder / "%04d.png"]


def label_chapters(movie):
    """Set the QuickTime language on the single generated chapter track.

    FFmpeg creates it after applying stream metadata, defaulting to English.
    The legacy MOV code for Simplified Chinese is Apple's langSimpChinese (33).
    Only the language field in the new intermediate is changed.
    """
    with movie.open("r+b") as f:

        def child(bounds, name):
            (result,) = [(lo, hi) for tag, lo, hi in atoms(f, *bounds) if tag == name]
            return result

        moov = child((0, movie.stat().st_size), b"moov")
        headers = []
        for tag, lo, hi in atoms(f, *moov):
            if tag != b"trak":
                continue
            media = child((lo, hi), b"mdia")
            handler, end = child(media, b"hdlr")
            f.seek(handler + 8)
            if end - handler >= 12 and f.read(4) == b"text":
                headers.append(child(media, b"mdhd"))
        ((start, end),) = headers
        f.seek(start)
        if end - start != {b"\x00": 24, b"\x01": 36}.get(f.read(1)):
            raise ValueError("Unrecognised QuickTime chapter header")
        f.seek(end - 4)
        f.write((33).to_bytes(2, "big"))


def encode(movie, folder, cues, source, filters):
    sidecar = folder / "chapters.txt"
    sidecar.write_text(metadata(cues), encoding="utf-8")
    subprocess.run(
        [
            *ffmpeg,
            *reference(folder),
            "-i",
            source,
            "-f",
            "ffmetadata",
            "-i",
            sidecar,
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-map_metadata",
            "2",
            "-map_chapters",
            "2",
            "-c:v",
            "prores_ks",
            "-profile:v",
            "4444",
            "-alpha_bits",
            "0",
            "-pix_fmt",
            "yuv444p10le",
            "-threads:v",
            "4",
            "-vf",
            filters,
            "-c:a",
            "pcm_s24le",
            "-ar",
            "48000",
            "-timecode",
            "00:00:00:00",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-movflags",
            "+faststart+write_colr",
            movie,
        ],
        check=True,
    )
    label_chapters(movie)


def pcm_hash(movie, source, length):
    with wave.open(str(source), "rb") as wav:
        assert (wav.getnchannels(), wav.getsampwidth(), wav.getframerate()) == (2, 3, 48000)
        assert wav.getnframes() == length * 2000
        raw = wav.readframes(wav.getnframes())
    decoded = subprocess.check_output(
        [*ffmpeg, "-i", movie, "-map", "0:a:0", "-c:a", "copy", "-f", "s24le", "-"]
    )
    assert decoded == raw
    return sha256(decoded).hexdigest()


def verify_streams(movie, cues, source, size):
    length = cues[-1][1]
    info = probe(movie, "-show_streams", "-show_chapters")
    assert len(info["chapters"]) == len(cues)
    for q, (start, end, title) in zip(info["chapters"], cues):
        base = Fraction(q["time_base"])
        assert q["start"] * base * 24 == start and q["end"] * base * 24 == end
        assert q["tags"]["title"] == title
    video, audio, *rest = info["streams"]
    assert (video["width"], video["height"]) == size
    assert (video["codec_name"], video["codec_tag_string"], video["profile"]) == (
        "prores",
        "ap4h",
        "4444",
    )
    assert video["pix_fmt"] in {"yuv444p12le", "yuv444p10le"}
    assert video["tags"]["timecode"] == "00:00:00:00"
    assert all(video[k] == "bt709" for k in ("color_primaries", "color_space", "color_transfer"))
    assert video["color_range"] == "tv"
    assert int(video["nb_frames"]) == length and Fraction(video["avg_frame_rate"]) == 24
    assert {r["codec_tag_string"] for r in rest} == {"text", "tmcd"}
    text = next(r for r in rest if r["codec_tag_string"] == "text")
    assert text["tags"]["language"] in ("chi", "zho")
    assert (
        audio["codec_name"] == "pcm_s24le"
        and int(audio["sample_rate"]) == 48000
        and audio["channels"] == 2
    )
    for stream in (video, audio):
        assert int(stream["start_pts"]) == 0
        assert int(stream["duration_ts"]) * Fraction(stream["time_base"]) * 24 == length
    times = probe(
        movie, "-select_streams", "v:0", "-show_packets", "-show_entries", "packet=pts,flags"
    )["packets"]
    base = Fraction(video["time_base"])
    assert len(times) == length
    assert all(p["pts"] * base * 24 == i and "K" in p["flags"] for i, p in enumerate(times))
    atoms = boxes(movie)
    assert atoms.index(b"moov") < atoms.index(b"mdat")
    return dict(
        codec=video["codec_name"],
        profile=video["profile"],
        decoded_format=video["pix_fmt"],
        source="8-bit PNG RGB",
        encoder_input="10-bit YUV 4:4:4",
        alpha=False,
        size=size,
        frames=length,
        rate=24,
        tc=video["tags"]["timecode"],
        chapter_language="zh-Hans",
        chapters=cues,
        pcm_s24le_sha256=pcm_hash(movie, source, length),
        samples_per_channel=length * 2000,
    )


def picture(movie, folder, filters, length):
    stats = folder / "error.txt"
    # Run in the temporary directory so an apostrophe in the user's project path
    # can never reach FFmpeg's filter parser.
    chain = f"[0:v]{filters},format=yuv444p12le[src];[1:v][src]psnr=stats_file=error.txt:shortest=1[out]"
    subprocess.run(
        [
            *ffmpeg,
            *reference(folder.absolute()),
            "-threads",
            "3",
            "-i",
            movie.absolute(),
            "-filter_complex_threads",
            "3",
            "-filter_complex",
            chain,
            "-map",
            "[out]",
            "-an",
            "-f",
            "null",
            "-",
        ],
        check=True,
        cwd=folder,
    )
    rows = []
    for line in stats.read_text().splitlines():
        q = dict(t.split(":", 1) for t in line.split() if ":" in t)
        assert int(q["n"]) == len(rows) + 1
        rows.append(q)
    assert len(rows) == length
    result = {}
    for component in ["y", "u", "v", "avg"]:
        values = [float(q["psnr_" + component]) for q in rows]
        assert min(values) > 40 and any(math.isfinite(x) for x in values)
        result[component] = dict(min_db=min(values), frame=values.index(min(values)) + 1)
    return result


def process(check=False):
    for shot in count:
        verify("final", shot)
    length = sum(count.values())
    filters = profile + f",fade=t=in:s=0:n=12,fade=t=out:s={length - 24}:n=23"
    movie = target if check else target.with_suffix(".partial.mov")
    with TemporaryDirectory(prefix="汴水一日 444 ") as temp:
        folder = Path(temp)
        for s, n in count.items():
            for f in range(1, n + 1):
                (folder / f"{offset[s] * 24 + f:04}.png").symlink_to(
                    shotfile("final", s, f).resolve()
                )
        if not check:
            print("Encoding", length, "frames from source PNGs", flush=True)
            encode(movie, folder, chapters, mix, filters)
        data = verify_streams(movie, chapters, mix, (1920, 1080))
        print("Chapters, packets and PCM verified. Checking pictures", flush=True)
        data["psnr"] = picture(movie, folder, filters, length)
    data.update(sha256=checksum(movie), bytes=movie.stat().st_size)
    if check:
        assert json.loads(manifest.read_text())["sha256"] == data["sha256"]
    else:
        staged = manifest.with_suffix(".partial.json")
        staged.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
        movie.replace(target)
        staged.replace(manifest)
    print("ProRes verified", target, data["bytes"], data["psnr"], data["sha256"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    process(parser.parse_args().check)
