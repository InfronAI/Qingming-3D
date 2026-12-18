"""Check the centre of the lens and four adjacent rays at each exposure.

Cast through a short corridor just ahead of the camera. A subject filmed
in macro can be very near, so scale the inspection distance to the focus
plane. A single foreground object grazing a corner isn't a failure.
"""

import sys
from pathlib import Path
from itertools import product
import time
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from production import WORK, REVIEW, sha, save, demand, token
from story import FILM, NEW, RIVER, LAST
from negatives import Negative, extra_shots, read, stream_id

DATA = WORK / "sightline"
RAYS = [(0.0, 0.0), *product((-0.54, 0.54), (-0.52, 0.52))]


def test(scene):
    lens = scene.camera
    camera = lens.data
    matrix = lens.matrix_world.normalized()
    eye = matrix.translation
    cone = camera.sensor_width / (2 * camera.lens)
    focus = max(0.1, min(100.0, float(lens.get("distance", camera.dof.focus_distance))))
    limit = min(0.35, focus / 3)
    near = camera.clip_start
    angular = matrix.to_3x3()
    graph = bpy.context.evaluated_depsgraph_get()
    hits = []
    for x, y in RAYS:
        ray = angular @ Vector((cone * x, cone * y * 0.5, -1))
        if limit <= near:
            raise ValueError((scene.name, near, limit))
        hit, p, _, _, obj, _ = scene.ray_cast(
            graph,
            eye + near * ray,
            ray.normalized(),
            distance=(limit - near) * ray.length,
        )
        if hit and not obj.hide_render:
            hits.append([obj.name, round((p - eye).length, 5)])
    return hits


def inspect(slug, story=False):
    take = Negative(slug, story)
    scene_file = take.path
    for_story = "-plus" if story else ""
    file = DATA / (slug + for_story + ".json")
    key = token([stream_id(scene_file), stream_id(Path(__file__)), slug])
    if file.is_file() and read(file)["key"] == key:
        return read(file)
    start = time.monotonic()
    if Path(bpy.data.filepath) != scene_file:
        bpy.ops.wm.open_mainfile(filepath=str(scene_file), load_ui=False)
    scene = bpy.context.scene
    shot = take.shot
    bad = []
    touched = 0
    for f in range(shot.origin, shot.origin + shot.count):
        scene.frame_set(f)
        hits = test(scene)
        touched += len(hits)
        if len(hits) >= 3:
            bad.append(
                dict(source_frame=f, frame=f - shot.origin + shot.first, hits=hits)
            )
    out = dict(
        key=key,
        shot=slug,
        scene=scene_file.name,
        source=stream_id(scene_file),
        exposures=shot.count,
        points=shot.count * len(RAYS),
        touches=touched,
        flagged=bad,
    )
    save(file, out)
    print(
        "SIGHT",
        slug + for_story,
        shot.count,
        touched,
        len(bad),
        round(time.monotonic() - start, 2),
        flush=True,
    )
    return out


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1 :]
    if args:
        for name in args:
            inspect(name.split("+")[0], name.endswith("+"))
    else:
        records = {name: inspect(name) for name in [*NEW, *RIVER]}
        extras = {name: inspect(name, True) for name in extra_shots()}
        film = {name: extras.get(name, records[name]) for name in FILM}
        short = {name: records[name] for name in RIVER}
        check = lambda data: sum(r["exposures"] for r in data.values())
        demand(check(film) == LAST and check(short) == 1680, "Frame count")
        all_plates = [*records.values(), *extras.values()]
        total = sum(r["points"] for r in all_plates)
        flags = sum(len(r["flagged"]) for r in all_plates)
        save(
            REVIEW / "sightlines.json",
            dict(
                feature=check(film),
                short=check(short),
                unique_exposures=sum(r["exposures"] for r in all_plates),
                total_rays=total,
                rays_per_exposure=len(RAYS),
                threshold_m="min(0.35, focus_distance/3)",
                three_or_more_hits=flags,
                feature_shots=film,
                short_shots=short,
            ),
        )
        print("CHECKED", total, "rays", flags, "possible occlusions", flush=True)
