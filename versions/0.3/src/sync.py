"""Sample the *same functions* used by geometry, waves, camera and actors.
Run via Blender with the factory scene. No opening of the feature file needed.
"""

from pathlib import Path
import sys, json

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plan import FPS, LAST, LENGTH, CUTS, seconds, clamp, smooth, SOCKET, SHIP, spar
from kinetic import root_matrix, V
import caravan, deck, lens, tow, wake, watch


def perspective(t, point):
    f = max(1, min(LAST, 1 + t * FPS))
    slug = next(s for s, (_, b) in CUTS.items() if b >= int(f))
    a, b = CUTS[slug]
    u = (f - a) / (b - a)
    pos, look, mm, _ = lens.motion(slug, t, 0.77 * u + 0.23 * smooth(u))
    v = V(point) - pos
    forward = (look - pos).normalized()
    right = forward.cross(V((0, 0, 1))).normalized()
    pan = 0.85 * clamp((mm / 20) * right.dot(v) / max(abs(v.dot(forward)), 2), -1, 1)
    return slug, round(pan, 4), round(v.length, 4)


marks = []


def event(name, t, index, pt):
    if t < 0 or t >= LENGTH:
        return
    shot, pan, dist = perspective(t, pt)
    marks.append(
        dict(
            type=name,
            time=round(t, 6),
            frame=round(t * FPS + 1),
            part=index,
            shot=shot,
            pan=pan,
            distance=dist,
        )
    )


for i, (hit, tip, mode, sign) in enumerate(wake.CASES):
    for j in range(-2, round(LENGTH / deck.PERIOD) + 2):
        t = hit + j * deck.PERIOD
        event("enter" if mode == -1 else "exit", t, 1 + i // 2, root_matrix(t) @ tip)

for i, period in enumerate(tow.PERIOD):
    for m in range(-1, 34):
        t = (m * 0.5 - tow.OFFSETS[i]) * period / FPS
        if 0 < t < 12.25:
            event("track", t, i + 1, tow.tracker(i, t)[0])

for m in range(18):
    for i, phase in enumerate((0, 0.5, 0.252, 0.752)):
        t = (m - phase) * caravan.P / FPS
        if 11.0 < t < 20.1:
            event("hoof", t, i + 1, caravan.donkey_pose(t)[0])

for i, (x, t, drift) in enumerate(watch.LINES):
    event("cast", t, i + 1, watch.toss(t, x, t, drift)[1])

for side in (-1, 1):
    for m in range(8, 20):
        t = m * 2.22 - 0.12 + 0.167 * (side > 0)
        if 17 < t < 42.32:
            event("pull", t, side, root_matrix(t) @ deck.haul_points(t, side)[1])

event("brace", 27.5, 1, SOCKET)
event("free", 31.35, 1, SOCKET)
for i, t in enumerate([42.05, 42.45, 43.39]):
    event("rest", t, i + 1, root_matrix(t) @ V(spar(t, 0.966)))

out = dict(fps=FPS, frames=LAST, marks=sorted(marks, key=lambda m: m["time"]))
name = Path(sys.argv[sys.argv.index("--") + 1])
name.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n")
print("DONE", len(marks), "camera-relative sound cues")
