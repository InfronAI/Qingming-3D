from PIL import Image, ImageDraw
import sys
from pathlib import Path

files = sorted(Path(sys.argv[1]).glob("*.png"))
cols, w = 3, 420
picks = list(map(int, sys.argv[3:])) or list(range(1, len(files) + 1, max(len(files) // 12, 1)))
h = w * 9 // 16
out = Image.new("RGB", (w * cols, (h + 19) * ((len(picks) + cols - 1) // cols)))
for i, k in enumerate(picks):
    f = files[k - 1]
    x = i % cols * w
    y = i // cols * (h + 19)
    out.paste(Image.open(f).resize((w, h)), (x, y))
    ImageDraw.Draw(out).text((x + 5, y + h + 2), f.stem)
out.save(sys.argv[2], quality=94)
