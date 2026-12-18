"""Run in Blender. Retrieve geometry from the film, including baked rigging keys."""

import json, sys
from pathlib import Path
import numpy as np
import bpy
from mathutils import Euler

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb_writer import Binary, axes, quats
from plan import EDL, B, CUTS, LAST, SHIP, EDITION, FPS, LENGTH

destination = Path(sys.argv[sys.argv.index("--") + 1])
scene = bpy.context.scene
scene.frame_set(1)
graph = bpy.context.evaluated_depsgraph_get()
assert scene["version"] == EDITION["id"]
hull = next(o for o in scene.objects if o.name.startswith("漕舟   "))
mast = next(o for o in hull.children if "Heel" in o.name)
common = dict(source=scene["scene_key"], version=EDITION["id"], title=EDITION["title"])


def get(data, prop, dim=3, dtype="<f4"):
    arr = np.empty(len(data) * dim, dtype)
    data.foreach_get(prop, arr)
    return arr.reshape(-1, dim) if dim > 1 else arr


def normals(points, faces):
    n = np.zeros_like(points)
    a, b, c = faces.reshape(-1, 3).T
    face = np.cross(points[b] - points[a], points[c] - points[a])
    for corners in (a, b, c):
        np.add.at(n, corners, face)
    length = np.linalg.norm(n, axis=1)
    bad = length < 1.0e-11
    n[bad] = (0, 1, 0)
    n[~bad] /= length[~bad, None]
    return n


def triangles(o, cord=False):
    m = o.data if cord else o.evaluated_get(graph).data
    m.calc_loop_triangles()
    points = axes(get(m.vertices, "co"))
    corners = get(m.loops, "vertex_index", 1, "<i4")
    faces = get(m.loop_triangles, "loops", 3, "<i4").reshape(-1)
    slots = np.repeat(
        get(m.polygons, "material_index", 1, "<i4"),
        get(m.polygons, "loop_total", 1, "<i4"),
    )
    palette = np.asarray([v.diffuse_color[:] for v in m.materials], dtype="<f4")
    palette[:, 3] = 1
    palette = np.rint(np.clip(palette, 0, 1) * 65535).astype("<u2")
    if cord:
        assert len(palette) == 1
        indices = corners[faces].astype("<u2")
        return points, normals(points, indices), palette[[0] * len(points)], indices
    n = axes(get(m.corner_normals, "vector"))
    d = np.linalg.norm(n, axis=1)
    n[d < 1.0e-6] = (0, 1, 0)
    n[d >= 1.0e-6] /= d[d >= 1.0e-6, None]
    # Deduplicate only corners with equal source vertex, material and normal.
    keys = np.column_stack((corners, slots, np.round(1.0e5 * n).astype("<i4")))
    key = np.ascontiguousarray(keys).view("V20").ravel()
    _, unique, inv = np.unique(key, return_index=True, return_inverse=True)
    fmt = "<u4" if len(unique) >= 65535 else "<u2"
    return (
        points[corners[unique]],
        n[unique],
        palette[slots[unique]],
        inv[faces].astype(fmt),
    )


def cord_keys(o, mesh):
    # Blender's absolute shape keys are linear in time. Simplify their
    # world-space tracks to an 8 mm error bound on every tube vertex.
    key = o.data.shape_keys
    assert key and not key.use_relative
    fc = next(
        c for c in key.animation_data.action.fcurves if c.data_path == "eval_time"
    )
    times = np.array([(p.co[0] - 1) / FPS for p in fc.keyframe_points])
    allposes = np.array([axes(get(k.data, "co")) for k in key.key_blocks])
    assert len(times) == len(allposes) and np.allclose(
        mesh[0], allposes[0], atol=1.0e-5
    )
    selected = {0, len(times) - 1}
    err = []

    def split(a, b):
        if b - a < 2:
            return
        alpha = ((times[a + 1 : b] - times[a]) / (times[b] - times[a]))[:, None, None]
        ideal = (1 - alpha) * allposes[a] + alpha * allposes[b]
        gap = np.max(np.linalg.norm(ideal - allposes[a + 1 : b], axis=2), axis=1)
        if gap.max() <= 0.008:
            err.append(float(gap.max()))
            return
        cut = int(gap.argmax() + a + 1)
        selected.add(cut)
        split(a, cut)
        split(cut, b)

    split(0, len(times) - 1)
    selected = sorted(selected)
    morph = [(allposes[j], normals(allposes[j], mesh[3])) for j in selected[1:]]
    return times[selected], morph, max(err or [0])


def tracks(obj, prop, f):
    curves = sorted(
        [c for c in obj.animation_data.action.fcurves if c.data_path == prop],
        key=lambda c: c.array_index,
    )
    assert len(curves) == (4 if prop == "rotation_quaternion" else 3), (obj.name, prop)
    return [[c.evaluate(int(t)) for c in curves] for t in f]


def rotation(obj, f):
    if obj.rotation_mode == "QUATERNION":
        # Preserve the feather angle and handedness of the cinema oars.
        return quats(tracks(obj, "rotation_quaternion", f))
    return quats(
        [Euler(t, "XYZ").to_quaternion()[:] for t in tracks(obj, "rotation_euler", f)]
    )


