"""Surface contact in the near arms of the two actors, not bounding boxes.

In a rehearsal, the girl's hand was properly hidden by a raised sleeve
for a moment, then reappeared *through* it. Evaluate the left arm of the
boatman and the right arm of the child in their actual world poses. Require
no intersecting triangles in any shot frame, as well as a contact interval
with the fingertips close enough to rest on the sleeve.
"""

import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from production import REVIEW, demand, save, sha
from prop_check import stage
from story import FILM
from wardrobe import groups

SHOT = FILM["embrace"]


class NearArm:
    def __init__(self, scene, actor_id, side):
        root = next(o for o in scene.objects if o.get("person") == actor_id)
        self.object = scene.objects[root["work"]]
        mesh = self.object.data
        size = len(mesh.vertices)
        sleeves = groups(mesh)
        demand(len(sleeves) == 2 and sleeves[0] == 120, root.name)
        a = sleeves[side] - 120
        b = sleeves[1] - 120 if side == 0 else size
        self.palm = slice(a + 570, b)
        self.faces = []
        self.cloth = []
        for triangle in mesh.loop_triangles:
            points = tuple(triangle.vertices)
            if min(points) >= a and max(points) < b:
                self.faces.append(points)
                if min(points) >= a + 120 and max(points) < a + 570:
                    self.cloth.append(points)
        demand(len(self.faces) > len(self.cloth) > 400, "Sleeve topology")
        self.points = np.empty((size, 3), np.float32)

    def sample(self, graph):
        o = self.object.evaluated_get(graph)
        matrix = np.array(o.matrix_world)
        o.data.vertices.foreach_get("co", self.points.ravel())
        p = self.points @ matrix[:3, :3].T + matrix[:3, 3]
        tree = BVHTree.FromPolygons(p, self.faces, all_triangles=True)
        return tree, p


def check():
    scene = stage(SHOT.slug)
    father = NearArm(scene, 24, 1)
    daughter = NearArm(scene, 915, 0)
    contact = (32, 115)
    hits = []
    distances = []
    for f in range(1, scene.frame_end + 1):
        scene.frame_set(f)
        graph = bpy.context.evaluated_depsgraph_get()
        dad, blue = father.sample(graph)
        girl, red = daughter.sample(graph)
        hits.append(len(dad.overlap(girl)))
        cuff = BVHTree.FromPolygons(blue, father.cloth, all_triangles=True)
        distances.append(min(cuff.find_nearest(p)[-1] for p in red[daughter.palm]))
    close = distances[contact[0] - 1 : contact[1]]
    record = {
        "source": sha(SHOT.path),
        "frames": len(hits),
        "intersection_pairs": sum(hits),
        "collisions": [f for f, h in enumerate(hits, 1) if h],
        "hold": list(contact),
        "hold_max_m": max(close),
        "hold_min_m": min(close),
        "gap_m": distances,
    }
    print(
        "EMBRACE",
        len(hits),
        "frames",
        sum(hits),
        "crossings, palm distance",
        min(close),
        max(close),
        flush=True,
    )
    demand(len(hits) == SHOT.count == 144 and not any(hits), record["collisions"])
    demand(
        max(close) < 0.0025 and distances[0] > 0.12 and distances[-1] > 0.05,
        "Hand contact",
    )
    save(REVIEW / "embrace.json", record)


if __name__ == "__main__":
    check()
