"""Physical coordinates and editorial timing, usable without Blender."""

from pathlib import Path
from math import pi, cos, sin, radians
from bisect import bisect_right
import json

ROOT = Path(__file__).resolve().parents[1]
CONF = json.loads((ROOT / "production.json").read_text())
EDITION = json.loads((ROOT / "version.json").read_text())
CONF["title"] = EDITION["title"]
EDL = json.loads((ROOT / "edit.json").read_text())
FPS = CONF["fps"]
B, SHIP = CONF["bridge"], CONF["vessel"]
L = B["span"] / 2
H = B["terrace"]
EDGE = B["road"] / 2
WIDTH, HEIGHT = CONF["width"], CONF["height"]
CUTS = {}
LENGTH = 0
for slug, duration, title, description in EDL:
    CUTS[slug] = (1 + int(LENGTH * FPS), int((LENGTH + duration) * FPS))
    LENGTH += duration
LAST = int(LENGTH * FPS)
TAU = pi * 2
# Centre of a rounded 33 mm pole ferrule resting against the second bronze boss.
SOCKET = (-3.73359935, -4.751, 5.110)


def clamp(a, lo=0.0, hi=1.0):
    return min(max(lo, a), hi)


def mix(a, b, t):
    return a * (1 - t) + b * t


def smooth(t, a=0, b=1):
    u = clamp((t - a) / (b - a))
    return u * u * (3 - 2 * u)


def ramp(t, a, b, c, d):
    return smooth(t, a, b) * (1 - smooth(t, c, d))


def samples(start=1, stop=LAST, stride=4):
    return [*range(start, stop, stride), stop]


def between(a, b, stride=4):
    return samples(round(a * FPS + 1), round(b * FPS + 1), stride)


def seconds(f):
    return (f - 1) / FPS


def curve(keys, t):
    """Shape preserving cubic Hermite. Values are in world units, times in seconds."""
    if t <= keys[0][0]:
        return tuple(keys[0][1:])
    if t >= keys[-1][0]:
        return tuple(keys[-1][1:])
    j = bisect_right([k[0] for k in keys], t) - 1
    a, b = keys[j], keys[j + 1]
    span = b[0] - a[0]
    u = (t - a[0]) / span
    w = u * u * (3 - 2 * u)

    def velocity(k, c):
        def slope(j):
            s0, s1 = keys[j], keys[j + 1]
            return (s1[c] - s0[c]) / (s1[0] - s0[0])

        if k == 0:
            return slope(0)
        if k == len(keys) - 1:
            return slope(k - 1)
        i, o = slope(k - 1), slope(k)
        return (2 * i * o) / (i + o) if i * o > 0 else 0

    return tuple(
        mix(a[c], b[c], w) + span * u * (1 - u) * ((1 - u) * velocity(j, c) - u * velocity(j + 1, c))
        for c in range(1, len(a))
    )


def deck(x):
    return H + (B["summit"] - H) * 0.5 * (1 + cos(pi * clamp(abs(x) / B["approach"])))


def slope(x):
    if abs(x) > B["approach"]:
        return 0.0
    return -0.5 * (B["summit"] - H) * pi / B["approach"] * sin(pi * x / B["approach"])


def bank(y, side):
    # Smoothly widen the river on both sides of the stone abutments.
    k = abs(y)
    w = 9.6 + smooth(k, 4.5, 19.0) * (
        7.8 + 2.8 * sin(y * 0.094 + 1.2 * side) + 0.67 * sin(y * 0.28 + side)
    )
    return side * (w + 3.8 * ramp(-y, 20.0, 25.0, 35.0, 44.0) * (side > 0))


def course(t):
    x, y, deg = curve(SHIP["track_txydeg"], t)
    return x, y, radians(deg)


def ship_xyz(t, p=(0, 0, 0)):
    """Plan coordinates for cameras. The hull itself also pitches, rolls and heaves."""
    x, y, r = course(t)
    return (x + p[0] * cos(r) - p[1] * sin(r), y + p[1] * cos(r) + p[0] * sin(r), p[2])


def hull_pose(t):
    x, y, a = course(t)
    r = sin(t * 1.15) * 0.008 + sin(t * 1.94 - 1.6) * 0.004 + 0.016 * ramp(t, 25, 31, 37, 44)
    return (x, y, 0.020 * sin(t * 1.55) + 0.008 * cos(t * 3.13)), (0.003 * cos(t * 1.86), r, a)


def tip_angle(t):
    return radians(curve(SHIP["drop_tdeg"], t)[0])


def spar(t, l=1, dx=0, dz=0):
    a = tip_angle(t)
    x, y, z = SHIP["heel"]
    return (
        x + dx,
        y - SHIP["mast"] * l * sin(a) + dz * cos(a),
        z + SHIP["mast"] * l * cos(a) + dz * sin(a),
    )


def levee(y, side):
    """Bank cross-section in metres, abscissa measured outward from river centre."""
    x = side * bank(y, side)
    a = smooth(abs(y), 5, 20)
    erosion = 0.12 * a * (cos(y * 2 + 0.4) + 0.4 * sin(y * 4.7))
    return [
        (x + erosion - 0.9 * a, -0.38),
        (x - 0.36 * a, 0.30),
        (x + 0.24 * a, 1.07),
        (x + 0.4 * a, H - 0.08 + 0.06 * sin(y * 2.4) * a),
        (x + 0.91 * a, H),
        (25, H),
        (42, H),
        (140, H),
    ]


def elevation(x, y, side):
    """Ground level at reeds and stones. Use the same profile as the bank mesh."""
    for (a, h), (b, v) in zip(levee(y, side), levee(y, side)[1:]):
        if x * side <= b and b > a:
            return mix(h, v, clamp((x * side - a) / (b - a)))
    return H
