"""Render a set at 24 fps. One sealed FFV1 reel per shot, 12-bit RGB 4:4:4.
Resume after interruption at a single frame. Verify every decoded sample
against the input to the encoder before releasing the temporary PNGs.
"""

from pathlib import Path
import bpy, os, sys, time, hashlib, json, shutil, subprocess as sp, struct

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plan import ROOT, CUTS, FPS, WIDTH, HEIGHT
from instant import Stage

HERE = ROOT / "src"
CANS = ROOT / "work/negative"
TEMP = ROOT / "work/instant"
META = ROOT / "review/takes"
PRODUCTION = (WIDTH, HEIGHT, 2, 4608, 3584, 1792, 6, 16)
SETTINGS = [
    HERE / "instant.py",
    HERE / "metal/Frame.mm",
    HERE / "metal/River.metal",
    HERE / "rushes.py",
]
STOP = ROOT / "work/pause-render"
ENC = shutil.which("ffmpeg")
assert ENC


def sha(p):
    with open(p, "rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def save(path, data):
    temp = path.with_suffix(".partial.json")
    temp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    temp.replace(path)


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def verify(p):
    with open(p, "rb") as file:
        info = file.read(26)
        if info[:8] != b"\x89PNG\r\n\x1a\n" or struct.unpack(">IIBB", info[16:]) != (
            WIDTH,
            HEIGHT,
            16,
            2,
        ):
            raise ValueError("Incompatible RGB frame " + p.name)
        file.seek(-8, 2)
        if file.read(4) != b"IEND":
            raise ValueError("Incomplete PNG " + p.name)
    return sha(p)


def seal(first, n, folder, out):
    tmp = folder / "negative.mkv"
    before = folder / "input.sha"
    sp.run(
        [
            ENC,
            "-v",
            "error",
            "-xerror",
            "-y",
            "-filter_threads",
            "3",
            "-filter_complex_threads",
            "3",
            "-threads",
            "3",
            "-framerate",
            str(FPS),
            "-start_number",
            str(first),
            "-i",
            str(folder / "%04d.png"),
            "-filter_complex",
            "[0:v]format=gbrp12le,split[frame][check]",
            "-map",
            "[frame]",
            "-frames:v",
            str(n),
            "-an",
            "-c:v",
            "ffv1",
            "-level",
            "3",
            "-g",
            "1",
            "-slices",
            "16",
            "-slicecrc",
            "1",
            "-coder",
            "1",
            "-context",
            "1",
            "-threads",
            "5",
            "-pix_fmt",
            "gbrp12le",
            "-color_range",
            "pc",
            "-color_primaries",
            "bt709",
            "-colorspace",
            "rgb",
            "-color_trc",
            "iec61966-2-1",
            str(tmp),
            "-map",
            "[check]",
            "-frames:v",
            str(n),
            "-threads",
            "1",
            "-c:v",
            "rawvideo",
            "-pix_fmt",
            "gbrp12le",
            "-fps_mode",
            "passthrough",
            "-f",
            "hash",
            "-hash",
            "sha256",
            str(before),
        ],
        check=True,
    )
    probe = json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-count_packets",
                "-select_streams",
                "v:0",
                "-show_entries",
                "stream=width,height,pix_fmt,codec_name,nb_read_packets,avg_frame_rate",
                "-of",
                "json",
                str(tmp),
            ]
        )
    )["streams"][0]
    if [
        probe[k]
        for k in [
            "width",
            "height",
            "pix_fmt",
            "codec_name",
            "nb_read_packets",
            "avg_frame_rate",
        ]
    ] != [WIDTH, HEIGHT, "gbrp12le", "ffv1", str(n), str(FPS) + "/1"]:
        raise ValueError(probe)
    actual = (
        sp.check_output(
            [
                ENC,
                "-v",
                "error",
                "-xerror",
                "-threads",
                "5",
                "-i",
                str(tmp),
                "-map",
                "0:v",
                "-threads",
                "1",
                "-c:v",
                "rawvideo",
                "-pix_fmt",
                "gbrp12le",
                "-fps_mode",
                "passthrough",
                "-f",
                "hash",
                "-hash",
                "sha256",
                "-",
            ]
        )
        .decode()
        .strip()
    )
    if before.read_text().strip() != actual:
        raise ValueError("FFV1 pixel check failed")
    tmp.replace(out)
    return actual.split("=")[1]


