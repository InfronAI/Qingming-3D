"""Measure original frames, timing outliers, possible flashes and shot boundaries."""

import argparse
import json
from pathlib import Path
import subprocess

import numpy as np
from PIL import Image

from film import clip_count, count, folder, offset
from scipy.ndimage import median_filter


def draft_reference(shot):
    """Read the approved draft by timestamp. The portable release contains these movies."""
    name = "Bian-River" if shot in count else shot
    n = clip_count[shot]
    data = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-ss",
            str(offset.get(shot, 0)),
            "-threads",
            "2",
            "-i",
            f"output/{name}-draft.mp4",
            "-an",
            "-vf",
            "scale=160:90:flags=area+accurate_rnd+full_chroma_int:in_color_matrix=bt709,"
            "format=rgb24",
            "-frames:v",
            str(n),
            "-f",
            "rawvideo",
            "-",
        ]
    )
    return np.frombuffer(data, dtype=np.uint8).reshape(n, 90, 160, 3)


def compare_draft(rgb, ref, shot, k):
    # Dissolves are applied when assembling the draft, never to the source PNGs.
    alpha = 1.0
    if shot in count:
        i = 24 * offset[shot] + k - 1
        alpha = min(1.0, i / 12, (sum(count.values()) - 1 - i) / 23)
    current = rgb.astype(np.float32) * alpha
    delta = np.abs(current - ref)
    tiles = delta.reshape(9, 10, 16, 10, 3).mean(axis=(1, 3, 4))
    blackout = (current.max(axis=2) < 12) & (ref.mean(axis=2) > 45)
    return float(delta.mean()), float(tiles.max()), float(blackout.mean())


def reference_report(samples):
    # A small new black region can be conspicuous while the frame still has good
    # average contrast. Check spatial tiles as well as the overall difference.
    limits = np.array([8.0, 40.0, 0.0025])
    data = np.asarray(samples)
    return {
        "frames": len(samples),
        "max_mean_rgb_error": float(data[:, 0].max()),
        "max_tile_error": float(data[:, 1].max()),
        "max_new_black_area": float(data[:, 2].max()),
        "peak_frames": (data.argmax(axis=0) + 1).tolist(),
        "failures": (np.where((data > limits).any(axis=1))[0] + 1).tolist(),
    }


def describe(series):
    return [float(x) for x in (np.min(series), np.median(series), np.max(series))]


def inspect(profile, shots):
    report, edges = {}, {}
    for shot in shots:
        frames = sorted(folder(profile, shot).glob("frame_????.png"))
        assert len(frames) == clip_count[shot], (shot, len(frames))
        values, changes, pulses = [], [], []
        reference = draft_reference(shot) if profile == "final" else None
        samples = []
        first = prev = before = None
        for k, f in enumerate(frames, 1):
            assert f.stem == f"frame_{k:04}"
            with Image.open(f) as im:
                a = np.asarray(
                    im.convert("L").resize((256, 144), Image.Resampling.LANCZOS), dtype=np.float32
                )
                if reference is not None:
                    rgb = np.asarray(im.convert("RGB").resize((160, 90), Image.Resampling.BOX))
                    samples.append(compare_draft(rgb, reference[k - 1], shot, k))
            values.append((a.mean(), a.std(), (a > 251).mean(), (a < 5).mean()))
            if prev is not None:
                changes.append(float(np.abs(a - prev).mean()))
            else:
                first = a
            if before is not None:
                # A one-frame flash reverses sign in the two adjacent differences.
                # Separately measure global luminance and local pixel reversals.
                up, down = prev - before, prev - a
                backtrack = np.where(up * down > 0, np.minimum(abs(up), abs(down)), 0.0)
                pulses.append(float(backtrack.mean()))
            before, prev = prev, a
        edges[shot] = (first, prev, changes)
        vals = np.asarray(values)
        lum = vals[:, 0]
        trends = median_filter(changes, size=9, mode="nearest")
        # Include fast actions in the queue for a visual review. Exact repeats
        # and near-blank pictures fail separately, independent of motion speed.
        candidates = [i + 2 for i, v in enumerate(changes) if v > max(1.5, 2.1 * trends[i])]
        flashes = [
            i + 2
            for i, (a, b, c) in enumerate(zip(lum, lum[1:], lum[2:]))
            if min(abs(b - a), abs(b - c)) > 2 and (b - a) * (b - c) > 0
        ]
        row = {
            "frames": len(frames),
            "mean_luma_range": [float(lum.min()), float(lum.max())],
            "min_contrast": float(vals[:, 1].min()),
            "max_white_area": float(vals[:, 2].max()),
            "max_black_area": float(vals[:, 3].max()),
            "max_delta": max(changes),
            "max_delta_frame": int(np.argmax(changes)) + 2,
            "mean_delta": float(np.mean(changes)),
            "min_median_max_delta": describe(changes),
            "min_median_max_reversal": describe(pulses),
            "max_reversal_frame": int(np.argmax(pulses)) + 2,
            "fast_changes": candidates,
            "single_frame_luma_reversals": flashes,
            "static": [i + 2 for i, x in enumerate(changes) if x == 0],
        }
        if samples:
            row["draft_match"] = reference_report(samples)
            print(shot, "draft comparison", row["draft_match"], flush=True)
        print(
            shot,
            "luma",
            row["mean_luma_range"],
            "max delta",
            round(row["max_delta"], 3),
            "at",
            row["max_delta_frame"],
            "fast",
            candidates,
            "flashes",
            flashes,
            flush=True,
        )
        report[shot] = row
    if "gate" in edges and "street" in edges:
        _, a, x = edges["gate"]
        b, _, y = edges["street"]
        now = float(abs(a - b).mean())
        nearby = float(np.median(x[-5:] + y[:5]))
        report["street"]["gate_street_cut"] = {
            "mean_delta": now,
            "adjacent_median": nearby,
            "ratio": now / nearby,
            "mean_luma_shift": float(b.mean() - a.mean()),
        }
        print("GATE / STREET", report["street"]["gate_street_cut"], flush=True)
    return report


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("profile")
    p.add_argument("shots", nargs="*")
    a = p.parse_args()
    data = inspect(a.profile, a.shots or list(count))
    Path("review", a.profile + "-quality.json").write_text(json.dumps(data, indent=2))
    for name, row in data.items():
        assert not row["static"] and row["min_contrast"] > 5, name
        assert row["max_black_area"] < 0.20 and row["max_white_area"] < 0.05, name
        if a.profile == "final":
            assert not row["draft_match"]["failures"], (name, row["draft_match"])
        if "gate_street_cut" in row:
            assert 0.4 < row["gate_street_cut"]["ratio"] < 2.0, row
