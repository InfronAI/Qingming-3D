"""A 96 fps take of the hull shot. Evaluate the actual rig at 1/96 s,
never tween pixels. Quarter frames use the same spatial sampling pattern
as the main camera. Integer-frame exposures are supplied by the film roll.
"""

from pathlib import Path
import json, sys, math
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from story import FILM, ROOT, FPS
from plan import seconds, smooth
from form import key, linear
from figure import outward
from deck import OARS, BLADE, PERIOD, stroke, zturn
from rushes import Stage, PRODUCTION, SETTINGS, seal, digest, sha, verify, save, STOP
from negatives import BRIDGE
from production import demand

STEM = FILM["hull"]
SPEED = 4
CAN = ROOT / "work/overcrank/hull.mkv"
NOTE = ROOT / "review/overcrank.json"


class Fraction:
    """Give the shader clock the same subframe that Blender evaluates."""

    def __init__(self, scene):
        self.scene = scene

    def __getattr__(self, name):
        return getattr(self.scene, name)

    def frame_set(self, t):
        self.scene.frame_set(int(t), subframe=t - int(t))
        assert math.isclose(self.frame_current, t, abs_tol=0.0001)

    @property
    def frame_current(self):
        return self.scene.frame_current + self.scene.frame_subframe


def sample_sweep(rod, params):
    # Densify one complete cycle, on a private in-memory action. The
    # integers are the approved motion keys, never overwritten here.
    previous = None
    for i in range(round(PERIOD * FPS * SPEED) + 1):
        frame = 1 + i / SPEED
        _, d, _, phase = stroke(seconds(frame), *params)
        q = (
            outward(d).to_matrix() @ zturn(0.87 * smooth(-math.cos(phase), 0, 1))
        ).to_quaternion()
        if previous is not None and previous.dot(q) < 0:
            q.negate()
        if i % SPEED:
            key(rod, frame, rotation_quaternion=q)
        previous = q
    linear(rod)


def run(render=False):
    scene = bpy.context.scene
    assert (
        Path(bpy.data.filepath).resolve() == BRIDGE and not scene.render.use_motion_blur
    )
    clock = Fraction(scene)
    clock.frame_set(STEM.origin)
    name = scene.camera.name
    fields = [
        BRIDGE,
        *SETTINGS,
        Path(__file__),
        *(ROOT / "src" / s for s in ("deck.py", "form.py", "figure.py", "plan.py")),
    ]
    source = {p.name: sha(p) for p in fields}
    settings = dict(
        rate=FPS * SPEED,
        source=source,
        settings=list(PRODUCTION),
        start=STEM.origin,
        count=STEM.count,
        shutter=0,
        previous_frame_weight=0,
        spatial_samples=64,
    )
    uid = digest(settings)
    if render and CAN.is_file() and NOTE.is_file():
        old = json.loads(NOTE.read_text())
        if old["uid"] == uid and sha(CAN) == old["sha256"]:
            print("HIGH SPEED camera record already verified")
            return
    folder = CAN.parent / uid[:18]
    folder.mkdir(parents=True, exist_ok=True)
    rods = sorted(
        [o for o in scene.objects if o.name.startswith("船橹 ")], key=lambda o: o.name
    )
    assert len(rods) == 4
    for rod, params in zip(rods, OARS):
        sample_sweep(rod, params)
    clock.frame_set(STEM.origin)
    stage = Stage(scene, PRODUCTION) if render else None
    previous = [None] * 4
    run = []
    seen = set()
    negatives = []
    for i in range(STEM.count * SPEED):
        if STOP.exists():
            raise SystemExit("Exposure paused")
        t = STEM.origin + i / SPEED
        expose = (i % SPEED) != 0
        clock.frame_set(t)
        if scene.camera.name != name:
            raise ValueError((t, scene.camera.name, name))
        turns = []
        gaps = []
        for j, rod in enumerate(rods):
            q = rod.rotation_quaternion.normalized()
            actual = q @ Vector((0, 0, 1))
            ideal = stroke(seconds(t), *OARS[j])[1]
            gaps.append((ideal - actual).length * BLADE)
            if previous[j] is not None:
                r = q.rotation_difference(previous[j]).angle
                turns.append(math.degrees(min(r, math.tau - r)))
            previous[j] = q
        note = dict(
            subframe=t,
            source_time=seconds(t),
            turn_degrees=max(turns, default=0),
            deviation_m=max(gaps),
            index=i + 1,
        )
        if render and expose:
            n = len(negatives) + 1
            dest = folder / f"{n:04}.png"
            stamp = dest.with_suffix(".json")
            if not (
                dest.exists()
                and stamp.exists()
                and json.loads(stamp.read_text()) == [t, sha(dest)]
            ):
                stage.s = clock
                stage.expose(t)
                stage.s = scene
                stage.save(dest, 16)
                save(stamp, [t, verify(dest)])
            value = verify(dest)
            demand(value not in seen, ("Duplicate quarter exposure", i))
            seen.add(value)
            negatives.append(dest)
            note.update(sample=n, hash=value)
        run.append(note)
    maximum = max(r["turn_degrees"] for r in run)
    worst = max(r["deviation_m"] for r in run)
    print(
        "OVERCRANK",
        name,
        len(run),
        "frames, max step",
        maximum,
        "degrees, offset",
        worst,
        "m",
        flush=True,
    )
    assert len(run) == 384 and worst < 0.000005 and maximum < 2.0
    if render:
        stage.close()
        demand(len(negatives) == 288, "Expected three subframes per frame")
        decoded = seal(1, len(negatives), folder, CAN)
        save(
            NOTE,
            dict(
                uid=uid,
                sha256=sha(CAN),
                decoded_sha256=decoded,
                source=settings,
                frames=len(run),
                new=len(negatives),
                step_degrees=maximum,
                tip_error_m=worst,
                exposures=run,
            ),
        )
        for dest in negatives:
            dest.unlink()
            dest.with_suffix(".json").unlink()
        print("SEALED 96 fps", decoded, flush=True)


if __name__ == "__main__":
    run(sys.argv[-1] == "render")
