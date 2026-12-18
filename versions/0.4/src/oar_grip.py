"""Check hand registration against the real moving shaft in the hull shot.

Measure the articulated palm, evaluated from the saved mesh. Comparing the
oar's direction against a formula alone cannot detect a slip in a hand key.
The independent camera-space result is recorded in pixels at 2160 x 1080.
"""

from pathlib import Path
import sys

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from highspeed import OARS, STEM, SPEED, Fraction, sample_sweep
from negatives import BRIDGE
from production import ROOT, REVIEW, demand, save, sha
from story import WIDTH, FPS

ORIGINAL = ROOT.parent / "0.2/scenes/Rainbow.blend"


class Hands:
    def __init__(self, scene, number):
        actor = next(o for o in scene.objects if o.get("person") == 30 + number)
        self.arms = scene.objects[actor["work"]]
        mesh = self.arms.data
        caps = [min(p.vertices) for p in mesh.polygons if p.loop_total == 10]
        demand(
            len(caps) == 4 and all(caps[i + 1] - caps[i] == 60 for i in (0, 2)),
            (actor.name, caps),
        )
        self.indices = np.array(caps[::2])[:, None] + np.arange(70)[None, :]
        self.cloud = np.empty((len(mesh.vertices), 3), np.float32)

    def read(self, graph):
        evaluated = self.arms.evaluated_get(graph)
        evaluated.data.vertices.foreach_get("co", self.cloud.ravel())
        palms = self.cloud[self.indices].astype(np.float64)
        # Ellipsoid built by figure.fingers. The grip centre is 36 mm
        # along the inward radius of the palm (radius 33 mm). Reconstruct
        # both hand positions using only points on the deformed skin.
        centres = palms.mean(axis=1)
        radius = palms[:, 30] - centres
        grips = centres + radius * (36 / 33)
        world = np.asarray(evaluated.matrix_world)
        return grips @ world[:3, :3].T + world[:3, 3], np.linalg.norm(
            radius, axis=1
        ) / 0.033


def project(p, view, focal):
    points = p @ view[:3, :3].T + view[:3, 3]
    demand((points[:, 2] < 0).all(), "Behind camera")
    return -focal * points[:, :2] / points[:, 2:3]


def inspect():
    path = Path(bpy.data.filepath).resolve()
    demand(path in (BRIDGE, ORIGINAL), path)
    current = path == BRIDGE
    s = bpy.context.scene
    clock = Fraction(s)
    rods = sorted(
        (o for o in s.objects if o.name.startswith("船橹 ")), key=lambda o: o.name
    )
    demand(len(rods) == 4, "Four shafts expected")
    if current:
        for rod, params in zip(rods, OARS, strict=True):
            sample_sweep(rod, params)
    hands = [Hands(s, i) for i in range(4)]
    rows = []
    rate = SPEED if current else 1
    for i in range(STEM.count * rate):
        f = STEM.origin + i / rate
        clock.frame_set(f)
        graph = bpy.context.evaluated_depsgraph_get()
        camera = s.camera
        view = np.array(camera.matrix_world.normalized().inverted())
        focal = WIDTH * camera.data.lens / camera.data.sensor_width
        for j, (rod, pair) in enumerate(zip(rods, hands, strict=True)):
            actual, radii = pair.read(graph)
            pose = np.asarray(rod.evaluated_get(graph).matrix_world)
            # Right hand nearer the pivot, left hand farther up the shaft.
            targets = pose[:3, 3] - np.array([0.540, 0.737])[:, None] * pose[:3, 2]
            delta = actual - targets
            dist = np.linalg.norm(delta, axis=1)
            pix = np.linalg.norm(
                project(actual, view, focal) - project(targets, view, focal), axis=1
            )
            rows.append(
                dict(
                    sweep=j + 1,
                    frame=f,
                    error_mm=np.round(1000 * dist, 4).tolist(),
                    pixels=np.round(pix, 5).tolist(),
                    palm_radius_ratio=np.round(radii, 6).tolist(),
                )
            )
    peak = max(rows, key=lambda r: max(r["error_mm"]))
    max_error = max(peak["error_mm"])
    max_pixels = max(max(r["pixels"]) for r in rows)
    radius = min(min(r["palm_radius_ratio"]) for r in rows)
    result = dict(
        source=sha(path),
        fps=FPS * rate,
        exposures=STEM.count * rate,
        hands=8,
        positions=len(rows) * 2,
        units="Euclidean mm and 2160x1080 px, right / left",
        worst=peak,
        max_gap_mm=max_error,
        max_projected_px=max_pixels,
        min_radius_ratio=radius,
        frames=rows,
    )
    suffix = "after" if current else "before"
    print(
        "GRIP",
        suffix,
        peak,
        "maximum px",
        max_pixels,
        "minimum radius",
        radius,
        flush=True,
    )
    if current:
        demand(
            max_error < 2.0 and max_pixels < 0.5 and radius > 0.98,
            "Inspect hand registration",
        )
    save(REVIEW / f"oar-grip-{suffix}.json", result)


if __name__ == "__main__":
    inspect()
