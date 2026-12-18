"""Matched stills for every defective pose of both near sweeps.

The shifts come from projection of the articulated palms and the same two
points on the shaft. No manual tracing of either exposure is involved.
"""

from pathlib import Path
import tempfile

from contact_prints import BLUE, FONT, GOLD, IVORY, headings
from contact_prints import compose, still, tag
from lettering import SANS, rect, text
from negatives import read, BRIDGE
from production import WORK, REVIEW, ROOT, demand, sha, save
from printing import WEB
PRIOR=ROOT.parent/'0.2/output/Rainbow-Bridge.mp4'
SHORT=ROOT/'output/Rainbow-Bridge.mp4'
from story import FILM

PLATE = REVIEW / "oar-six.jpg"
PROOF = REVIEW / "oar-six.json"
HULL = FILM["hull"]
WINDOWS = {
    244: (1344, 672, 816, 216),
    250: (1424, 712, 736, 200),
    292: (1664, 832, 496, 112),
    298: (1712, 856, 366, 108),
    310: (1968, 984, 192, 78),
    316: (2064, 1032, 0, 48),
}


def data():
    def index(before):
        ref = (ROOT.parent / "0.2/scenes/Rainbow.blend") if before else BRIDGE
        tag = "before" if before else "after"
        witness = read(REVIEW / f"oar-grip-{tag}.json")
        demand(sha(ref) == witness["source"], ref)
        demand(witness["fps"] == (24 if before else 96), tag)
        pts = {(r["frame"], r["sweep"]): max(r["pixels"]) for r in witness["frames"]}
        demand(len(pts) * 2 == witness["positions"] == witness["exposures"] * 8, tag)
        return pts

    before = index(True)
    after = index(False)
    events = sorted(
        (r["frame"], r["sweep"])
        for r in read(REVIEW / "angles-before.json")
        if HULL.origin <= r["frame"] < HULL.origin + HULL.count
    )
    demand(
        sorted(k for k, v in before.items() if v > 1) == events, "Recheck the motion"
    )
    demand(
        [f for f, s in events] == list(WINDOWS) and max(after.values()) < 0.5, events
    )
    return [
        dict(
            frame=f,
            feature=HULL.first + f - HULL.origin,
            sweep=s,
            crop=list(WINDOWS[f]),
            old_px=before[(f, s)],
            new_px=after[(f, s)],
        )
        for f, s in events
    ]


def card(study=False):
    rows = data()
    cell, side, top, gap = 940, 400, 228, 14
    width = side + 2 * cell + gap + 36
    height = top + len(rows) * (cell // 2 + gap) + 24
    label = headings(
        width,
        height,
        "挥桨的六个瞬间",
        "短片第 3 镜　·　正片第 21 镜",
        "2160 × 1080    /    24 FPS",
    )
    label.extend(
        [
            text("握点偏移　／　像素", 46, 194, 26, BLUE, "start", face=SANS),
            text("原片　 0.2", side, 196, 35, IVORY, "start", face=FONT),
            text("修复后　 0.4", side + cell + gap, 196, 35, GOLD, "start", face=FONT),
        ]
    )
    with tempfile.TemporaryDirectory(dir=WORK) as d:
        location = Path(d)
        for i, entry in enumerate(rows):
            f = entry["frame"]
            y = top + i * (cell // 2 + gap)
            name = "青衣船工" if entry["sweep"] == 1 else "白衣船工"
            label.extend(
                [
                    text(f"短片　第 {f} 帧", 46, y + 94, 34, GOLD, "start", face=SANS),
                    text(
                        f"正片　第 {entry['feature']} 帧",
                        46,
                        y + 149,
                        30,
                        BLUE,
                        "start",
                        face=SANS,
                    ),
                    text(name, 43, y + 246, 54, IVORY, "start", face=FONT, tracking=5),
                    text(
                        f"原片　{entry['old_px']:.2f}",
                        46,
                        y + 338,
                        31,
                        BLUE,
                        "start",
                        face=SANS,
                    ),
                    text(
                        f"修复　{entry['new_px']:.2f}",
                        46,
                        y + 395,
                        31,
                        IVORY,
                        "start",
                        face=SANS,
                    ),
                ]
            )
            if i + 1 < len(rows):
                label.append(rect(46, y + cell // 2 + gap // 2, 295, 1, "648077"))
            label.append(text(tag(entry['feature']),46,y+299,25,BLUE,"start",face='Menlo-Bold'))
            for column, file in enumerate((PRIOR, SHORT if study else WEB)):
                still(
                    file, entry['feature'] if column and not study else f, entry["crop"], location / f"{i * 2 + column + 1}.png", cell
                )
        compose(location, PLATE, width, height, label, side, top, gap, len(rows))
    save(
        PROOF, dict(before=sha(PRIOR), after=sha(SHORT if study else WEB), image=sha(PLATE), records=rows)
    )
    print("SIX SWINGS", PLATE, flush=True)


if __name__ == "__main__":
    import sys
    card("--study" in sys.argv)
