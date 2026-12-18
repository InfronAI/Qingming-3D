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
BASE = np.stack(
    np.meshgrid(np.arange(WIDTH, dtype="f"), np.arange(HEIGHT, dtype="f")), axis=-1
)
DOWNSIZE = (WIDTH // 2, HEIGHT // 2)


class Plate:
    def __init__(self, path):
        self.path = path
        self.id = int(path.stem)
        raw = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
        if raw is None or raw.shape != (HEIGHT, WIDTH, 3) or raw.dtype != np.uint16:
            raise ValueError(f"需要 RGB 16 位图像 {path}")
        self.color = raw.astype("f") * (1 / 257)
        self.mono = cv2.cvtColor(self.color, LUMA)
        self.small = np.clip(
            np.rint(cv2.resize(self.mono, DOWNSIZE, interpolation=cv2.INTER_AREA)),
            0,
            255,
        ).astype(np.uint8)


class Pair:
    def __init__(self, left, right, solver):
        # Independent forward and return estimates let us identify occlusions
        # and reject unreliable neighbours instead of smearing fast subjects.
        self.forward = solver.calc(left.small, right.small, None)
        self.backward = solver.calc(right.small, left.small, None)

    def warp(self, dst, src):
        f, g = (
            (self.forward, self.backward)
            if dst.id < src.id
            else (self.backward, self.forward)
        )
        address = cv2.resize(f, (WIDTH, HEIGHT)) * 2
        source = address + BASE
        # The centres of the half-resolution pixels are at .5, 2.5, ...
        back = cv2.remap(
            g,
            source * 0.5 - 0.25,
            None,
            cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_REPLICATE,
        )
        v = address + 2 * back
        drift = v[:, :, 0] ** 2 + v[:, :, 1] ** 2
        col = cv2.remap(
            src.color, source, None, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE
        )
        difference = col - dst.color
        lum = cv2.cvtColor(difference, LUMA)
        delta = lum**2
        fields = cv2.boxFilter(np.minimum(delta, 160), -1, (5, 5))
        peak = cv2.max(
            cv2.max(abs(difference[:, :, 0]), abs(difference[:, :, 1])),
            abs(difference[:, :, 2]),
        )
        trust = 1.0 / (
            1 + drift * 0.79 + fields / 51.0 + (delta + 0.17 * peak**2) / 89.0
        )
        trust *= np.maximum(0, 1 - (peak / 19.0) ** 2)
        valid = (
            (source[:, :, 0] > 1)
            & (source[:, :, 1] > 1)
            & (source[:, :, 0] < WIDTH - 2)
            & (source[:, :, 1] < HEIGHT - 2)
        )
        trust[~valid] = 0
        return difference, trust * 0.69


def temper(current, adjacent):
    change = np.zeros_like(current.color)
    weight = np.ones((HEIGHT, WIDTH), np.float32)
    for edge, neighbor in adjacent:
        if edge is None:
            continue
        diff, w = edge.warp(current, neighbor)
        change += diff * w[..., None]
        weight += w
    d = change / weight[..., None]
    # Bound all channels by one common per-pixel factor, even on saturated
    # edges with opposite colour changes that cancel in the luma channel.
    absolute = cv2.max(cv2.max(abs(d[:, :, 0]), abs(d[:, :, 1])), abs(d[:, :, 2]))
    d *= (4.15 / np.maximum(4.15, absolute))[:, :, None]
    return current.color + d, dict(
        mean_change=round(float(np.mean(abs(d))), 5),
        max_change=round(float(np.max(abs(d))), 5),
        current_share=round(float(np.mean(1 / weight)), 5),
    )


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
    solver = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    last = None
    now = Plate(paths[0])
    left = None
    for i in range(len(paths)):
        nxt = Plate(paths[i + 1]) if i + 1 < len(paths) else None
        right = Pair(now, nxt, solver) if nxt else None
        plate, meta = temper(now, [(left, last), (right, nxt)])
        yield now, plate, meta
        last, now, left = now, nxt, right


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
            demand(info["max_change"] < 4.4, f"复看时间滤波 {src.id}")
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
