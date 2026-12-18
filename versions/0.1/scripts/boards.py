"""Print selected UHD frames and contact sequences without changing their aspect ratio."""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw

from compare import base, gold, ivory, dim, rule, label, guide, vermilion
from film import offset, shotfile, settings, count, verify
from stills import photo, frames, process
from album import titles

series = {
    "slowcoin": [1, 12, 15, 19, 24, 30, 37, 42, 43, 44, 52, 72],
    "steam": [1, 5, 9, 12, 15, 16, 17, 18, 22, 28, 37, 48],
    "coin": [1, 23, 36, 39, 40, 41, 42, 43, 44, 46, 52, 72],
    "cups": [1, 12, 24, 29, 31, 32, 33, 34, 35, 43, 51, 72],
    "ducks": [1, 24, 37, 43, 49, 53, 60, 66, 71, 77, 80, 120],
    "city": [1, 27, 49, 64, 82, 102, 120, 139, 158, 182, 212, 240],
    "meal": [
        ("fruit", 4),
        ("fruit", 33),
        ("fruit", 47),
        ("fruit", 72),
        ("flour", 4),
        ("flour", 23),
        ("flour", 36),
        ("flour", 47),
        ("soup", 2),
        ("soup", 19),
        ("soup", 39),
        ("soup", 67),
    ],
    "passage": [
        ("gate", 113),
        ("gate", 118),
        ("gate", 119),
        ("gate", 120),
        ("street", 1),
        ("street", 2),
        ("street", 3),
        ("street", 8),
        ("street", 31),
        ("street", 68),
        ("street", 106),
        ("street", 141),
    ],
    "toast": [
        ("toast", 1),
        ("toast", 28),
        ("toast", 43),
        ("toast", 64),
        ("toast", 69),
        ("toast", 70),
        ("toast", 71),
        ("toast", 72),
        ("cups", 1),
        ("cups", 2),
        ("cups", 3),
        ("cups", 4),
    ],
}
headings = {
    **titles,
    "meal": "青果、面粉与茶汤",
    "passage": "入城 · 瓦舍街巷",
    "toast": "故人相逢 · 举杯",
}
contacts = {
    "slowcoin": (15, 30, 43),
    "steam": (17,),
    "coin": (41, 43),
    "cups": (33,),
    "ducks": (37, 53, 66, 80),
    "gate": (120,),
    "street": (1,),
    "toast": (72,),
    "city": (120,),
}


