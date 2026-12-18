"""Render boundaries, fades and contacts through the saved edit and compare in RGB."""

import argparse
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image

from film import count, offset, shotfile


def proxy_reference(temp, timeline, picks):
    for shot in count:
        selected = [timeline[f - 1][1] for f in sorted(picks) if timeline[f - 1][0] == shot]
        selector = "select='" + "+".join(f"eq(n,{k - 1})" for k in selected) + "'"
        vf = selector + ",scale=in_color_matrix=bt709:out_range=full,format=rgb24"
        subprocess.run(
            [
                "ffmpeg",
                "-xerror",
                "-v",
                "error",
                "-threads",
                "3",
                "-i",
                Path("renders/proxy", shot + ".mp4"),
                "-vf",
                vf,
                "-fps_mode",
                "passthrough",
                "-threads",
                "3",
                Path(temp, shot + "_%04d.png"),
            ],
            check=True,
        )
        for i, k in enumerate(selected, 1):
            src = Path(temp, f"{shot}_{i:04}.png")
            src.replace(Path(temp, f"decoded_{offset[shot] * 24 + k:04}.png"))


def compare(profile):
    picks = {*range(1, 14), *range(1417, 1441), 37, 66, 641, 713, 714, 715, 716, 1304, 1305, 1306}
    timeline = []
    for shot, length in count.items():
        start = offset[shot] * 24
        picks.update((start + 1, start + length // 2, start + length))
        timeline.extend((shot, k) for k in range(1, length + 1))
    report = []
    edit = Path("Edit-" + profile + ".blend")
    with TemporaryDirectory() as temp:
        prefix = Path(temp, "edited_####")
        subprocess.run(
            [
                "./blend",
                edit,
                "--python-exit-code",
                "1",
                "-o",
                prefix,
                "-F",
                "PNG",
                "-f",
                ",".join(str(n) for n in sorted(picks)),
            ],
            check=True,
        )
        if profile == "proxy":
            proxy_reference(temp, timeline, picks)
        for f in sorted(picks):
            shot, k = timeline[f - 1]
            ref = (
                Path(temp, f"decoded_{f:04}.png")
                if profile == "proxy"
                else shotfile(profile, shot, k)
            )
            with Image.open(ref) as image:
                source = np.asarray(image.convert("RGB"), dtype=np.float32)
            with Image.open(Path(temp, f"edited_{f:04}.png")) as image:
                out = np.asarray(image.convert("RGB"), dtype=np.float32)
            alpha = min(1.0, (f - 1) / 12, (1440 - f) / 23)
            err = np.abs(source * alpha - out)
            maximum = float(err.max())
            report.append(
                {
                    "frame": f,
                    "shot": shot,
                    "local": k,
                    "alpha": alpha,
                    "mean_code_error": float(err.mean()),
                    "max_code_error": maximum,
                }
            )
            # VSE blends integer RGB with integer alpha, so intermediate fade
            # steps can round down twice. Unfaded shots must match exactly.
            if profile == "proxy":
                assert err.mean() < 1.5 and maximum <= 4, report[-1]
            else:
                assert maximum <= (2 if 0 < alpha < 1 else 0), report[-1]
    path = Path("review", profile + "-edit-pixels.json")
    path.write_text(json.dumps(report, indent=2))
    print("VSE images verified", profile, len(report), max(row["max_code_error"] for row in report))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("profile", choices=["draft", "proxy", "final"])
    compare(p.parse_args().profile)
