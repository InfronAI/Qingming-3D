"""Finish a shot from the native 16-bit RGB frames. No contributions across cuts."""

import json
import time

import cv2
import numpy as np

from production import (
    CUTS,
    FPS,
    HEIGHT,
    ROOT,
    WIDTH,
    WORK,
    cache,
    demand,
    render_key,
    save,
    sha,
    token,
    verify_frames,
)

cv2.setNumThreads(2)
cv2.ocl.setUseOpenCL(False)
LUMA = cv2.COLOR_BGR2GRAY
TIMELINE = WORK / "takes"
class Plate:
    def __init__(self, path):
        self.path = path
        self.id = int(path.stem)
        raw = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
        if raw is None or raw.shape != (HEIGHT, WIDTH, 3) or raw.dtype != np.uint16:
            raise ValueError(f"需要 RGB 16 位图像 {path}")
        self.color = raw.astype("f") * (1 / 257)


def balance(rgb, variant=1):
    # The scanned source is muted. Keep chroma in clothing and the river,
    # stop the bright clay merging with the cream sky, preserve deep shadow.
    if not variant:
        return rgb
    l = cv2.cvtColor(rgb, LUMA)
    x = np.clip(l * (1 / 255), 0, 1)
    split = x * (1 - x) * 4
    contrast = (x - 0.46) * split * 11.8
    color = rgb * (1.022) - l[..., None] * 0.022
    amber = (x - 0.29) * split
    color[:, :, 0] -= amber * 2.56
    color[:, :, 1] += split * 0.37
    color[:, :, 2] += amber * 1.8
    # Luma-only local contrast with a hard highlight guard.
    band = l - cv2.GaussianBlur(l, (0, 0), 0.86)
    veil = l - cv2.GaussianBlur(l, (0, 0), 3.52)
    detail = np.clip(0.129 * band + 0.051 * veil, -5.12, 5.12)
    tone = contrast + detail
    return color + tone[..., None] * variant


def as16(rgb):
    return np.rint(np.clip(rgb, 0, 255) * 257).astype("<u2")


def frames(paths):
    for path in paths:
        plate = Plate(path)
        yield plate, plate.color, dict(current_share=1.0, max_change=0.0, mean_change=0.0)


BYTES = WIDTH * HEIGHT * 6


def signature():
    return token(
        [render_key(), sha(ROOT / "src/dailies.py"), np.__version__, cv2.__version__]
    )


def directory():
    return TIMELINE / signature()[:18]


def product(slug):
    i = list(CUTS).index(slug)
    return directory() / f"{i + 1:02}-{slug}.bgr"


def finish(slug, force=False):
    path = product(slug)
    path.parent.mkdir(exist_ok=True, parents=True)
    log = path.with_suffix(".json")
    key = signature()
    a, b = CUTS[slug]
    total = b - a + 1
    ledger = verify_frames({slug})
    idcode = token([m["sha256"] for m in ledger])
    if log.is_file() and path.is_file() and not force:
        got = json.loads(log.read_bytes())
        if (
            got["key"] == key
            and got["frames"] == idcode
            and path.stat().st_size == total * BYTES
            and got["sha256"] == sha(path)
        ):
            print("已核对", path.name)
            return got
    paths = [cache() / f"{f:04d}.png" for f in range(a, b + 1)]
    temp = path.with_suffix(".partial.bgr")
    rows = []
    begin = time.monotonic()
    last = None
    import hashlib

    digest = hashlib.sha256()
    with temp.open("wb") as file:
        for src, raw, info in frames(paths):
            take = as16(balance(raw))
            view = memoryview(take).cast("B")
            digest.update(view)
            demand(file.write(view) == BYTES, "写入长度不符")
            current = cv2.cvtColor(take, cv2.COLOR_BGR2GRAY)
            delta = (
                round(float(cv2.absdiff(current, last).mean() / 257), 6)
                if last is not None
                else None
            )
            info.update(
                frame=src.id,
                avg_y=round(float(np.mean(current) / 257), 5),
                mean_y_change=delta,
                black=round(float(np.mean(current < 257)), 7),
                white=round(float(np.mean(current > 65400)), 7),
            )
            demand(last is None or delta > 0.00005, f"相邻帧重复 {src.id}")
            demand(info["current_share"] == 1.0, f"出现帧混合 {src.id}")
            demand(0.49 < info["avg_y"] < 253, f"亮度异常 {src.id}")
            rows.append(info)
            last = current
            if len(rows) % 24 == 0 or len(rows) == total:
                print(
                    f"FINISH {slug} {len(rows)}/{total} · {time.monotonic() - begin:.2f}s",
                    flush=True,
                )
    demand(
        len(rows) == total and temp.stat().st_size == total * BYTES, "镜头缓存规格不符"
    )
    demand(key == signature() and digest.hexdigest() == sha(temp), "后期缓存校验失败")
    temp.replace(path)
    result = dict(
        key=key,
        frames=idcode,
        first=a,
        last=b,
        fps=FPS,
        width=WIDTH,
        height=HEIGHT,
        pixel_format="bgr48le",
        slug=slug,
        sha256=digest.hexdigest(),
        samples=rows,
    )
    save(log, result)
    return result


def finish_selected(slugs=(), force=False):
    todo = list(slugs or CUTS)
    demand(set(todo).issubset(CUTS), "请给出剪辑表里的镜头代号。")
    for slug in todo:
        finish(slug, force)
    print("后期缓存", directory().relative_to(ROOT))
