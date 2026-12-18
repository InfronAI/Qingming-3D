"""An orthographic location plate and a measured 24 fps camera profile."""

from pathlib import Path
import json
import sys

from PIL import Image, ImageDraw
import numpy as np

from boards import base, gold, ivory, dim, rule, label, place, vermilion
from film import settings, verify, shotfile, valid, checksum, run

locations = [row[0] for row in settings["bridge_path"]]
stop_names = ["两岸入画", "临近虹桥", "拱下望塔", "过桥心", "贴近远舟", "收速停镜"]
assert len(locations) == len(stop_names)
records = json.loads(Path("review/cameras.json").read_text())["shots"]["city"]
xyz = np.array(records["poses_xyz_euler"])[:, :3]
assert np.allclose(
    xyz[np.array(locations) - 1], np.array(settings["bridge_path"])[:, 1:4], atol=1e-5
)
velocities = np.linalg.norm(np.gradient(xyz, axis=0), axis=1) * 24


def prepare_plan():
    path = Path("renders/guide/overhead.png")
    source = path.parent / "source.json"
    stamps = {s: checksum(s) for s in ("city.blend", "scripts/overhead.py")}
    try:
        approved = json.loads(source.read_text())
    except (FileNotFoundError, json.JSONDecodeError, UnicodeDecodeError):
        approved = {}
    if not valid(path, (1536, 2304)) or approved != stamps:
        run(
            ["./blend", "city.blend", "--python-exit-code", "1", "-P", "scripts/overhead.py"],
            "review/overhead.log",
        )
        assert valid(path, (1536, 2304))
        source.write_text(json.dumps(stamps, indent=2))


def chart(profile):
    verify(profile, "city")
    prepare_plan()
    margin, head, mw, mh, side = 44, 145, 1152, 1728, 668
    width = margin * 2 + mw + side
    image = Image.new("RGB", (width, head + mh + 345), base)
    d = ImageDraw.Draw(image)
    label(d, (margin, 60), "汴水一日", 56, ivory)
    d.line((300, 33, 300, 88), width=2, fill=rule)
    label(d, (332, 63), "舟过虹桥  ·  摄影机轨迹", 36, gold)
    label(
        d,
        (width - margin, 63),
        f"10 秒   /   24 fps   /   {records['lens_mm']:.0f} mm   /   {records['travel_m']:.2f} m",
        26,
        dim,
        "rm",
    )
    d.line((margin, 113, width - margin, 113), fill=rule, width=2)
    scale = mw / 56

    def xy(p):
        return round(margin + (p[0] + 28) * scale), round(head + (42 - p[1]) * scale)

    with Image.open("renders/guide/overhead.png") as original:
        assert original.size == (1536, 2304)
        block = original.convert("RGB").resize((mw, mh), Image.Resampling.LANCZOS)
    image.paste(block, (margin, head))
    pts = [xy(p) for p in xyz]
    d.line(pts, fill="#162a25", width=13, joint="curve")
    d.line(pts, fill="#ffdf8b", width=6, joint="curve")
    for f in range(1, 241, 24):
        x, y = pts[f - 1]
        d.ellipse((x - 6, y - 6, x + 6, y + 6), fill="#fff0ca", outline=base, width=2)
    for j, f in enumerate(locations):
        x, y = pts[f - 1]
        a = margin + mw + 22
        top = head + (5 - j) * (mh // 6)
        cy = top + mh // 12
        # A matched number leads from the actual position to the camera image.
        guide = [(x + 20, y), (margin + mw - 85, y), (a - 7, cy), (a + 12, cy)]
        d.line(guide, fill=base, width=5)
        d.line(guide, fill=gold, width=2)
        d.ellipse((x - 25, y - 25, x + 25, y + 25), fill=base, outline=ivory, width=3)
        d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=vermilion)
        label(d, (x, y - 1), str(j + 1), 26, ivory, "mm")
        label(d, (a + 26, cy - 93), f"{j + 1:02d}   {stop_names[j]}", 24, gold)
        label(d, (a + 26, cy - 34), f"第 {f:03d} 帧", 22, ivory)
        label(d, (a + 26, cy + 21), f"Z   {xyz[f - 1, 2]:.2f} m", 21, dim)
        label(d, (a + 26, cy + 76), f"{velocities[f - 1]:.2f} m/s", 21, dim)
        place(image, shotfile(profile, "city", f), width - margin - 416, cy - 117, 416)
        if j:
            d.line((a + 20, top + mh // 6, width - margin, top + mh // 6), fill=rule, width=1)
    # Axis sign and a ten-metre scale are tied to the orthographic gate.
    x, y = margin + 28, head + 31
    d.rounded_rectangle((x, y, x + 336, y + 80), radius=6, fill=base)
    label(d, (x + 23, y + 40), "俯视  ·  第 120 帧", 26, ivory)
    d.line((x + 294, y + 62, x + 294, y + 19), width=3, fill=gold)
    d.polygon([(x + 285, y + 28), (x + 294, y + 12), (x + 303, y + 28)], fill=gold)
    label(d, (x + 259, y + 40), "+Y", 20, gold, "mm")
    cy = head + mh - 82
    d.rounded_rectangle((x, cy, x + 333, cy + 56), radius=5, fill=base)
    for j in range(2):
        x1 = x + 18 + round(5 * scale * j)
        x2 = x + 18 + round(5 * scale * (j + 1))
        d.rectangle((x1, cy + 24, x2, cy + 32), fill=gold if j == 0 else dim)
    label(d, (x + 308, cy + 26), "10 m", 21, ivory, "rm")
    top = head + mh + 55
    label(d, (margin, top), "摄影机高度  /  m", 28, gold)
    label(d, (width - margin, top), "水面为零点    ·    横轴为本镜帧号", 22, dim, "rm")
    x0, x1 = margin + 76, width - margin - 38
    floor = top + 213
    for h in (0, 2, 4, 6):
        y = floor - 26 * h
        d.line((x0, y, x1, y), fill=rule, width=2)
        label(d, (x0 - 24, y), str(h), 22, dim, "rm")
    profile_line = [(x0 + (x1 - x0) * i / 239, floor - 26 * h) for i, h in enumerate(xyz[:, 2])]
    d.line(profile_line, width=5, fill=gold)
    for f in locations:
        x, y = profile_line[f - 1]
        d.line((x, y, x, floor), fill=dim, width=2)
        d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=gold)
        label(d, (x, floor + 35), f"{f:03d}", 22, ivory, "mm")
    suffix = "" if profile == "final" else "-preview"
    out = Path("review/bridge-guide" + suffix + ".jpg")
    image.save(out, quality=95, subsampling=0)
    print(out, image.size)


if __name__ == "__main__":
    chart("preview" if "--preview" in sys.argv else "final")
