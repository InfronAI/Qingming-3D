"""Make an indexed contact sheet from a sequence, without altering the frames."""

import argparse
from PIL import Image, ImageDraw, ImageFont
from film import folder, count, timeline, offset
from pathlib import Path

ink, gold, paper, mist = "#11241f", "#e6c184", "#fcf4dd", "#acc4bb"
titles = {s: t for s, _, t in timeline}


def code(shot, k):
    index = offset[shot] * 24 + k - 1
    return f"00:{index // 24:02d}:{index % 24:02d}"


def sheet(profile, shots, n, w, out):
    assert shots and n >= 1 and w >= 192
    h = w * 9 // 16
    gutter = max(3, round(w * 0.0125))
    pad, bar, head = int(w * 0.049), int(w * 0.086), int(w * 0.161)
    width = w * n + (n - 1) * gutter + pad * 2
    height = head + len(shots) * (h + bar + gutter) + pad
    canvas = Image.new("RGB", (width, height), ink)
    d = ImageDraw.Draw(canvas)

    def font(size):
        return ImageFont.truetype("assets/Labels.otf", round(w * size))

    title, text, detail = font(0.079), font(0.040), font(0.033)
    d.text((pad, head * 0.46), "汴水一日", font=title, fill=paper, anchor="lm")
    if n > 1:
        meta = f"{len(shots):02d} 镜头  ·  24 fps  ·  {sum(count[s] for s in shots)} 帧"
        d.text((width - pad, head * 0.48), meta, font=text, fill=gold, anchor="rm")
    for i, shot in enumerate(shots):
        files = sorted(folder(profile, shot).glob("frame_????.png"))
        if not files:
            raise FileNotFoundError(folder(profile, shot))
        for j in range(n):
            k = round((len(files) - 1) * j / (n - 1)) if n > 1 else len(files) // 2
            f = files[k]
            local = int(f.stem.split("_")[-1])
            x = pad + j * (w + gutter)
            y = head + i * (h + bar + gutter)
            with Image.open(f) as src:
                canvas.paste(src.convert("RGB").resize((w, h), Image.Resampling.LANCZOS), (x, y))
            cy = y + h + bar * 0.46
            if not j:
                d.text(
                    (x + 2, cy),
                    f"{list(count).index(shot) + 1:02d}",
                    font=text,
                    fill=gold,
                    anchor="lm",
                )
                d.text((x + w * 0.076, cy), titles[shot], font=text, fill=paper, anchor="lm")
            else:
                d.text(
                    (x + 2, cy),
                    f"{local:03d}  /  {count[shot]:03d} 帧",
                    font=detail,
                    fill=mist,
                    anchor="lm",
                )
            d.text((x + w - 2, cy), code(shot, local), font=detail, fill=mist, anchor="rm")
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out, quality=94, subsampling=0)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("profile")
    p.add_argument("shots", nargs="*")
    p.add_argument("--n", type=int, default=3)
    p.add_argument("--width", type=int, default=384)
    p.add_argument("--out", default="review/board.jpg")
    args = p.parse_args()
    sheet(args.profile, args.shots or list(count), args.n, args.width, args.out)
