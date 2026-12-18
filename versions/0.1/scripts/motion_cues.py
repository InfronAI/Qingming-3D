"""Read evaluated movement from the seven exterior shots for the stereo Foley edit."""

from pathlib import Path
import bpy, json, sys
from mathutils import Vector as V
from math import hypot, floor, ceil

root = Path.cwd()
sys.path.insert(0, str(root / "scripts"))
from surface import Surface, read, feelers, crossing

timeline = json.loads((root / "timeline.json").read_text())
fps = 24
length = {name: duration * fps for name, duration, title in timeline}
start = 0
events = []

for shot, seconds, label in timeline:
    if shot not in ("creek", "city", "market", "shop", "gate", "street", "return"):
        start += seconds
        continue
    bpy.ops.wm.open_mainfile(filepath=str(root / (shot + ".blend")))
    s = bpy.context.scene
    assert s.render.fps == fps and s.frame_end == fps * seconds
    shoes = []
    for actor in s.objects:
        if not actor.name.startswith("pedestrian_") or not actor.get("mps"):
            continue
        pair = sorted(
            (o for o in actor.children if o.name.startswith("Shoe")), key=lambda o: o.name
        )
        assert len(pair) == 2
        for j, shoe in enumerate(pair):
            shoes.append((actor, shoe, j))
    sensors = feelers(s)
    water = Surface(s.objects["Current"]) if sensors else None
    poles = [o for o in sensors if o.name.startswith("Quant")]
    triggers = {
        (o["source"], o["trigger"]): o for o in s.objects if "trigger" in o and "source" in o
    }
    boats = [o for o in s.objects if o.name.startswith("Sampan")]
    ducks = [o for o in s.objects if o.name.startswith("Mallard") and o.parent is None]
    previous = {}
    samples = {o: [] for o in boats + poles}

    def record(kind, obj, f, point, extra=None):
        vec = s.camera.matrix_world.inverted() @ point
        distance = vec.length
        pan = vec.x / max(0.7, hypot(vec.x, vec.z))
        if kind == "step" and distance > 12:
            return
        rec = {
            "shot": shot,
            "kind": kind,
            "actor": obj.name,
            "frame": f,
            "time": round(start + (f - 1) / fps, 7),
            "distance": round(distance, 4),
            "pan": round(pan, 4),
            "behind": vec.z > 0,
        }
        if extra:
            rec.update(extra)
        events.append(rec)

    # Use the analytical heel strike between rendered frames. The heel and
    # camera are evaluated together, including at the continuous gate cut.
    phase_offset = length["gate"] if shot == "street" else 0
    strikes = []
    for actor, shoe, j in shoes:
        cycle = fps * actor["period"]
        phase = actor["phase"] + 0.5 * j + phase_offset / cycle
        for step in range(ceil(phase), ceil(phase + s.frame_end / cycle)):
            f = 1 + (step - phase) * cycle
            assert 1 <= f < s.frame_end + 1
            strikes.append((f, actor, shoe, j))
    for f, actor, shoe, j in sorted(strikes, key=lambda row: row[0]):
        s.frame_set(floor(f), subframe=f - floor(f))
        p = shoe.matrix_world.translation
        deck = shot == "creek" or (
            shot in ("city", "return", "market") and abs(p.y) < 2.9 and abs(p.x) < 14
        )
        surface = "timber" if deck else ("stone" if abs(p.x) > 2.51 or abs(p.y) < 3.2 else "earth")
        record("step", actor, round(f, 7), p, {"shoe": j, "surface": surface})

    for f in range(1, s.frame_end + 1):
        s.frame_set(f)
        if water:
            water.update()
        for o, sensor in sensors.items():
            immersion, point = read(sensor, water)
            if o in previous and (event := crossing(o, previous[o][0], immersion)):
                pulse = triggers.pop((o.name, f))
                assert event == pulse["event"]
                record(event, o, f, pulse.matrix_world.translation)
            if o in poles and o in previous and 0 <= immersion:
                speed = (point - previous[o][1]).length * fps
                samples[o].append((speed, f, point.copy()))
            previous[o] = (immersion, point.copy())
        for o in boats:
            p = o.matrix_world @ V((0, -1.72, 0.357))
            samples[o].append((-(p - s.camera.matrix_world.translation).length, f, p.copy()))
        for o in ducks:
            # The two beaks dip at separate beats and turn back to face each other.
            i = int("hen" in o.name)
            if f == round(fps * (2.51 - 1.52 * i)):
                record("duck_call", o, f, o.matrix_world.translation)
    assert not triggers
    for o, items in samples.items():
        if not items:
            continue
        if o in boats:
            _, f, p = max(items, key=lambda row: row[0])
            s.frame_set(f)
            record("hull", o, f, p)
        else:
            for j in range(1, len(items) - 1):
                v, f, p = items[j]
                if v > 1 and v > items[j - 1][0] and v > items[j + 1][0]:
                    s.frame_set(f)
                    record("push", o, f, p, {"speed": round(v, 3)})
    start += seconds
events.sort(key=lambda e: e["time"])
assert start == 60
summary = {k: sum(e["kind"] == k for e in events) for k in sorted(set(e["kind"] for e in events))}
print("CUES", summary)
(root / "assets" / "movement.json").write_text(json.dumps(events, indent=2, ensure_ascii=False))