def place(sheet, path, x, y, width):
    with Image.open(path) as photo:
        assert photo.width * 9 == photo.height * 16
        block = photo.convert("RGB").resize((width, width * 9 // 16), Image.Resampling.LANCZOS)
        sheet.paste(block, (x, y))


def timecode(s, f):
    n = offset.get(s, 0) * 24 + f - 1
    return f"00:{n // 24:02d}:{n % 24:02d}"


def actions(name, profile, out):
    values = [(q if isinstance(q, tuple) else (name, q)) for q in series[name]]
    for s in {item[0] for item in values}:
        verify(profile, s)
    gutter, margin, head, bar = 12, 34, 93, 53
    w, h = 512, 288
    width = margin * 2 + 4 * w + 3 * gutter
    height = head + 3 * (h + bar + gutter) + 9
    sheet = Image.new("RGB", (width, height), base)
    d = ImageDraw.Draw(sheet)
    label(d, (margin, 43), "汴水一日", 44, ivory)
    d.line((236, 26, 236, 65), fill=rule, width=2)
    label(d, (263, 46), headings[name], 32, gold)
    right = (
        ({"slowcoin": "1/12 速   ·   独立短镜", "ducks": "独立短镜"}.get(name, "全片"))
        + ("  ·  预览" if profile != "final" else "")
        + "  ·  24 fps"
    )
    label(d, (width - margin, 47), right, 25, dim, "rm")
    for i, (s, k) in enumerate(values):
        x = margin + i % 4 * (w + gutter)
        y = head + i // 4 * (h + bar + gutter)
        place(sheet, shotfile(profile, s, k), x, y, w)
        active = k in contacts.get(s, ())
        cy = y + h + bar // 2
        if active:
            d.rectangle((x, y + h, x + w - 1, y + h + bar - 1), fill="#273b33")
            d.rectangle((x, y + h, x + 4, y + h + bar - 1), fill=gold)
        label(d, (x + 14, cy), titles[s], 23, ivory)
        label(d, (x + 143, cy), f"第 {k:03d} 帧", 21, gold if active else dim)
        label(d, (x + w - 13, cy), timecode(s, k), 21, gold if active else dim, "rm")
    sheet.save(out, quality=95, subsampling=0)
    print("Board", out)


def layers(profile):
    verify(profile, "city")
    margin, header, w, gap = 36, 141, 640, 12
    stride = 360 + 63
    selected = [row[0] for row in settings["bridge_path"]]
    width = 2 * margin + 3 * w + 2 * gap
    sheet = Image.new("RGB", (width, header + stride * len(selected) + 11), base)
    d = ImageDraw.Draw(sheet)
    label(d, (margin, 43), "汴水一日", 46, ivory)
    label(d, (width - margin, 44), "舟过虹桥  ·  同帧对照  ·  24 fps", 29, gold, "rm")
    d.line((margin, 85, width - margin, 85), fill=rule, width=2)
    for j, title in enumerate(("灰模", "空景", "成片" if profile == "final" else "预览")):
        label(d, (margin + j * (w + gap), 111), title, 23, ivory)
    for i, f in enumerate(selected):
        y = header + i * stride
        for j, name in enumerate(("gray", "environment", "city")):
            path = (
                shotfile(profile, name, f)
                if j == 2
                else Path("renders", name, f"frame_{f:04d}.png")
            )
            place(sheet, path, margin + j * (w + gap), y, w)
        cy = y + 384
        label(d, (margin, cy), f"第 {f:03d} 帧", 22, gold)
        d.line((margin + 130, cy + 2, width - margin - 152, cy + 2), fill=rule, width=1)
        label(d, (width - margin, cy), timecode("gray", f), 22, dim, "rm")
    suffix = "" if profile == "final" else "-" + profile
    out = Path("review/layers" + suffix + ".jpg")
    sheet.save(out, quality=95, subsampling=0)
    print("Board", out)


def master(out):
    process()
    margin, w, h, cue, gap = 42, 640, 360, 64, 16
    head = 133
    width = margin * 2 + w * 3 + gap * 2
    stride = h + cue + gap
    height = head + stride * 5 + 270 + cue + 30
    sheet = Image.new("RGB", (width, height), base)
    d = ImageDraw.Draw(sheet)
    label(d, (margin, 59), "汴水一日", 65, ivory)
    d.rounded_rectangle((332, 34, 462, 91), radius=5, fill=vermilion)
    label(d, (397, 62), "精修版", 29, ivory, "mm")
    label(
        d,
        (width - margin, 65),
        "14 镜头   ·   24 fps   ·   1440 帧     /     番外   120 帧    ·    慢镜   72 帧",
        26,
        gold,
        "rm",
    )
    d.line((margin, 111, width - margin, 111), fill=rule, width=2)
    for i, (s, k) in enumerate(frames.items()):
        if i < 3:
            row, col = [(0, 0), (0, 1), (1, 0)][i]
        else:
            row, col = 2 + (i - 3) // 3, (i - 3) % 3
        x = margin + col * (w + gap)
        y = head + row * stride
        large = s == "city"
        tw = 2 * w + gap if large else w
        if i >= 12:
            tw = 480
            x = margin + round((i - 12) * (width - 2 * margin - tw) / 3)
            y = head + 5 * stride
        place(sheet, photo(s), x, y, tw)
        cy = y + tw * 9 // 16 + cue // 2
        idx = f"{i + 1:02d}" if s in count else ("慢镜" if s == "slowcoin" else "番外")
        label(d, (x + 2, cy), idx, 23, gold)
        label(d, (x + 66, cy), "掌中钱" if s == "slowcoin" else titles[s], 28, ivory)
        label(d, (x + tw - 4, cy), timecode(s, k), 23, dim, "rm")
        if large:
            label(d, (x + 3, cy + 52), guide[s][0], 25, dim)
            d.line((x + 2, cy + 89, x + tw, cy + 89), fill=rule, width=2)
    sheet.save(out, quality=95, subsampling=0)
    print("Board", out)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("boards", nargs="*")
    p.add_argument("--profile", choices=("preview", "draft", "final"), default="final")
    args = p.parse_args()
    for name in args.boards or [*series, "master"]:
        if name == "layers":
            layers(args.profile)
        elif name == "master":
            master(Path("review/master.jpg"))
        else:
            if name not in series:
                p.error("Unknown board: " + name)
            suffix = "" if args.profile == "final" else "-" + args.profile
            actions(name, args.profile, Path("review", name + suffix + ".jpg"))
