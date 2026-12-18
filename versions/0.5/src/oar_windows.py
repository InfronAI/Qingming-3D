"""Project the near blades and shafts through the actual hull camera.

Windows are measured before the renderer's spatial aperture samples. The
checks cover every main exposure including the quarter-frame slow study.
"""

import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from highspeed import Fraction, sample_sweep, SPEED, OARS, STEM
from negatives import BRIDGE
from production import REVIEW, demand, save, sha
from story import WIDTH, HEIGHT


def windows():
    s = bpy.context.scene
    demand(Path(bpy.data.filepath).resolve() == BRIDGE, BRIDGE)
    t = Fraction(s)
    rods = sorted(
        [o for o in s.objects if o.name.startswith("船橹 ")], key=lambda o: o.name
    )
    demand(len(rods) == 4, "Four oars expected")
    models = []
    for o, params in zip(rods, OARS, strict=True):
        sample_sweep(o, params)
        v = np.asarray([v.co[:] for v in o.data.vertices], np.float64)
        outer = v[v[:, 2] > 0.0]
        models.append([outer[outer[:, 2] < 1.85], outer[outer[:, 2] >= 1.7]])
    records = []
    near = None
    for i in range(STEM.count * SPEED):
        f = STEM.origin + i / SPEED
        t.frame_set(f)
        cam = s.camera
        inv = cam.matrix_world.normalized().inverted()
        matrices = [np.asarray(inv @ o.matrix_world) for o in rods]
        closest = sorted(sorted(range(4), key=lambda j: -matrices[j][2, 3])[:2])
        if near is None:
            near = closest
        demand(
            closest == near and near in ([0, 1], [2, 3]),
            ("Near side changed", closest, f),
        )
        focal = WIDTH * cam.data.lens / cam.data.sensor_width
        boxes = []
        for j in near:
            m = matrices[j]
            for points in models[j]:
                xyz = points @ m[:3, :3].T + m[:3, 3]
                demand(len(xyz) > 8 and xyz[:, 2].max() < -0.01, j)
                xy = xyz[:, :2] / (-xyz[:, 2:]) * [focal, -focal] + [
                    WIDTH / 2,
                    HEIGHT / 2,
                ]
                corners = np.r_[
                    np.floor(xy.min(0) - 10), np.ceil(xy.max(0) + 10)
                ].astype(np.int32)
                boxes.append(corners.tolist())
        records.append(dict(frame=f, xyxy=boxes))
    result = {
        "source": sha(BRIDGE),
        "image": [WIDTH, HEIGHT],
        "oars": [j + 1 for j in near],
        "rate": 96,
        "bounds": "shaft, blade for each oar, 10 px margin",
        "frames": records,
    }
    save(REVIEW / "oar-windows.json", result)
    print("PROJECTION", len(records), result["oars"], records[228], flush=True)


if __name__ == "__main__":
    windows()
