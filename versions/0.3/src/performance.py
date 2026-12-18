"""Measure footfalls, basket bounces, water drops and the spool's turns
from the published .blend files. Positions include the animated camera.
"""

import bpy, sys, json, hashlib
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

sys.path.insert(0, str(Path(__file__).resolve().parent))
from story import ROOT, FILM, FPS
from math import pi, floor, sqrt

FEET = "rush carry launch reel wind pursuit spill choice find echo runhome return embrace".split()
WIND = "launch reel wind higher strain echo together home".split()
DROPS = ["fall", "rescue"]
SOURCES = sorted(set(FEET + WIND + DROPS), key=lambda k: FILM[k].order)


def location(scene, p):
    cam = scene.camera
    x, y, depth = world_to_camera_view(scene, cam, p)
    pan = min(0.89, max(-0.89, 1.58 * (x - 0.5)))
    if depth < 0:
        pan *= -1
    dist = (cam.matrix_world.translation - p).length
    return round(pan, 4), round(dist, 4)


def landings(s, shot):
    # The last visible key is just above the surface. Solve the remainder
    # of the ballistic trajectory to sub-frame accuracy for the Foley track.
    results = []
    intervals = {}
    for o in s.objects:
        if not o.name.startswith("水珠  ·"):
            continue
        zs = next(
            (
                c
                for c in o.animation_data.action.fcurves
                if c.data_path == "location" and c.array_index == 2
            ),
            None,
        )
        if not zs or len(zs.keyframe_points) < 2:
            continue
        f, z = zs.keyframe_points[-1].co
        g = 9.809
        vz = (z - zs.keyframe_points[-2].co.y) * FPS - 0.5 * g / FPS
        t = (vz + sqrt(max(0.0, vz * vz + 2 * g * z))) / g
        # Arcs born 4 mm above the surface may have their last key
        # just below z=0. Include those early impacts as well.
        assert -1 / FPS < t < 1.01 / FPS, (shot.slug, f, t)
        intervals.setdefault(round(f), []).append((o, t, abs(vz - t * g)))
    for f, contacts in sorted(intervals.items()):
        s.frame_set(f)
        for o, t, v in contacts:
            p = o.matrix_world.translation
            p.z = 0.0
            pan, distance = location(s, p)
            at = shot.start + (f - 1) / FPS + t
            results.append(
                dict(
                    t=round(at, 5),
                    f=round(at * FPS) + 1,
                    shot=shot.slug,
                    event="drop",
                    pan=pan,
                    distance=distance,
                    value=round(v, 4),
                )
            )
    print("DROPS", shot.slug, len(results), flush=True)
    return results


def measure(k):
    shot = FILM[k]
    bpy.ops.wm.open_mainfile(filepath=str(shot.path), load_ui=False)
    s = bpy.context.scene
    assert s.get("shot") == k
    if k in DROPS:
        return landings(s, shot)
    person = next(o for o in s.objects if o.get("person") == 915)
    shoes = s.objects[person["footing"]]
    mesh = shoes.data
    ids = {i for i, m in enumerate(mesh.materials) if m.name.startswith("Hide sole")}
    allv = sorted(
        set(
            i
            for poly in mesh.polygons
            if poly.material_index in ids
            for i in poly.vertices
        )
    )
    assert len(allv) == 56, (k, len(allv))
    reel = next((o for o in person.children_recursive if "轮与线" in o.name), None)
    if k in WIND:
        assert reel, (k, person.name)
    fruit = (
        [o for o in s.objects if o.name.startswith("橘子  ·")] if k == "spill" else []
    )
    if k == "spill":
        assert len(fruit) == 6
    who = [-1, 1]
    steps = {side: [] for side in who}
    rotation = []
    falls = {o.name: [] for o in fruit}
    for frame in range(1, shot.count + 1):
        s.frame_set(frame)
        if k in FEET:
            ob = shoes.evaluated_get(bpy.context.evaluated_depsgraph_get())
            for j, side in enumerate(who):
                pts = [ob.data.vertices[i].co for i in allv[j * 28 : (j + 1) * 28]]
                p = min(pts, key=lambda p: p.z)
                pan, distance = location(s, ob.matrix_world @ p)
                steps[side].append((p.z, pan, distance))
        if k in WIND:
            pan, distance = location(s, reel.matrix_world.translation)
            rotation.append((float(reel.rotation_euler.y), pan, distance))
        for o in fruit:
            p = o.matrix_world.translation
            falls[o.name].append((p.z, *location(s, p)))
    cues = []

    def cue(at, kind, pan, distance, value):
        t = round(shot.start + at / FPS, 5)
        cues.append(
            dict(
                t=t,
                f=shot.first + round(at),
                shot=k,
                event=kind,
                pan=pan,
                distance=distance,
                value=round(value, 4),
            )
        )

    for side, track in steps.items():
        # Ignore a little tiptoe and weight transfers by feet still planted.
        height = 0
        for i, (z, pan, d) in enumerate(track):
            height = max(height, z)
            if z < 0.012 and height > 0.047:
                cue(i, "step", pan, d, height * side)
                height = 0
    for name, track in falls.items():
        # A second contact can sit between two exposures on a short hop.
        # Reconstruct the first ballistic arc from the descending samples.
        # The same coefficient of restitution as lanes.fruit_pose fixes
        # the duration of the next hop. Validate both against the film.
        floor_z = track[-1][0]
        g = 9.81
        i = next(
            i
            for i in range(3, len(track) - 1)
            if track[i][0] < floor_z + 0.083 and track[i][0] <= track[i + 1][0]
        )
        n = i - 1
        delta = track[n][0] - floor_z
        vz = (track[n][0] - track[n - 1][0]) * FPS - 0.5 * g / FPS
        assert delta > 0 and vz < 0, (name, n, delta, vz)
        speed = sqrt(vz * vz + 2 * g * delta)
        first = n + (speed + vz) * FPS / g
        for j, contact in enumerate((first, first + 2.0 * 0.36 * speed * FPS / g)):
            z, pan, d = track[round(contact)]
            assert z - floor_z < (0.106 if j == 0 else 0.037), (name, contact, z)
            cue(contact, "bounce", pan, d, j)
    for i in range(1, len(rotation)):
        phi, pan, d = rotation[i]
        last = rotation[i - 1][0]
        delta = phi - last
        if abs(delta) * FPS < 1.93:
            continue
        # Two tiny clicks per turn. Interpolate in angle, not image space.
        a, b = sorted((last, phi))
        for z in range(floor(a / pi) + 1, 1 + floor(b / pi)):
            cue(i - 1 + (z * pi - last) / delta, "reel", pan, d, abs(delta) * FPS)
    print("CUES", k, len(cues), flush=True)
    return cues


if __name__ == "__main__":
    inputs = {}
    points = []
    for k in SOURCES:
        points += measure(k)
        inputs[k] = json.loads((ROOT / "review/sets" / (k + ".json")).read_bytes())[
            "sha256"
        ]
    out = ROOT / "review/performance.json"
    result = dict(scene_sha256=inputs, marks=sorted(points, key=lambda r: r["t"]))
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print("MEASURED", len(points), flush=True)
