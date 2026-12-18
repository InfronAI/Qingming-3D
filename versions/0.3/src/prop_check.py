"""Check small moving props against the geometry actually saved on set."""

import bpy, sys
from pathlib import Path
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from production import save, sha
from story import ROOT, FILM, FPS
from negatives import read


def stage(slug):
    file = FILM[slug].path
    assert read(ROOT / "review/sets" / (slug + ".json"))["sha256"] == sha(file)
    bpy.ops.wm.open_mainfile(filepath=str(file), load_ui=False)
    return bpy.context.scene


def oranges(scene):
    return [o for o in scene.objects if o.name.startswith("橘子  ·")]


def spill():
    scene = stage("spill")
    fruit = sorted(oranges(scene), key=lambda o: o.name)
    basket = next(
        o for o in scene.objects if o.name.startswith("竹篮  ·  woven basket")
    )
    assert len(fruit) == 6
    separation = []
    lower = []
    rim = []
    for f in range(1, scene.frame_end + 1):
        scene.frame_set(f)
        inv = basket.matrix_world.inverted()
        points = np.array([inv @ o.matrix_world.translation for o in fruit])
        ij = np.triu_indices(6, k=1)
        separation.append(
            float(np.linalg.norm(points[ij[0]] - points[ij[1]], axis=1).min()) - 0.096
        )
        lower.append(float(min(o.matrix_world.translation.z for o in fruit)) - 0.048)
        d = np.linalg.norm(points[:, :2], axis=1)
        rim.append(float(np.hypot(d - 0.247, points[:, 2] - 0.215).min()) - 0.060)
    assert min(separation) > 0.005 and min(lower) > -1e-5 and min(rim) > -0.003
    landed = [(o.name, np.array(o.matrix_world)) for o in fruit]
    return dict(
        moving=len(fruit),
        frames=scene.frame_end,
        orange_separation_m=min(separation),
        rim_clearance_m=min(rim),
        ground_clearance_m=min(lower),
    ), landed


def choice(landed):
    scene = stage("choice")
    scene.frame_set(1)
    fruit = next(o for o in scene.objects if o.name.startswith("拾起"))
    objects = [fruit] + sorted(oranges(scene), key=lambda o: o.name)
    changes = []
    for o, (name, position) in zip(objects, landed, strict=True):
        changes.append(float(np.max(abs(position - np.asarray(o.matrix_world)))))
    assert max(changes) < 1.0e-5, changes
    cast = [o for i in (915, 964) for o in scene.objects if o.get("person") == i]
    arms = [scene.objects[o["work"]] for o in cast]
    ids = []
    for o in arms:
        clay = next(
            i for i, s in enumerate(o.data.materials) if s.name.startswith("Clay ")
        )
        ids.append(
            sorted(
                {
                    i
                    for p in o.data.polygons
                    if p.material_index == clay
                    for i in p.vertices
                }
            )
        )
    samples = []
    for f in range(1, scene.frame_end + 1):
        scene.frame_set(f)
        graph = bpy.context.evaluated_depsgraph_get()
        p = fruit.matrix_world.translation[:]
        gaps = []
        for o, index in zip(arms, ids):
            hand = o.evaluated_get(graph)
            verts = np.empty((len(hand.data.vertices), 3), "f")
            hand.data.vertices.foreach_get("co", verts.ravel())
            m = np.asarray(hand.matrix_world)
            x = verts[index] @ m[:3, :3].T + m[:3, 3]
            dist = np.linalg.norm(x - p, axis=1)
            gaps.append(float(dist.min() - 0.048))
        samples.append(gaps)
    test = np.array(samples)
    nearest = test.min(axis=1)
    # Allow soft contact with the rounded peel and a small measurement
    # bias for the proxy sphere. No empty hand-off or deep intersections.
    assert test.min() > -0.004 and nearest[28:].max() < 0.002
    return dict(
        frames=scene.frame_end,
        transition_max=max(changes),
        penetration_m=-float(test.min()),
        largest_gap_while_carried_m=float(nearest[28:].max()),
        shared_frames=(np.where(test.max(axis=1) < 0.002)[0] + 1).tolist(),
    )


def needle():
    sc = stage("sew")
    ob = next(o for o in sc.objects if "fine sewing needle" in o.name)
    turns = []
    previous = None
    for f in range(1, sc.frame_end + 1):
        sc.frame_set(f)
        q = ob.matrix_world.to_quaternion()
        if previous is not None:
            turns.append(
                float(np.rad2deg(2 * np.arccos(min(1.0, abs(q.dot(previous))))))
            )
        previous = q
    assert max(turns) < 26.0
    return dict(frames=sc.frame_end, max_rotation_degrees=max(turns))


if __name__ == "__main__":
    a, landed = spill()
    b = choice(landed)
    c = needle()
    doc = dict(spill=a, choice=b, sew=c)
    print("PROPS", doc)
    save(ROOT / "review/props.json", doc)
