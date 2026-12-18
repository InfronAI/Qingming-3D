"""Verify the two market carts on the reopened Blender sets.
Measure the moving meshes on both sides of each cut. This also catches
changes of phase between two cameras with different local frame numbers.
"""

import sys
from pathlib import Path
from math import ceil, hypot, radians
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from production import REVIEW, demand, save, sha
from story import FILM, FPS
from negatives import read

SHOTS = ["landing", "barrow", "inn", "balcony"]
REPORT = REVIEW / "cart-motion.json"
ORIGIN = FILM["barrow"].start


def only(obj, name):
    results = [o for o in obj.children if o.name.startswith(name)]
    demand(len(results) == 1, (name, [o.name for o in results]))
    return results[0]


def identify(root):
    link = root["lead_animal"]
    lead = bpy.context.scene.objects.get(link)
    bars = only(root, "车身")
    wheel = only(root, "辋毂")
    cords = [o for o in root.children if o.name.startswith("车挽索")]
    demand(lead and len(cords) == 2, link)
    return bars, wheel, cords, lead, only(lead, "鞍鞯")


def terminal(obj, dg, end):
    o = obj.evaluated_get(dg)
    net = o.data
    demand(len(net.vertices) == 8 * 18, o.name)
    offset = 8 * 17 if end else 0
    origin = Vector()
    for i in range(8):
        origin += net.vertices[offset + i].co
    return o.matrix_world @ (origin / 8.0)


def off_ring(p, center, r):
    # Ring planes run parallel to the local XZ plane on both sides.
    v = p - Vector(center)
    return hypot(v.y, hypot(v.x, v.z) - r)


def inspect(lead_no, root, rig, dg):
    bars, wheel, cords, lead, back = rig
    delta = root.matrix_world.inverted() @ lead.matrix_world.translation
    lead_error = (delta - Vector((root["yoke_x"], 0, 0))).length
    a_err = []
    b_err = []
    lengths = []
    signs = set()
    for cord in cords:
        p = terminal(cord, dg, False)
        q = terminal(cord, dg, True)
        u = bars.matrix_world.inverted() @ p
        v = back.matrix_world.inverted() @ q
        s = 1 if u.y > 0 else -1
        signs.add(s)
        a_err.append(off_ring(u, (1.474, s * 0.344, 0.337), 0.058))
        b_err.append(off_ring(v, (0.37, s * 0.277, 1.001), 0.052) * lead.scale.x)
        lengths.append((q - p).length)
    demand(
        len(signs) == 2
        and max(a_err) < 0.011
        and max(b_err) < 0.012
        and lead_error < 0.0001,
        (lead_no, signs, a_err, b_err, lead_error),
    )
    return dict(
        x=root.matrix_world.translation.x,
        radians=wheel.rotation_euler.y,
        crossbar=max(a_err),
        harness=max(b_err),
        spacing=lead_error,
        length=lengths,
    )


def inspect_sound(doc):
    # Same four contact phases as caravan.legset. A step occurs at phase 0.
    cues = [r[0] for r in doc["cues"]["steps"] if 180 <= r[0] < 198 and r[2] == "驴蹄"]
    samples = []
    for idx, height, start, stop in [
        (16, 0.955, 181.51, 193.67),
        (24, 0.923, 188.28, 197.89),
    ]:
        rate = 0.913 / (height * 0.851)
        period = 32 / (24 * rate)
        for side in (0, 0.5):
            for fore in (0, 0.252):
                phase = idx * 0.463 * 24 / 32 + side + fore
                n = ceil((start - ORIGIN) / period + phase - 1.0e-9)
                while (time := ORIGIN + (n - phase) * period) < stop:
                    samples.append(time)
                    n += 1
    error = max(abs(t - q) for t, q in zip(sorted(cues), sorted(samples), strict=True))
    demand(error < 0.0001, "Contact phase changed")
    return dict(
        hooves=len(cues), max_event_time_error=round(error, 9), times=sorted(cues)
    )


def run():
    raws = {1: [], 2: []}
    scenes = {}
    boundaries = []
    total = 0
    for name in SHOTS:
        s = FILM[name]
        bpy.ops.wm.open_mainfile(filepath=str(s.path), load_ui=False)
        stage = bpy.context.scene
        roots = [o for o in stage.objects if "lead_animal" in o]
        demand(len(roots) == 2, name)
        pairs = {int(o["lead_animal"][-1]): (o, identify(o)) for o in roots}
        demand(set(pairs) == {1, 2}, name)
        if total:
            boundaries.append(total)
        for f in range(1, s.count + 1):
            stage.frame_set(f)
            dg = bpy.context.evaluated_depsgraph_get()
            for k, (o, rig) in pairs.items():
                demand(o["start_time"] == s.start - ORIGIN, name)
                raws[k].append(inspect(k, o, rig, dg))
            total += 1
        scenes[name] = sha(s.path)
        print("CART", name, s.count, flush=True)
    stats = []
    for k, rows in raws.items():
        gap = [b["x"] - a["x"] for a, b in zip(rows, rows[1:])]
        angle = [b["radians"] - a["radians"] for a, b in zip(rows, rows[1:])]
        distance = [abs(s - 0.913 / FPS) for s in gap]
        slip = [abs(s - r * 0.532) for s, r in zip(gap, angle, strict=True)]
        demand(
            max(distance) < 0.0001
            and max(slip) < 0.0001
            and max(angle) < radians(360 / 16 / 2),
            (k, max(distance), max(slip), max(angle)),
        )

        def peak(q):
            return round(max(q), 8)

        stats.append(
            dict(
                cart=k,
                frames=len(rows),
                max_tread_slip=peak(slip),
                max_advance_error=peak(distance),
                max_spacing_error=peak(row["spacing"] for row in rows),
                max_crossbar_error=peak(row["crossbar"] for row in rows),
                max_harness_error=peak(row["harness"] for row in rows),
                min_trace_length=min(min(row["length"]) for row in rows),
                max_trace_length=max(max(row["length"]) for row in rows),
                cut_slip=[slip[i - 1] for i in boundaries],
            )
        )
    score = REVIEW / "score.json"
    result = dict(
        scenes=scenes,
        frames=total,
        measure="metres, radians and seconds; cue time rounded in sound log",
        score=sha(score),
        audio=inspect_sound(read(score)),
        carts=stats,
        code=sha(Path(__file__)),
    )
    save(REPORT, result)
    print("CARTS", stats, "HOOVES", result["audio"]["hooves"])


if __name__ == "__main__":
    run()
