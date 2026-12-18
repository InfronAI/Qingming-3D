"""Photo proof of the exchanges. Every image is a decoded frame, with
dialogue set below the image and the frame's precise film time at right."""

from pathlib import Path
import sys, tempfile
from production import WORK, REVIEW, sha, save, demand
from subtext import cues
from story import FPS
from contact_prints import grab, montage, tag, FONT, MONO, SANS, INK, IVORY, RUST, GOLD
from lettering import text, rect, HEAVY
from media5 import WEB

PAIRS = [
    ("篱前问路", ("road", 20.625), ("willows", 23.292)),
    ("河岸卸货", ("where", 68.458), ("stack", 71.208)),
    ("隔水递绳", ("rope", 132.0), ("here", 134.167)),
    ("棚下饮茶", ("rush", 209.083), ("hot", 212.125)),
    ("城门借道", ("camel", 246.042), ("pass", 248.25)),
    ("伞下斟茶", ("enough", 267.167), ("enjoy", 268.833)),
]


def leaflet(draft=False):
    movie = REVIEW / "progress/Workprint.mp4" if draft else WEB
    dest = WORK / "web" if draft else REVIEW
    data = {x["id"]: x for x in cues()}
    cell = 752
    edge = 52
    ditch = 24
    hcell = cell // 2
    left = 256
    w = left + cell * 2 + ditch + edge
    margin = 200
    distance = hcell + 158
    h = margin + distance * 6 + 68
    cream = "f1ebdd"
    line = "c9bfa8"
    quiet = "546761"
    layers = [
        rect(0, 0, w, h, cream),
        rect(0, 0, w, 156, INK),
        rect(edge, 36, 55, 86, RUST, 5),
        text("汴", edge + 27, 71, 32, IVORY, face=FONT),
        text("河", edge + 27, 109, 32, IVORY, face=FONT),
        text("清明上河图", 142, 100, 63, IVORY, "start", face=FONT, tracking=9),
        rect(552, 60, 2, 47, "bba980"),
        text("汴河人声", 592, 99, 43, GOLD, "start", face=FONT, tracking=10),
        text("卷中人的六段对白", w - edge, 76, 37, IVORY, "end", face=FONT, tracking=5),
        text("普通话　　/　　声画选帧　　/　　05:00", w - edge, 119, 22, GOLD, "end", face=SANS, tracking=2),
    ]
    pictures = []
    words = []
    out = dest / "dialogue-pairs.jpg"
    with tempfile.TemporaryDirectory(dir=WORK) as tmpdir:
        for j, (title, a, b) in enumerate(PAIRS):
            y = margin + distance * j
            layers += [
                text(f"{j + 1:02d}", edge - 4, y + 50, 54, RUST, "start", face=MONO),
                rect(edge, y + 77, 72, 2, RUST),
                text(title, edge, y + 144, 39, INK, "start", face=FONT, tracking=3),
                rect(edge, y + distance - 28, w - edge * 2, 2, line),
            ]
            for i, (key, t) in enumerate((a, b)):
                x = left + i * (cell + ditch)
                cue = data[key]
                n = 1 + round(t * FPS)
                demand(cue["chapter"] == j + 1 and cue["in"] < n <= cue["out"], (key, n, cue))
                path = Path(tmpdir) / (key + ".jpg")
                grab(movie, n, path, 1128)
                pictures.append((path, x, y, cell))
                layers += [
                    text(cue["role"], x, y + hcell + 42, 28, RUST, "start", face=HEAVY, tracking=3),
                    text(tag(n), x + cell, y + hcell + 42, 24, quiet, "end", face=MONO),
                    text(cue["zh"], x - 1, y + hcell + 98, 40, INK, "start", face=FONT, tracking=2),
                ]
                words.append([n, key, cue["zh"]])
        layers += [
            text(
                "画面与对白节选自《清明上河图 · 汴河人声》。对白为本片创作，使用 AI 合成的普通话配音。",
                edge,
                h - 38,
                24,
                quiet,
                "start",
                face=SANS,
            ),
            text("时码　分、秒、帧　　24 帧 / 秒", w - edge, h - 38, 23, quiet, "end", face=SANS),
        ]
        montage(out, w, h, layers, pictures)
    if not draft:
        save(REVIEW / "pairs.json", dict(movie=sha(movie), sheet=sha(out), words=words))
    print("Picture proof", out)


if __name__ == "__main__":
    leaflet("--draft" in sys.argv)
