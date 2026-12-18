"""Check for interpolation-induced sleeve collapse in baked arm meshes.

RMS distance from each ring's centre is compared to the keyed radii on
either side. The check covers every exposure between keys for the close
puppets, independently of whether a cuff is visible to that camera.
"""

from pathlib import Path
import sys, bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from production import WORK, REVIEW, ROOT, sha, demand, save
from story import NEW, FILM
from negatives import read

STORE = WORK / "tailor"


def groups(mesh):
    # The foreground hand puppet has six 20-vertex forearm rings, followed
    # by 25 garment rows with 18 points each (sleeve, cap, trim, lining).
    sizes = np.empty(len(mesh.polygons), np.int32)
    mesh.polygons.foreach_get("loop_total", sizes)
    caps = np.flatnonzero(sizes == 20).tolist()
    starts = []
    for f in caps:
        if f - 1 in caps:
            continue
        first = min(mesh.polygons[f].vertices)
        if f + 1 in caps:
            start = first + 120
            if sorted(mesh.polygons[f + 2].vertices) == [
                start,
                start + 1,
                start + 18,
                start + 19,
            ]:
                starts.append(start)
    return starts


def centred(points):
    return points - points.mean(-2, keepdims=True)


def rate(delta):
    return np.sqrt((delta**2).sum(axis=3).mean(axis=2))


def assess(raw, frames):
    times = np.diff(frames)
    x = centred(raw)
    examined = 0
    minimum = 1.0
    worst = None
    for d in range(1, max(times)):
        where = np.flatnonzero(times > d)
        weight = (d / times[where]).astype(np.float32)[:, None, None, None]
        a, b = x[where], x[where + 1]
        blend = rate(a * (1.0 - weight) + b * weight)
        mix = weight[:, :, 0, 0]
        norm = (1.0 - mix) * rate(a) + mix * rate(b)
        ratio = np.min(blend / np.maximum(norm, 0.00001), axis=1)
        j = int(np.argmin(ratio))
        if ratio[j] < minimum:
            minimum = float(ratio[j])
            worst = int(frames[where[j]] + d)
        examined += len(where)
    return dict(inbetweens=examined, minimum_ratio=round(minimum, 6), worst_frame=worst)


def inspect(scene):
    audit = []
    for obj in scene.objects:
        if (
            obj.type != "MESH"
            or not obj.name.startswith("臂与手")
            or not obj.data.shape_keys
        ):
            continue
        if not obj.parent or obj.parent.get("person") not in (24, 915, 946, 964):
            continue
        mesh = obj.data
        starts = groups(mesh)
        if len(starts) != 2:
            continue
        ks = mesh.shape_keys
        samples = ks.key_blocks
        frames = np.array([1] + [int(sk.name) for sk in samples[1:]])
        assert np.all(np.diff(frames) > 0)
        poses = np.empty((len(samples), len(mesh.vertices), 3), np.float32)
        for k, row in enumerate(samples):
            row.data.foreach_get("co", poses[k].ravel())
        for side, start in enumerate(starts):
            raw = poses[:, start : start + 450].reshape((len(poses), 25, 18, 3))
            # Coincident rim loops are a topology witness.
            if np.max(np.abs(raw[:, 8] - raw[:, 13])) > 0.00005:
                raise ValueError((obj.name, start))
            check = assess(raw, frames)
            demand(check["inbetweens"] + len(poses) == int(frames[-1]), obj.name)
            audit.append(
                dict(actor=obj.parent.name, side=side, keys=len(poses), **check)
            )
    return audit


def scan(slug):
    p = FILM[slug].path
    store = STORE / (slug + ".json")
    key = [sha(p), sha(Path(__file__))]
    if store.is_file() and read(store)["key"] == key:
        return read(store)["rows"]
    bpy.ops.wm.open_mainfile(filepath=str(p), load_ui=False)
    data = inspect(bpy.context.scene)
    save(store, dict(key=key, rows=data))
    print(
        "WARDROBE",
        slug,
        len(data),
        [(r["side"], r["minimum_ratio"]) for r in data],
        flush=True,
    )
    return data


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1 :]
    test = {slug: scan(slug) for slug in (args or NEW)}
    checks = [r for records in test.values() for r in records]
    examined = sum(r["inbetweens"] for r in checks)
    worst = min(r["minimum_ratio"] for r in checks)
    print("SLEEVES", len(checks), examined, worst, flush=True)
    if not args:
        data = dict(
            sleeves=len(checks),
            exposures_between_keys=examined,
            minimum_ratio=worst,
            shots=test,
        )
        save(REVIEW / "wardrobe.json", data)
        demand(worst > 0.95, "Inspect the worst observed sleeve motion")