def trajectory():
    keys = np.arange(1, LAST + 2, dtype=int)
    xyz = axes(tracks(hull, "location", keys))
    turn = rotation(hull, keys)
    angle = np.asarray(tracks(mast, "rotation_euler", keys))[:, 0]
    rows = np.column_stack((xyz, turn, np.degrees(angle)))
    return np.round(rows.astype(float), 7).tolist()


def bridge_tag(o):
    # Translation is in Y-up metres. Pull the keys along their own axes
    # before separating the overlapping longitudinal systems.
    if o.name.endswith("岸堤断面"):
        return "land", int(o.name.startswith("东")), (0, 0, 0), 0, 1
    if "row" in o:
        row = int(o["row"])
        four = int(o["system"]) == 4
        phase = 0.51 + 0.092 * (row - 1) / 20
        return (
            "four" if four else "three",
            row,
            (0, 3.04 if four else 0, 0),
            phase,
            0.96,
        )
    if "tie_xz" in o:
        n = int(o.name.split()[1])
        return "keys", n, (0, 0, -9.72), 0.17 + 0.018 * abs(3 - n), 0.51
    if o.name.endswith("石座与纤道"):
        return "base", int(o.name.startswith("东")), (0, 0, 0), 0, 1
    if "packers" in o.name:
        return "bearers", 1, (0, 5.26, 0), 0.126, 0.66
    if "boards" in o.name:
        return "boards", 1, (0, 6.84, 0), 0.085, 0.604
    if "earth" in o.name:
        return "earth", 1, (0, 7.71, 0), 0.041, 0.55
    if o.name.endswith("倚栏"):
        return "rails", int(o.name.startswith("上游")), (0, 9.61, 0), 0, 0.51
    raise KeyError(o.name)


def weave():
    gl = Binary(
        "虹桥 · 木构分层",
        "拆分与复位",
        dict(common, dimensions=B, unit="m", refs=["R07", "R22", "S02"]),
    )
    parts = [
        o
        for col in bpy.data.collections
        if col.name.startswith(("10 ", "11 ", "12 ", "13 "))
        for o in col.objects
        if o.type == "MESH"
    ]
    from studybank import banks

    assert len(parts) == 33
    parts.extend(banks())
    for o in sorted(parts, key=lambda o: o.name):
        group, ordinal, delta, a, b = bridge_tag(o)
        assert o.parent is None and o.location.length < 0.0001
        extras = dict(group=group, no=ordinal, delta=delta, phase=[a, b])
        if "row" in o:
            extras["axis_xz"] = list(o["axis_xz"])
        if "tie_xz" in o:
            extras["tie_xz"] = list(o["tie_xz"])
        k = gl.add(o.name, triangles(o), extras)
        if any(delta):
            times = np.linspace(0, 18, 361)
            progress = np.clip(
                np.minimum((times - 0.72) / 6.32, (17.28 - times) / 6.32), 0, 1
            )
            u = np.clip((progress - a) / (b - a), 0, 1)
            values = (u * u * (3 - 2 * u))[:, None] * np.array(delta)[None, :]
            gl.animate(k, "translation", times, values)
    assert len(gl.nodes) == 35
    return gl.save(destination / "Weave.glb")


def boat():
    gl = Binary(
        "漕船 · 活桅",
        "桅 · 索 · 橹 · 舵",
        dict(common, fps=FPS, unit="m", refs=["S02", "S05", "R10"]),
    )
    parts = [
        o
        for o in hull.children_recursive
        if o.type == "MESH"
        and (
            o.users_collection[0].name.startswith(("30 ", "31 "))
            or o.name.startswith(("船橹 ", "橹架 "))
        )
    ]
    errors = {}
    for o in sorted(parts, key=lambda o: o.name):
        src = o.parent if o.parent == mast else o
        cord = bool(o.data.shape_keys)
        kind = (
            "lines"
            if cord
            else "mast"
            if src == mast
            else "oar"
            if "船橹" in o.name
            else "rudder"
            if "尾舵" in o.name
            else "hull"
        )
        mesh = triangles(o, cord)
        morph = None
        extra = dict(group=kind)
        rot = (0, 0, 0, 1)
        if cord:
            times, morph, error = cord_keys(o, mesh)
            errors[o.name] = [len(morph), error]
        elif kind in ("mast", "rudder", "oar"):
            f = np.arange(1, LAST + 2, 1 if kind == "oar" else 2)
            anim = rotation(src, f)
            rot = anim[0]
            times = (f - 1) / FPS
        else:
            assert o.rotation_euler.to_matrix().is_identity and o.scale[:] == (1, 1, 1)
        idx = gl.add(o.name, mesh, extra, morph, axes(src.location), rot)
        if cord:
            gl.animate(idx, "weights", times, np.eye(len(times))[:, 1:])
        elif kind in ("mast", "rudder", "oar"):
            gl.animate(idx, "rotation", times, anim)
    assert len(errors) == 13
    saved = gl.save(destination / "Barge.glb")
    saved["morphs"] = errors
    return saved


data = dict(
    common, bridge=weave(), boat=boat(), fps=FPS, duration=LENGTH, poses=trajectory()
)
(destination / "capture.json").write_text(
    json.dumps(data, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
)
print("DONE", len(data["poses"]), "poses")
