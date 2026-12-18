"""Frame-independent 720p edit media from the unfaded production PNGs."""

import argparse
import hashlib
import json
from pathlib import Path

from film import checksum, count, config, run, shotfile, verify, video_filter
from verify_media import verify_movie

folder = Path("renders/proxy")
manifest = Path("review/proxies.json")


def path(shot):
    return folder / (shot + ".mp4")


def source_hash(shot):
    digest = hashlib.sha256()
    for f in range(1, count[shot] + 1):
        digest.update(bytes.fromhex(checksum(shotfile("final", shot, f))))
    return digest.hexdigest()


def encode(shot):
    folder.mkdir(exist_ok=True, parents=True)
    dest = path(shot)
    tmp = dest.with_suffix(".partial.mp4")
    source = shotfile("final", shot, 1).parent / "frame_%04d.png"
    vf = video_filter.replace("scale=", "scale=1280:720:flags=lanczos:")
    run(
        [
            "ffmpeg",
            "-y",
            "-xerror",
            "-v",
            "error",
            "-framerate",
            "24",
            "-start_number",
            "1",
            "-i",
            str(source),
            "-frames:v",
            str(count[shot]),
            "-an",
            "-vf",
            vf,
            "-c:v",
            "libx264",
            "-crf",
            "14",
            "-preset",
            "fast",
            "-tune",
            "fastdecode",
            "-g",
            "1",
            "-bf",
            "0",
            "-threads",
            "5",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-movflags",
            "+faststart",
            str(tmp),
        ]
    )
    media = verify_movie(tmp, count[shot] // 24, 720, False)
    assert media["keyframes"] == list(range(1, count[shot] + 1))
    media["keyframes"] = len(media["keyframes"])
    tmp.replace(dest)
    return media


def process(render):
    records = json.loads(manifest.read_text()) if manifest.exists() else {}
    for shot in count:
        if render:
            verify("final", shot)
        meta = config("final", shot)
        info = records.get(shot, {})
        ready = (
            info.get("source") == meta
            and info.get("recipe") == checksum(__file__)
            and path(shot).exists()
            and checksum(path(shot)) == info.get("media", {}).get("sha256")
        )
        if render:
            digest = source_hash(shot)
            if not ready or info.get("frames_sha256") != digest:
                info = {
                    "media": encode(shot),
                    "frames_sha256": digest,
                    "source": meta,
                    "recipe": checksum(__file__),
                }
                records[shot] = info
                tmp = manifest.with_suffix(".partial.json")
                tmp.write_text(json.dumps(records, indent=2))
                tmp.replace(manifest)
        else:
            if not ready:
                raise RuntimeError("Changed proxy or input: " + shot)
            assert info["media"]["keyframes"] == count[shot]
            assert info["media"]["frames"] == count[shot]
    print(
        "All-intra proxies",
        len(records),
        sum(count.values()),
        "frames",
        sum(path(s).stat().st_size for s in count),
        "bytes",
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    process(not p.parse_args().check)
