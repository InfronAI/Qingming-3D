"""Lower scratch usage on long shots. Stream the same 16-bit PNGs
straight into a lossless FFV1 encode, one at a time. Existing checked PNGs
from an unfinished shot can also be consumed. Publish only after an
independent, full 12-bit decode matches the hash at the encoder input.
"""

import os, sys, json, time, shutil, subprocess as sp, tempfile
from pathlib import Path
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rushes as r
from production import demand, WORK, REVIEW
from negatives import read
from story import FILM, FPS, WIDTH, HEIGHT, NEW

GIB = 1024**3


def encoder(folder):
    dest = folder / "transfer.mkv"
    cmd = [
        r.ENC,
        "-v",
        "error",
        "-xerror",
        "-nostdin",
        "-y",
        "-filter_threads",
        "2",
        "-filter_complex_threads",
        "2",
        "-threads",
        "2",
        "-f",
        "image2pipe",
        "-framerate",
        str(FPS),
        "-vcodec",
        "png",
        "-i",
        "pipe:0",
        "-filter_complex",
        "[0:v]format=gbrp12le,split[raw][compare]",
        "-map",
        "[raw]",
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
        "4",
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
        dest,
        "-map",
        "[compare]",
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
        folder / "input.sha",
    ]
    return sp.Popen(cmd, stdin=sp.PIPE, bufsize=1024 * 1024)


def decoded(folder, count):
    temp = folder / "transfer.mkv"
    raw = sp.check_output(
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
            temp,
        ]
    )
    stream = json.loads(raw)["streams"][0]
    expect = dict(
        width=WIDTH,
        height=HEIGHT,
        pix_fmt="gbrp12le",
        codec_name="ffv1",
        nb_read_packets=str(count),
        avg_frame_rate=str(FPS) + "/1",
    )
    demand(all(stream[k] == v for k, v in expect.items()), stream)
    result = (
        sp.check_output(
            [
                r.ENC,
                "-v",
                "error",
                "-nostdin",
                "-xerror",
                "-threads",
                "4",
                "-i",
                temp,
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
    demand(result == (folder / "input.sha").read_text().strip(), "Changed FFV1 data")
    return result.split("=")[1]


def record(key, trial=False):
    source = FILM[key]
    demand(key in NEW and Path(bpy.data.filepath) == source.path, source.path)
    scene = bpy.context.scene
    demand(
        not scene.render.use_motion_blur
        and scene["shot"] == key
        and scene.frame_end == source.count,
        key,
    )
    params = r.PRODUCTION
    count = 6 if trial else source.count
    started = time.monotonic()
    scene_sha = r.sha(source.path)
    demand(read(REVIEW / "sets" / (key + ".json"))["sha256"] == scene_sha, source.path)
    recipe = dict(
        file=source.path.name,
        scene_sha256=scene_sha,
        render_sha256={p.name: r.sha(p) for p in r.SETTINGS},
        settings=list(params),
        spatial_samples=params[2] ** 2 * params[-1],
        instantaneous=True,
        shutter=0,
        previous_frame_weight=0,
        fps=FPS,
        format="ffv1/gbrp12le",
    )
    uid = r.digest([recipe, key, 1, source.count])
    script = Path(__file__)
    identity = r.sha(script)
    cache = r.TEMP / uid[:20]
    if not trial and source.ledger.is_file() and source.can.is_file():
        old = read(source.ledger)
        if old["uid"] == uid and old["sha256"] == r.sha(source.can):
            print("CHECKED", key, flush=True)
            return
    print("STREAM", key, uid[:20], count, flush=True)
    rows = []
    hashes = set()
    former = []
    stage = None
    r.TEMP.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(prefix="stream-", dir=r.TEMP) as temp:
        folder = Path(temp)
        new = folder / "shot.png"
        with encoder(folder) as child:
            try:
                for f in range(1, count + 1):
                    tick = time.monotonic()
                    if r.STOP.exists():
                        raise InterruptedError("Paused before " + str(f))
                    # Only a single image and the rest of this take need space.
                    free = shutil.disk_usage(WORK).free
                    demand(
                        free > 8 * GIB + (count - f + 1) * 8 * 1024**2,
                        "Space for the remaining exposures",
                    )
                    orig = cache / f"{f:04d}.png"
                    log = orig.with_suffix(".json")
                    if orig.is_file() and log.is_file():
                        item = read(log)
                        demand(
                            item["frame"] == f and item["hash"] == r.verify(orig), orig
                        )
                        pick = orig
                        former.append(orig)
                    else:
                        demand(not trial, orig)
                        if not stage:
                            scene.frame_set(1)
                            stage = r.Stage(scene, params)
                        d = stage.expose(f, new, bits=16)
                        item = dict(
                            frame=f,
                            hash=r.verify(new),
                            time=round(d, 3),
                            camera=scene.camera.name,
                        )
                        pick = new
                    demand(item["hash"] not in hashes, "Duplicate exposure " + str(f))
                    hashes.add(item["hash"])
                    rows.append(item)
                    with pick.open("rb") as frame:
                        shutil.copyfileobj(frame, child.stdin, length=1024 * 1024)
                    if pick == new:
                        new.unlink()
                    print("FRAME", f, round(time.monotonic() - tick, 3), flush=True)
                child.stdin.close()
                demand(child.wait() == 0, "FFV1 encode")
            finally:
                if child.poll() is None:
                    child.terminate()
                if stage:
                    stage.close()
        print("VERIFY", key, len(rows), flush=True)
        digest = decoded(folder, count)
        if trial:
            # Compare the pipe route to the original, frame-sequence route.
            for item in former:
                os.link(item, folder / item.name)
            other = r.seal(1, count, folder, folder / "batch.mkv")
            demand(digest == other, "Different decoded RGB")
            print("SAME PIXELS", key, count, digest, flush=True)
            return
        demand(
            r.sha(script) == identity and r.sha(source.path) == scene_sha,
            "Source changed",
        )
        demand(
            {p.name: r.sha(p) for p in r.SETTINGS} == recipe["render_sha256"],
            "Changed renderer",
        )
        path = source.can
        path.parent.mkdir(exist_ok=True, parents=True)
        source.ledger.parent.mkdir(exist_ok=True, parents=True)
        (folder / "transfer.mkv").replace(path)
        data = dict(
            uid=uid,
            slug=key,
            source=recipe,
            first=1,
            last=count,
            frames=count,
            seconds=round(time.monotonic() - started, 3),
            bytes=path.stat().st_size,
            sha256=r.sha(path),
            decoded_sha256=digest,
            exposures=rows,
            streamed=dict(script=script.name, sha256=identity, retained=len(former)),
        )
        r.save(source.ledger, data)
        for item in former:
            item.unlink()
            item.with_suffix(".json").unlink()
        if cache.is_dir() and not any(cache.iterdir()):
            cache.rmdir()
        print("SEALED", key, count, data["seconds"], data["bytes"], flush=True)


if __name__ == "__main__":
    slug, *options = sys.argv[sys.argv.index("--") + 1 :]
    record(slug, "--compare" in options)
