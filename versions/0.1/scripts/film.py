"""Batch render, resume and assemble the film. Run from project root."""

from pathlib import Path
import argparse, hashlib, json, os, shutil, subprocess, time
from PIL import Image

root = Path(__file__).resolve().parents[1]
os.chdir(root)
settings = json.loads(Path("config.json").read_text())
timeline = json.loads(Path("timeline.json").read_text())
seconds = {name: d for name, d, title in timeline}
count = {name: d * 24 for name, d in seconds.items()}
offset = {name: sum(list(seconds.values())[:i]) for i, name in enumerate(seconds)}
# The water-level take and high-speed insert do not extend the original edit.
clip_count = {**count, "ducks": count["creek"], "slowcoin": count["coin"]}
assert settings["fps"] == 24 and sum(count.values()) == 1440 and len(count) == len(timeline)
# Tag the actual frames as well as the container. FFmpeg 9 can otherwise
# carry "unspecified" transfer and primaries from the source PNGs to the SPS.
video_filter = (
    "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,"
    "setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709"
)
chapter_keys = ",".join(str(t) for t in offset.values())
# Only reuse Cycles data across frames in the final shots checked for this
# setting. Newly added shots start with a fresh scene sync for every frame.
cached_final = frozenset({"fruit", "flour", "steam", "soup"})


