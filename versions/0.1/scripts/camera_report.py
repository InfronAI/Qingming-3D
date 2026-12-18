"""Measure the saved, independent camera curves, including their sub-frame motion."""

import json
from pathlib import Path

import bpy
import numpy as np
from mathutils import Euler

folder = Path.cwd()
timeline = json.loads(Path("timeline.json").read_text()) + [
    ["ducks", 5, "双鸭戏水"],
    ["slowcoin", 3, "铜钱慢镜"],
]
rate = 24
substeps = 8


def sample(camera, frames):
    assert camera.parent is None and not camera.constraints
    assert camera.rotation_mode == "XYZ"
    curves = {(c.data_path, c.array_index): c for c in camera.animation_data.action.fcurves}

    def channel(f, key):
        return tuple(curves[key, axis].evaluate(f) for axis in range(3))

    locations = np.array([channel(f, "location") for f in frames])
    euler = np.array([channel(f, "rotation_euler") for f in frames])
    rotations = np.array([Euler(e).to_matrix() for e in euler])
    return locations, euler, rotations


def peak(a):
    return dict(max=float(a.max()), at_frame=1 + int(a.argmax()) / substeps)


def inspect(shot, seconds):
    bpy.ops.wm.open_mainfile(filepath=str(folder / (shot + ".blend")))
    scene = bpy.context.scene
    cam = scene.camera
    assert scene.frame_end == seconds * rate and scene.frame_start == 1
    times = np.arange(1, (scene.frame_end + 1 / substeps), 1 / substeps)
    p, e, r = sample(cam, times)
    for k in (
        0,
        3,
        len(times) // 4,
        len(times) // 2 + 1,
        len(times) * 3 // 4,
        len(times) - 2,
        len(times) - 1,
    ):
        t = times[k]
        scene.frame_set(int(t), subframe=t - int(t))
        matrix = np.array(cam.matrix_world)
        assert np.allclose(matrix[:3, 3], p[k], atol=1e-5)
        assert np.allclose(matrix[:3, :3], r[k], atol=1e-5)
    distance = np.linalg.norm(np.diff(p, axis=0), axis=1)
    v = np.diff(p, axis=0) * substeps
    # Use the rotation matrix chord for fine angular increments. The trace
    # formula alone loses precision for slow dollies in single precision.
    chord = np.linalg.norm(np.diff(r, axis=0), axis=(1, 2))
    turn = 2 * np.arcsin(np.clip(chord / np.sqrt(8), 0, 1)) * 180 / np.pi * substeps
    delta = np.linalg.norm(np.diff(v[::substeps], axis=0), axis=1)
    record = dict(
        frames=scene.frame_end,
        poses=len(times),
        lens_mm=float(cam.data.lens),
        sensor_width_mm=float(cam.data.sensor_width),
        focus=cam.data.dof.focus_object.name if cam.data.dof.focus_object else None,
        f_stop=float(cam.data.dof.aperture_fstop) if cam.data.dof.use_dof else None,
        travel_m=float(distance.sum()),
        max_speed_m_s=peak(distance * substeps * rate),
        max_step_change_m_frame=float(delta.max()),
        max_turn_deg_frame=peak(turn),
        height_m=[float(p[:, 2].min()), float(p[:, 2].max())],
        poses_xyz_euler=np.column_stack([p, e])[::substeps].round(7).tolist(),
    )
    print(
        "PATH",
        shot,
        len(times),
        round(distance.sum(), 3),
        round(turn.max(), 3),
        round(delta.max(), 5),
        flush=True,
    )
    assert np.isfinite(p).all() and np.isfinite(r).all() and turn.max() < 8
    return record


def run():
    records = {name: inspect(name, duration) for name, duration, _ in timeline}
    a = np.array(records["gate"]["poses_xyz_euler"])
    b = np.array(records["street"]["poses_xyz_euler"])
    knots = np.vstack([a[-2:, :3], b[:2, :3]])
    change = float(np.linalg.norm(np.diff(knots, n=2, axis=0), axis=1).max())
    out = dict(
        fps=rate,
        substeps=substeps,
        space="metres / radians",
        shots=records,
        gate_street_step_change_m_frame=change,
    )
    Path("review/cameras.json").write_text(json.dumps(out, separators=(",", ":")))
    print("GATE_STREET", change)
    assert change < 0.01
    print("Verified", sum(c["poses"] for c in records.values()), "camera samples")


run()
