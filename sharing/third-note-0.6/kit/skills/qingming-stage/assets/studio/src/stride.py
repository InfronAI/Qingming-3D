"""Feet share the path travelled by the body. A stance foot is stationary
along the path until the heel lifts. Distance is measured along the slope.
"""

from plan import *
from math import hypot, atan2

CONTACT = 0.577
LEVEL = 0.01
N = 320
SX = [B["approach"] * i / N for i in range(N + 1)]
SD = [0.0]
for a, b in zip(SX, SX[1:]):
    SD.append(SD[-1] + hypot(b - a, deck(a) - deck(b)))


def interpolate(x, axis, value):
    a = abs(x)
    if a >= axis[-1]:
        v = a - axis[-1] + value[-1]
    else:
        i = max(0, bisect_right(axis, a) - 1)
        v = mix(value[i], value[i + 1], (a - axis[i]) / (axis[i + 1] - axis[i]))
    return v if x >= 0 else -v


def station(x):
    return interpolate(x, SX, SD)


def progress(d):
    return interpolate(d, SD, SX)


def step(q, stride, side=1, width=0.105):
    u = (q + 0.5 * (side < 0)) % 1
    v = clamp((u - CONTACT) / (1 - CONTACT))
    # From heel strike to toe off, then a smooth swing toward the next footprint.
    dx = stride * (CONTACT * 0.5 - u + smooth(v))
    dy = side * (width + 0.017 * sin(pi * v))
    heel = 1 - smooth(u, 0, 0.103) + smooth(u, 0.933, 1)
    toe = ramp(u, CONTACT - 0.125, CONTACT + 0.041, 0.661, 0.832)
    tilt = 0.412 * toe - 0.179 * heel
    z = 0.078 * sin(pi * v) ** 1.4 + 0.155 * max(0, sin(tilt)) - 0.073 * min(0, sin(tilt))
    return dx, dy, z, tilt


def rhythm(q):
    a = TAU * (q - 0.032)
    return 0.798 - 0.024 * cos(2 * a), 0.028 * sin(a), cos(a), sin(a)


def pair(q, stride, width=0.106):
    return {s: step(q, stride, s, width) for s in (-1, 1)}