def checksum(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def valid(file, size):
    if not file.is_file():
        return False
    try:
        # Image.verify checks chunk CRCs but can accept a truncated IEND.
        with file.open("rb") as data:
            data.seek(-12, 2)
            if data.read() != bytes.fromhex("0000000049454e44ae426082"):
                return False
        with Image.open(file) as image:
            if image.size != size or image.format != "PNG" or image.mode not in {"RGB", "RGBA"}:
                return False
            image.verify()
        return True
    except (OSError, ValueError, SyntaxError):
        return False


def run(cmd, log=None):
    print(" ".join(map(str, cmd)), flush=True)
    if log:
        with open(log, "a") as f:
            subprocess.run(cmd, check=True, stdout=f, stderr=subprocess.STDOUT)
    else:
        subprocess.run(cmd, check=True)


def specs(profile, shot):
    return {
        "edit": (360, "BLENDER_WORKBENCH", 1),
        "draft": (360, "CYCLES", 6),
        "keys": (540, "CYCLES", 4),
        "preview": (720, "CYCLES", 8),
        "final": (
            1080,
            "CYCLES",
            settings["samples_detail"]
            if shot in settings["detail_shots"] or shot == "slowcoin"
            else settings["samples"],
        ),
    }[profile]


def chosen(profile, shot):
    n = clip_count[shot]
    if profile == "keys":
        return [1, n // 2, n]
    return range(1, n + 1)


def folder(profile, shot):
    return Path("renders", profile, shot)


def shotfile(profile, shot, index):
    return folder(profile, shot) / f"frame_{index:04}.png"


def config(profile, shot):
    spec = {
        "scene": checksum(shot + ".blend"),
        "settings": list(specs(profile, shot)),
        "frames": clip_count[shot],
        "renderer": checksum("scripts/render.py"),
    }
    if profile == "final" and shot not in cached_final:
        spec["persistent_data"] = False
    return spec


def render_command(shot, dest, spec, frames):
    h, engine, samples = spec["settings"]
    args = [str(dest), str(h), engine, str(samples), *map(str, frames)]
    if spec.get("persistent_data") is False:
        # Do not save this runtime override back to the editable .blend file.
        return [
            "./blend",
            shot + ".blend",
            "--python-exit-code",
            "1",
            "--python-expr",
            "import bpy; bpy.context.scene.render.use_persistent_data = False",
            "-P",
            "scripts/render.py",
            "--",
            *args,
        ]
    return ["./render", shot, *args]


def verify(profile, shot, render=False):
    dest = folder(profile, shot)
    if not render and not dest.is_dir():
        raise RuntimeError(f"{dest} missing render directory")
    dest.mkdir(exist_ok=True, parents=True)
    pin = dest / "source.json"
    spec = config(profile, shot)
    try:
        previous = json.loads(pin.read_text()) if pin.is_file() else None
    except (json.JSONDecodeError, UnicodeDecodeError):
        previous = None
    if spec != previous and (pin.exists() or any(dest.glob("frame_*.png"))):
        if not render:
            raise RuntimeError(f"{shot} source changed")
        dest.rename(dest.with_name(shot + "-old-" + str(time.time_ns())))
        dest.mkdir()
    if not pin.exists():
        if not render or any(dest.glob("frame_*.png")):
            raise RuntimeError(f"{dest} missing source record")
        saved = pin.with_suffix(".partial.json")
        saved.write_text(json.dumps(spec, indent=2))
        saved.replace(pin)
    h = spec["settings"][0]
    missing = [
        k for k in chosen(profile, shot) if not valid(shotfile(profile, shot, k), (h * 16 // 9, h))
    ]
    if not missing:
        return
    if not render:
        raise ValueError(f"{shot}: {len(missing)} missing/invalid frames, first {missing[0]}")
    for k in missing:
        f = shotfile(profile, shot, k)
        if f.exists():
            f.replace(f.with_suffix(".corrupt"))
    ranges = []
    for f in missing:
        if ranges and f == ranges[-1][1] + 1:
            ranges[-1][1] = f
        else:
            ranges.append([f, f])
    cmd = render_command(shot, dest, spec, [f"{a}-{b}" for a, b in ranges])
    run(cmd, dest / "render.log")
    verify(profile, shot)


def soundtrack(shots):
    """Return source, start time and whether a master excerpt needs short fades."""
    if shots == ["slowcoin"]:
        return None, 0, False
    if len(shots) == 1 and shots[0] in ("city", "coin", "ducks"):
        return shots[0] + ".wav", 0, False
    return "mix.wav", offset[shots[0]], len(shots) == 1


def clip_keys(name):
    """Local, one-based seek destinations in the standalone films."""
    shot = "city" if name in ("gray", "environment") else name
    if shot not in ("city", "coin", "ducks", "slowcoin"):
        return []
    cues = json.loads((root / "assets/moments.json").read_text())[shot]
    keys = {1, *(k for k, label in cues)}
    if shot == "city":
        keys.update(row[0] for row in settings["bridge_path"])
    assert min(keys) == 1 and max(keys) <= clip_count[shot]
    return sorted(keys)


def clip_seek_args(name):
    keys = clip_keys(name)
    if not keys:
        return []
    return ["-force_key_frames", ",".join(f"{(k - 1) / 24:.8f}" for k in keys)]


def assemble(profile, shots, name):
    if profile == "keys":
        raise ValueError("Keyframes are not a clip")
    if shots != list(count) and len(shots) > 1:
        raise ValueError("Assemble the whole film or one clip")
    directory = Path("renders", profile, "sequence-" + name)
    directory.mkdir(parents=True, exist_ok=True)
    index = 0
    for shot in shots:
        verify(profile, shot)
        for k in chosen(profile, shot):
            index += 1
            f = directory / f"{index:04}.png"
            f.unlink(missing_ok=True)
            f.symlink_to(os.path.relpath(shotfile(profile, shot, k), directory))
            if not f.is_file():
                raise FileNotFoundError(f)
    audio, start, apply_fades = soundtrack(shots)
    target = Path("output", name + ".mp4")
    tmp = target.with_suffix(".partial.mp4")
    duration = index / 24
    cmd = [
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-framerate",
        "24",
        "-start_number",
        "1",
        "-i",
        str(directory / "%04d.png"),
    ]
    if audio:
        cmd += ["-ss", str(start), "-t", str(duration), "-i", "output/audio/" + audio]
    else:
        cmd += ["-an"]
    vf = [video_filter]
    if len(shots) > 1:
        vf += ["fade=t=in:s=0:n=12", f"fade=t=out:s={index - 24}:n=23"]
        cmd += ["-force_key_frames", chapter_keys]
    elif apply_fades:
        cmd += ["-af", f"afade=t=in:d=0.08,afade=t=out:st={duration - 0.15}:d=0.15"]
    if profile == "final":
        cmd += clip_seek_args(name)
    cmd += [
        "-vf",
        ",".join(vf),
        "-c:v",
        "libx264",
        "-crf",
        "15",
        "-preset",
        "medium",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
    ]
    if audio:
        cmd += ["-c:a", "aac", "-b:a", "256k", "-ar", "48000"]
    cmd += [
        "-movflags",
        "+faststart",
        "-t",
        str(duration),
        str(tmp),
    ]
    run(cmd)
    data = json.loads(
        subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", tmp])
    )
    v, *a = data["streams"]
    assert int(v["nb_frames"]) == index and v["avg_frame_rate"] == "24/1"
    assert len(a) == int(bool(audio))
    if audio:
        assert abs(float(a[0]["duration"]) - duration) < 0.04
    tmp.replace(target)
    print(target, index, checksum(target), flush=True)


def main():
    p = argparse.ArgumentParser(
        epilog="导出剪辑副本请用 ./film export My-cut.blend output/My-cut.mp4"
    )
    p.add_argument("profile", choices=["keys", "edit", "draft", "preview", "final"])
    p.add_argument("shots", nargs="*")
    p.add_argument("--assemble", action="store_true")
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    shots = args.shots or list(count)
    if args.assemble and (args.profile == "keys" or (len(shots) > 1 and shots != list(count))):
        p.error("Use --assemble for a whole movie or one complete clip")
    for shot in shots:
        if shot not in clip_count:
            p.error("Unknown shot " + shot)
    for shot in shots:
        verify(args.profile, shot, not args.check)
    if args.assemble:
        title = "Bian-River" if len(shots) > 1 else shots[0]
        assemble(
            args.profile, shots, title + ("" if args.profile == "final" else "-" + args.profile)
        )


if __name__ == "__main__":
    main()