def generate(scene, shots, params, source):
    stage = None
    force = os.environ.get("RETAKE") == "1"
    recipe = dict(
        file=Path(bpy.data.filepath).name,
        scene_sha256=source,
        render_sha256={p.name: sha(p) for p in SETTINGS},
        settings=list(params),
        spatial_samples=params[2] ** 2 * params[-1],
        instantaneous=True,
        shutter=0,
        previous_frame_weight=0,
        fps=FPS,
        format="ffv1/gbrp12le",
    )
    for target in [CANS, TEMP, META]:
        target.mkdir(parents=True, exist_ok=True)
    if scene.render.use_motion_blur:
        raise ValueError("Motion blur must be off")
    for slug, (first, last) in shots.items():
        path = CANS / (slug + ".mkv")
        index = META / (slug + ".json")
        uid = digest([recipe, slug, first, last])
        n = last - first + 1
        if not force and path.exists() and index.exists():
            old = json.loads(index.read_text())
            if old["uid"] == uid and sha(path) == old["sha256"]:
                print("CHECKED", slug, n, flush=True)
                continue
        if STOP.exists():
            break
        if not stage:
            scene.frame_set(first)
            stage = Stage(scene, params)
        start = time.monotonic()
        folder = TEMP / uid[:20]
        folder.mkdir(exist_ok=True)
        print("BEGIN", slug, first, last, uid[:10], flush=True)
        rows = []
        seen = set()
        for f in range(first, last + 1):
            if STOP.exists():
                stage.close()
                return
            p = folder / f"{f:04d}.png"
            doc = p.with_suffix(".json")
            valid = False
            if (not force) and p.exists() and doc.exists():
                try:
                    row = json.loads(doc.read_text())
                    valid = row["frame"] == f and row["hash"] == verify(p)
                except (OSError, KeyError, ValueError, struct.error):
                    pass
            if not valid:
                if shutil.disk_usage(ROOT).free < 12 * 1024**3:
                    raise RuntimeError("Less than 12 GiB free")
                tmp = p.with_suffix(".partial.png")
                elapsed = stage.expose(f, tmp, bits=16)
                row = dict(
                    frame=f,
                    hash=verify(tmp),
                    time=round(elapsed, 3),
                    camera=scene.camera.name,
                )
                tmp.replace(p)
                save(doc, row)
            if row["hash"] in seen:
                raise ValueError(f"Exact duplicate {slug} {f}")
            seen.add(row["hash"])
            rows.append(row)
        if recipe["render_sha256"] != {p.name: sha(p) for p in SETTINGS}:
            raise RuntimeError("Renderer changed mid-take")
        print("PACK", slug, len(rows), flush=True)
        pixel_hash = seal(first, n, folder, path)
        data = dict(
            uid=uid,
            slug=slug,
            source=recipe,
            first=first,
            last=last,
            frames=n,
            seconds=round(time.monotonic() - start, 3),
            bytes=path.stat().st_size,
            sha256=sha(path),
            decoded_sha256=pixel_hash,
            exposures=rows,
        )
        save(index, data)
        for row in rows:
            p = folder / f"{row['frame']:04d}.png"
            p.unlink()
            p.with_suffix(".json").unlink()
        (folder / "input.sha").unlink()
        if not any(folder.iterdir()):
            folder.rmdir()
        print("SEALED", slug, n, data["seconds"], data["bytes"], flush=True)
    if stage:
        stage.close()


if __name__ == "__main__":
    scene = bpy.context.scene
    args = sys.argv[sys.argv.index("--") + 1 :]
    src = Path(bpy.data.filepath)
    if src.name == "Crossing.blend":
        shots = {name: CUTS[name] for name in (args or list(CUTS))}
    else:
        shots = {scene["shot"]: (1, scene.frame_end)}
    params = (
        tuple(map(int, os.environ["SPATIAL"].split(",")))
        if "SPATIAL" in os.environ
        else PRODUCTION
    )
    generate(scene, shots, params, sha(src))
