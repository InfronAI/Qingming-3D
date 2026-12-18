"""Export a user's saved VSE edit, including moved clips and stem gain changes."""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

from film import checksum, run, valid, video_filter
from verify_media import probe, verify_movie


def publish(output, target):
    """Prefer an atomic link. Removable media may not support hard links."""
    try:
        os.link(output, target)
    except FileExistsError:
        raise
    except OSError:
        with output.open("rb") as src:
            dest = target.open("xb")
            try:
                with dest:
                    shutil.copyfileobj(src, dest)
                if checksum(output) != checksum(target):
                    raise OSError("复制到目标目录时文件校验失败")
            except BaseException:
                target.unlink(missing_ok=True)
                raise


def export(source, target, frames=None):
    source, target = Path(source).resolve(), Path(target).absolute()
    if source.suffix.lower() != ".blend" or not source.is_file():
        raise ValueError(f"找不到剪辑工程 {source}")
    if target.suffix.lower() != ".mp4":
        raise ValueError("请指定新的 .mp4 文件名")
    if os.path.lexists(target):
        raise FileExistsError(f"文件已存在，请另取文件名 {target}")
    if frames and not 0 <= frames[0] <= frames[1]:
        raise ValueError("起始帧不能小于零或晚于结束帧")
    before = checksum(source)
    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".vse-", dir=target.parent) as work:
        temp = Path(work)
        run(
            [
                "./blend",
                source,
                "--python-exit-code",
                "1",
                "-P",
                "scripts/read_vse.py",
                "--",
                temp,
                *map(str, frames or []),
            ]
        )
        meta = json.loads((temp / "cut.json").read_text())
        first, last = meta["first"], meta["last"]
        size = tuple(meta["size"])
        n = last - first + 1
        for k in range(first, last + 1):
            image = temp / f"cut-{k:06d}.png"
            if not valid(image, size):
                raise RuntimeError(f"导出图像不完整，帧号 {k}")
        audio = temp / "edit.flac"
        a = probe(audio, "-show_streams")["streams"][0]
        if not (
            a["sample_rate"] == "48000"
            and a["channels"] == 2
            and a["time_base"] == "1/48000"
            and int(a["duration_ts"]) == n * 2000
        ):
            raise RuntimeError("剪辑音轨时长、声道或采样率与所选画面不符")
        output = temp / "edited.mp4"
        force = ",".join(f"{i / 24:.8f}" for i in meta["starts"])
        # Keep the user's directory name (including any '%' signs) out of
        # image2's frame-number pattern.
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-xerror",
                "-framerate",
                "24",
                "-start_number",
                str(first),
                "-i",
                "cut-%06d.png",
                "-i",
                audio,
                "-vf",
                video_filter,
                "-force_key_frames",
                force,
                "-c:v",
                "libx264",
                "-crf",
                "15",
                "-preset",
                "medium",
                "-c:a",
                "aac",
                "-ar",
                "48000",
                "-b:a",
                "256k",
                "-movflags",
                "+faststart",
                output,
            ],
            cwd=temp,
            check=True,
        )
        info = verify_movie(output, n / 24, size[1], cut_starts=meta["starts"])
        if checksum(source) != before:
            raise RuntimeError("导出期间剪辑工程发生变化，请从已保存的新版本重新导出")
        # Publish only the verified file and never replace an existing destination.
        publish(output, target)
    print("已导出", target, first, "–", last, "帧", info["sha256"], flush=True)
    return info


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        prog="./film export",
        description="按保存的 Blender 时间线导出有声 MP4，保留剪辑与分轨调整。",
    )
    parser.add_argument("source", type=Path, help="已保存的 .blend 剪辑")
    parser.add_argument("target", type=Path, help="未占用的 .mp4 文件名")
    parser.add_argument(
        "--frames",
        type=int,
        nargs=2,
        metavar=("START", "END"),
        help="仅导出指定的时间线帧，包含首尾",
    )
    args = parser.parse_args()
    try:
        export(args.source, args.target, args.frames)
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
        parser.exit(1, str(error) + "\n")
