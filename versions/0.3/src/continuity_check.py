"""Look for prop drift between the short, nine extended views, and close-ups.

Use Blender's native hierarchy after evaluation. A direct comparison by
feature frame would be wrong at the three inserts, which overlap the action
on the river. Check the latch on the paper swallow in its own local space.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from negatives import BRIDGE, STORY_BRIDGE, extra_shots
from production import REVIEW, demand, save, sha
from rail_check import read
from story import FILM, FPS
from tableau import TIME_AT_BRIDGE


def props(scene):
    oars = sorted(
        (o for o in scene.objects if o.name.startswith("船橹 ")), key=lambda o: o.name
    )
    boat = oars[0].parent
    father = [o for o in scene.objects if o.get("person") == 24]
    demand(len(father) == 1 and len(oars) == 4 and boat is not None, "Barge")
    demand(all(o.parent == boat for o in oars), "Rowlocks")
    return [boat, *father, *oars]


def sample(objects):
    matrices = np.asarray([o.matrix_world for o in objects], np.float64)
    demand(np.isfinite(matrices).all(), "Invalid world pose")
    return matrices


def peak(values):
    return max(values, default=0)


def child(scene):
    people = [o for o in scene.objects if o.get("person") == 915]
    demand(len(people) == 1, "One child at the rail")
    return people[0]


def swallow(scene):
    birds = [o for o in scene.objects if "wing" in o]
    demand(len(birds) == 1, [o.name for o in birds])
    return birds[0]


def watch():
    scene = read(BRIDGE)
    from bridgeviews import CATCH_POINT, HOOK, RAIL, TEAR

    rail, hook, latch = (v.copy() for v in (RAIL, HOOK, CATCH_POINT))
    objects = props(scene)
    keys = [o.name for o in objects]
    base = [None]
    count = scene.frame_end
    demand(count == FPS * 70, BRIDGE)
    for frame in range(1, count + 1):
        scene.frame_set(frame)
        base.append(sample(objects))
    print("REFERENCE", count, keys, flush=True)
    records = {}
    sources = {"reference": sha(BRIDGE)}
    for name in ["wide", *TIME_AT_BRIDGE]:
        wide = name == "wide"
        src = STORY_BRIDGE if wide else FILM[name].path
        scene = read(src)
        sources[name] = sha(src)
        offset = 0 if wide else TIME_AT_BRIDGE[name] * FPS
        demand(abs(float(scene.get("offset", 0)) * FPS - offset) < 0.001, src)
        roots = props(scene)
        demand([o.name for o in roots] == keys, ("Rig", name))
        girl = child(scene) if name in ("wide", "find", "call", "listen") else None
        bird = swallow(scene) if name in ("wide", "caught", "loose") else None
        shard = (
            next(o for o in scene.objects if "remnant" in o.name)
            if name == "loose"
            else None
        )
        wanted = (
            [
                f
                for k in extra_shots()
                for f in range(FILM[k].origin, FILM[k].origin + FILM[k].count)
            ]
            if wide
            else list(range(1, FILM[name].count + 1))
        )
        signals, pins, feet = [], [], []
        for f in wanted:
            scene.frame_set(f)
            t = (f - 1) / FPS
            diff = np.abs(sample(roots) - base[f + offset]).max(axis=(1, 2))
            signals.append(diff)
            if girl and (name != "find" or t >= 1.5):
                feet.append((girl.matrix_world.translation - rail).length)
                demand(not girl.hide_render, (name, f, "missing child"))
            if (
                bird
                and (name != "caught" or t >= 2.125)
                and (name != "loose" or t <= TEAR)
            ):
                pins.append((bird.matrix_world @ latch - hook).length)
                demand(not bird.hide_render, (name, f, "missing swallow"))
            if shard:
                pins.append((shard.matrix_world @ latch - hook).length)
        e = np.asarray(signals)
        i, j = np.unravel_index(int(e.argmax()), e.shape)
        row = {
            "offset_frames": offset,
            "frames": len(wanted),
            "world_max_abs": float(e[i, j]),
            "prop": keys[j],
            "local_frame": wanted[i],
            "reference_frame": wanted[i] + offset,
            "oar_max_abs": float(e[:, 2:].max()),
            "child_samples": len(feet),
            "child_m": peak(feet),
            "hook_samples": len(pins),
            "hook_m": peak(pins),
        }
        print("CHECK", name, row, flush=True)
        records[name] = row
    doc = {
        "source": sources,
        "nodes": keys,
        "reference_frames": count,
        "views": records,
    }
    demand(max(r["world_max_abs"] for r in records.values()) < 0.001, "Ship continuity")
    demand(max(r["child_m"] for r in records.values()) < 0.001, "Footing")
    demand(max(r["hook_m"] for r in records.values()) < 0.014, "Pin slips off the hook")
    save(REVIEW / "bridge-props.json", doc)


if __name__ == "__main__":
    watch()
