"""Check how the boatman puts his hands over the girl's on the reel.

Test the animated meshes in the final file. Compare the two arm pairs,
the wooden handles and rotating cheeks, plus head and upper body clearance.
Distances are measured from the outside hand to the inside hand.
"""

import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from embrace_check import NearArm
from production import REVIEW, demand, save, sha
from prop_check import stage
from story import FILM


class Surface:
    """World-space BVH for a mesh with stable topology and animated pose."""

    def __init__(self, root, marker):
        self.obj = next(o for o in root.children if marker in o.name)
        mesh = self.obj.data
        self.faces = [tuple(t.vertices) for t in mesh.loop_triangles]
        self.positions = np.empty((len(mesh.vertices), 3), np.float32)

    def sample(self, graph):
        o = self.obj.evaluated_get(graph)
        o.data.vertices.foreach_get("co", self.positions.ravel())
        m = np.array(o.matrix_world)
        p = self.positions @ m[:3, :3].T + m[:3, 3]
        return BVHTree.FromPolygons(p, self.faces, all_triangles=True)


def check():
    scene = stage("together")
    actor = [next(o for o in scene.objects if o.get("person") == k) for k in (24, 915)]
    wheel = next(o for o in actor[1].children if "reel" in o.name)
    details = [Surface(wheel, name) for name in ("handles", "wheel")]
    upper = [[Surface(o, key) for key in ("面 ·", "交领与系带")] for o in actor]
    hands = [[NearArm(scene, idx, side) for idx in (24, 915)] for side in (0, 1)]
    palms = [
        [face for face in girl.faces if min(face) >= girl.palm.start]
        for _, girl in hands
    ]
    contact = (14, 75)
    gaps = [[], []]
    collisions = []

    def test(a, b, tag):
        if a.overlap(b):
            collisions.append([f, tag])

    for f in range(1, scene.frame_end + 1):
        scene.frame_set(f)
        graph = bpy.context.evaluated_depsgraph_get()
        handle, rotor = [item.sample(graph) for item in details]
        dad, child = [[item.sample(graph) for item in pair] for pair in upper]
        for j, a in enumerate(dad):
            for k, b in enumerate(child):
                test(a, b, f"upper-{j}-{k}")
        for j, (outer, inner) in enumerate(hands):
            a, x = outer.sample(graph)
            b, y = inner.sample(graph)
            test(a, b, f"arms-{j}")
            test(a, handle, f"wood-{j}")
            test(a, rotor, f"reel-{j}")
            test(a, child[0], f"hair-{j}")
            inner_hand = BVHTree.FromPolygons(y, palms[j], all_triangles=True)
            gaps[j].append(min(inner_hand.find_nearest(p)[-1] for p in x[outer.palm]))
    held = [g[contact[0] - 1 : contact[1]] for g in gaps]
    maximum = max(max(x) for x in held)
    print(
        "REEL",
        scene.frame_end,
        "frames, hand clearance",
        maximum,
        "m, overlaps",
        len(collisions),
        collisions[:4],
        flush=True,
    )
    demand(scene.frame_end == FILM["together"].count == 144, scene.frame_end)
    demand(not collisions, collisions[:10])
    demand(maximum < 0.002 and min(g[-1] for g in gaps) > 0.05, "Closing or release")
    save(
        REVIEW / "reel-hands.json",
        {
            "source": sha(FILM["together"].path),
            "frames": scene.frame_end,
            "intersections": collisions,
            "contact_frames": list(contact),
            "contact_max_m": maximum,
            "nearest_distance_m": {"right": gaps[0], "left": gaps[1]},
        },
    )


if __name__ == "__main__":
    check()
