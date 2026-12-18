"""Independent all-frame check of the native sweep transforms, in boat space.
Run in Blender after loading either bridge scene. Compare each baked tip to
the trajectory that drove the rowers' two hand contacts and the foam field.
"""

import bpy, sys, json
from pathlib import Path
from mathutils import Quaternion, Vector, Euler

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plan import LAST, seconds
from deck import stroke, OARS, BLADE


def rotation(o, f):
    prop = (
        "rotation_quaternion" if o.rotation_mode == "QUATERNION" else "rotation_euler"
    )
    curves = {
        c.array_index: c for c in o.animation_data.action.fcurves if c.data_path == prop
    }
    angles = tuple(curves[k].evaluate(f) for k in range(len(curves)))
    return (
        Quaternion(angles).normalized()
        if prop == "rotation_quaternion"
        else Euler(angles).to_quaternion()
    )


def measure(o, i):
    gaps, offsets, turns = [], [], []
    prev = None
    for f in range(1, LAST + 1):
        q = rotation(o, f)
        axis = q @ Vector((0, 0, 1))
        ideal = stroke(seconds(f), *OARS[i])[1]
        diff = (axis - ideal).length
        gaps.append(BLADE * diff)
        offsets.append(0.737 * diff)
        if prev is not None:
            a = q.rotation_difference(prev).angle
            turns.append(min(a, 6.28318530718 - a))
        prev = q
    return dict(
        sweep=i + 1,
        frames=LAST,
        keys=o.rotation_mode,
        max_tip_error_m=max(gaps),
        worst_frame=gaps.index(max(gaps)) + 1,
        max_handle_error_m=max(offsets),
        max_turn_rad=max(turns),
        tip_over_5cm=[i + 1 for i, x in enumerate(gaps) if x > 0.05],
    )


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1 :]
    rods = sorted(
        [o for o in bpy.context.scene.objects if o.name.startswith("船橹 ")],
        key=lambda o: o.name,
    )
    assert len(rods) == 4
    result = [measure(o, i) for i, o in enumerate(rods)]
    print(
        [
            (r["sweep"], r["max_tip_error_m"], r["worst_frame"], len(r["tip_over_5cm"]))
            for r in result
        ],
        flush=True,
    )
    Path(args[0]).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    if "old" not in args:
        assert max(r["max_tip_error_m"] for r in result) < 0.00001
        assert max(r["max_turn_rad"] for r in result) < 0.16
