"""Lightweight blocking of the canal, keeping the camera and boat timings exact."""

from core import *
from sampan import movement, edge


def build():
    m = mat("Clay", "aaa7a1")
    g = Mesh()
    g.box((0, 18, -0.103), (77, 163, 0.2), m)
    for side in (-1, 1):
        g.box((side * 39, 3, 0.32), (50, 144, 2.66), m)
        g.box((side * 13.93, 0, 0.505), (0.78, 126, 2.087), m)
        for y in (-19, -5, 13, 30):
            for i in range(6):
                g.box(
                    (side * (13.25 - i * 0.4), y, 0.68 - i * 0.132), (0.44, 3.6, 1.84 - i * 0.26), m
                )
        g.box((side * 10.13, 63.4, 0.65), (7.9, 20, 2.0), m)
        g.box((side * 9.14, 51.99, 0.45), (3.32, 2.95, 1.31), m)
    g.box((0, 75.36, 0.45), (62, 17.4, 2.4), m)
    g.box((2.4, 69.63, 1.07), (13.06, 13.061, 2.74), m)
    for i in range(10):
        g.box((0, 59.16 + i * 0.462, -0.217 + i * 0.118), (7.032, 0.479, 0.528 + i * 0.236), m)
    g.out("Quays · massing")

    def roof(g, x, y, z, w, h):
        g.rings(
            [
                [
                    (x + ax * w * ratio / 2, y + ay * w * ratio / 2, z + lift)
                    for ax, ay in ((1, 1), (-1, 1), (-1, -1), (1, -1))
                ]
                for ratio, lift in [(1, 0), (1, 0.153), (0.55, h * 0.45), (0.187, h)]
            ],
            m,
            True,
            False,
        )

    g = Mesh()
    for s in (-1, 1):
        for i, y in enumerate(C["shops"] + list(range(26, 52, 9))):
            x = s * (20.7 if i < 5 else 20)
            levels = [1, 2, 2, 1, 2, 2, 1, 2][i]
            for j in range(levels):
                z = 1.65 + j * 3.36
                g.box((x, y, z + 1.656), (6.201, 6.781, 3.302), m)
                roof(g, x, y, z + 3.36, 7.83, 1.86 if j == levels - 1 else 1.08)
            if i < 5:
                g.box((x - s * 3.867, y, 4.04), (1.778, 6.061, 0.192), m, (0, -0.32 * s, 0))
                for k in (-1, 1):
                    g.box((x - s * 3.098, y + 2.72 * k, 2.936), (0.194, 0.198, 2.61), m)
        for y in range(-34, 53, 9):
            g.box((s * 29, y, 5.03), (7, 7.4, 6.75), m)
            roof(g, s * 29, y, 8.38, 7.91, 1.86)
        x = 13.71 if s > 0 else -9.9
        g.box((x, 65.27, 5.01), (6.91, 6.19, 6.72), m)
        roof(g, x, 65.27, 8.34, 7.97, 1.86)
    g.out("Quarter · massing")

    g = Mesh()
    for i in range(36):
        a, b = -14 + 28 * i / 36, -14 + 28 * (i + 1) / 36
        g.beam((a, 0, h(a) - 0.151), (b, 0, h(b) - 0.151), 6, m, 0.297)
        for j in (-1, 0, 1):
            y = 2.859 * j
            g.beam((a, y, h(a) - 0.777), (b, y, h(b) - 0.777), 0.337, m, 0.831)
        for s in (-1, 1):
            y = s * 2.89
            for z in (0.427, 0.951):
                g.beam((a, y, h(a) + z), (b, y, h(b) + z), 0.103, m)
            if i % 2 == 0:
                g.box((a, y, h(a) + 0.426), (0.177, 0.177, 1.418), m)
        if i % 2 == 0:
            g.box((a, 0, h(a) - 0.47), (0.36, 6.83, 0.41), m)
    for s in (-1, 1):
        for k in (-1, 1):
            x = s * 10.89
            g.tube((x, k * 2.87, h(x)), (x, k * 2.87, h(x) + 4.33), 0.097, m)
            g.box((x, k * 2.87, h(x) + 3.132), (1.193, 0.094, 0.092), m)
    g.out("Woven arch · blocking")

    g = Mesh()

    def arc(x):
        return 1.654 + 2.75 * max(0, cos(0.5 * pi * x / 12.5)) ** 1.57

    for j in range(42):
        a, b = (j - 21) * 0.6, (j - 20) * 0.6
        floor = lambda x: -0.053 + 3.08 * sqrt(max(0, 1 - (x / 5.44) ** 2))
        g.rings(
            [
                [
                    (x, y, z)
                    for y, z in [
                        (54.01, floor(x)),
                        (58.39, floor(x)),
                        (58.39, arc(x)),
                        (54.01, arc(x)),
                    ]
                ]
                for x in (a, b)
            ],
            m,
            True,
            False,
        )
        for y in (54.16, 58.24):
            g.beam((a, y, arc(a) + 0.863), (b, y, arc(b) + 0.863), 0.138, m)
            if j % 2 == 0:
                g.box((a, y, arc(a) + 0.424), (0.24, 0.23, 1.27), m)
    g.out("Quays · arch blocking")

    g = Mesh()
    for i in range(5):
        w = 7 - i * 0.84
        z = i * 2.56
        g.box((0, 0, z + 1.26), (w, w, 2.52), m)
        roof(g, 0, 0, z + 2.49, w + 2.6, 1.9 if i < 4 else 3)
    g.tube((0, 0, 15), (0, 0, 18.026), 0.22, m, 0.057)
    g.out("River pagoda", (2.4, 69.63, 2.44), r=(0, 0, 0.28)).scale = (1.15,) * 3

    for idx, (x, y) in enumerate(C["boats"]):
        root = movement(obj("Sampan " + str(idx)), idx, x, y)
        g = Mesh()
        g.rings(
            [
                [edge(u, z, side) for z, side in [(-0.333, -1), (0.77, -1), (0.77, 1), (-0.333, 1)]]
                for u in [k / 10 - 1 for k in range(21)]
            ],
            m,
            True,
            False,
        )
        g.rings(
            [
                [
                    (1.381 * cos(a), p, 0.7 + 1.573 * sin(a))
                    for a in [pi - i * pi / 14 for i in range(15)]
                ]
                for p in (-1.75, 2.92)
            ],
            m,
            True,
            False,
        )
        g.tube((-0.91, 2.86, 0.4), (-0.86, 2.86, 4.78), 0.059, m)
        g.box((-0.241, 2.86, 4.396), (1.231, 0.035, 0.359), m)
        for j in (-1, 0, 1):
            g.tube((j * 0.62, -2.43, 0.687), (j * 0.62, -2.43, 1.225), 0.293, m, n=10)
        g.out("Hull · massing", parent=root)
