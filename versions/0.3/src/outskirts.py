"""The upper reach. S01, right end: coppiced willow heads, a meadow,
low reed roofs, daub walls, strips of bare earth between cultivated plots.
The river continues out of shot around a low, irregular spit of land.
"""

from paint import *
import spring
from town import WALL
from fleet import build_hull
from kinetic import bob

r = Random(2217)
U = r.uniform
Z = V((0, 0, 1))
unit = spring.unit
REED = family(
    "Reed thatch",
    "9c7f54 97774e a78659 907149 b39060",
    lambda k, c: texture(mat(k, c), (0.35, 6, 1), 7, 0.536, 0.013, 3),
)
PLOTS = family(
    "Garden beds",
    "888449 82774c 7c743c 736946 979159",
    lambda k, c: texture(mat(k, c), (1, 6, 1), 2.8, 0.49, 0.03),
)


def pollard(n):
    g = Mesh()
    bend = unit(n * 2.33) * U(0.62, 1.06)
    trunk = [
        -0.25 * Z,
        0.55 * Z + bend * 0.099,
        1.191 * Z + bend * 0.674,
        2.03 * Z + 0.793 * bend,
        2.562 * Z + 1.17 * bend,
        3.01 * Z + bend,
    ]
    g.cord(trunk, [0.58, 0.467, 0.387, 0.32, 0.358, 0.414], BARK, 10)
    for i in range(7):
        d = unit(i * 2.429)
        p = trunk[-1] + d * 0.293
        g.cord(
            [trunk[3], trunk[4] + d * 0.263, p, p + Z * 0.176],
            [0.212, 0.151, 0.212, 0.129],
            r.choice(spring.RIND),
            7,
        )
        g.cord([trunk[1], d * 0.506 + Z * 0.157, d * 1.05 - Z * 0.06], [0.264, 0.172, 0.07], BARK, 6)
        for j in range(6):
            vec = unit(i * 2.43 + U(-0.481, 0.482))
            length = U(0.853, 2.382)
            span = (j + 0.7) / 6
            v = p + vec * (span * 0.632) + Z * 0.672
            a = v + vec * (span * 1.13) + Z * length * 0.761
            b = a + vec * (span * 0.941) + Z * (length * 0.391 - 0.174 * span)
            g.cord([p, v, a, b], [0.071, 0.041, 0.026, 0.007], r.choice(spring.RIND), 5)
            for k in range(3):
                q = mix(v, a, U(0.161, 1))
                c = unit(i * 2.43 + U(-1.08, 1.08))
                end = q + c * U(0.237, 0.594) + Z * U(0.423, 1.24)
                g.cord([q, mix(q, end, 0.5) - c * 0.085, end], [0.021, 0.014, 0.006], spring.TWIG, 4)
                if (j + k) % 4 == 1:
                    spring.patch(g, end, n + j, 0.159, 6, 0.083, spring.WILLOW)
    return g


def fieldhouse(x, y, angle, wide, deep, high):
    g = Mesh()
    g.box((0, 0, high * 0.46), (2 * wide, 2 * deep, high * 1.01), WALL[2])
    for a in (-1, 1):
        g.box((a * wide, 0, high * 0.43), (0.158, 2 * deep, 0.248), HEART)
        for b in (-1, 1):
            g.tube((a * wide, b * deep, -0.06), (a * wide, b * deep, high), 0.094, POST[2])
    g.box((-0.38, -deep, high * 0.406), (1.251, 0.148, high * 0.821), SHADOW)
    for j in (-1, 1):
        x0 = wide * 0.624 * j
        g.box((x0, -deep, high * 0.554), (0.766, 0.201, 0.854), HEART)
        for i in range(-2, 3):
            g.box((x0 + 0.141 * i, -deep - 0.113, high * 0.565), (0.037, 0.04, 0.739), BAMBOO)
    w, d = wide + 0.6, deep + 0.78
    top = high + 1.837
    # Stacked thatch with ragged outer edges and a tied ridge.
    for side in (-1, 1):
        for ori in (0, 1):
            half = d if ori else w

            def loc(u, v):
                z = mix(high - 0.185, top, v) + 0.147 * v * v
                a = w - v * 1.36
                b = d * (1 - v)
                return V((side * a, u * b, z) if ori else (u * a, side * b, z))

            for j in range(4):
                f0, f1 = 0.25 * j, 0.25 * j + 0.289
                pts = []
                for v in (f0, f1):
                    pts.append(
                        [
                            loc(u, min(1, v)) + Z * (0.148 * int(v == f0) + U(-0.065, 0.059))
                            for u in points(-1, 1, 22)
                        ]
                    )
                g.shell(pts, REED[(j + 1) % 4], reverse=(ori == 0) == (side > 0))
            for i in range(round(half * 19)):
                u = U(-1, 1)
                p = loc(u, 0)
                g.tube(p - Z * U(0.034, 0.252), loc(u, 0.19), U(0.035, 0.086), r.choice(REED), n=5)
        for u in (-0.731, -0.351, 0.012, 0.381, 0.721):
            g.beam((u * w, side * d, high - 0.061), (u * (w - 1.36), 0, top + 0.273), 0.059, HEMP)
    g.box((0, 0, top + 0.246), (2 * (w - 1.28), 0.417, 0.289), REED[1])
    g.out("郊舍 · reed eaves", (x, y, H), r=(0, 0, angle))


def fence(x, y, d, theta):
    g = Mesh()
    for h in (0.41, 0.918):
        g.cord(
            [(U(-0.056, 0.056), a, h + U(-0.058, 0.047)) for a in points(0, d, int(d * 1.3))],
            0.053,
            HEART,
            6,
        )
    for a in points(0, d, int(d / 0.222)):
        g.tube(
            (0, a, -0.2),
            (U(-0.145, 0.145), a + U(-0.131, 0.104), U(0.973, 1.388)),
            0.057,
            r.choice(POST),
            0.038,
            6,
        )
    g.out("篱落", (x, y, H), r=(0, 0, theta))


def build():
    section("58  郊舍   •   Outskirts")
    fieldhouse(29.478, -58.911, -1.439, 3.384, 2.164, 2.636)
    fieldhouse(29.973, -67.717, -1.641, 3.27, 2.713, 2.373)
    fieldhouse(22.97, -78.388, -1.273, 3.663, 2.791, 2.921)
    fence(24.88, -61.233, 7.51, -0.069)
    fence(24.35, -71.441, 6.4, -0.012)
    fence(24.35, -71.441, 4.46, -1.671)
    # A few seed beds inland, with a clear towpath beside the river.
    g = Mesh()
    for i in range(5):
        for j in range(8):
            x = 24.672 + i * 2.161
            y = -84.083 - j * 1.53
            g.box((x, y, H - 0.04), (1.847, 1.329, 0.225), r.choice(PLOTS))
    g.out("田垄 · garden beds")
    shapes = []
    for j, (x, y, s) in enumerate(
        (
            (20.82, -57.264, 1.148),
            (21.211, -58.716, 0.937),
            (23.174, -63.171, 1.146),
            (21.887, -67.749, 0.86),
            (21.855, -69.984, 1.048),
            (19.462, -74.19, 0.741),
            (17.768, -82.035, 1.113),
            (-18.61, -71.211, 1.128),
        )
    ):
        if j < 3:
            tree = pollard(j).out("截柳 · pollard")
            shapes.append(tree)
        else:
            tree = duplicate(shapes[j % 3])
        tree.location = (x, y, H - 0.061)
        tree.scale = (s,) * 3
        tree.rotation_euler.z = j * 1.863
    # Close the distant waterline with a low bank and half-hidden tree trunks.
    g = Mesh()
    for j in range(22):
        x = 1.83 * j - 19.119
        y = -91.24 + 0.207 * x + 3.746 * sin(x * 0.13)
        g.ball((x, y - 5.381, -0.871), (4.931, 6.741, 2.661), GROUND, 9, 6)
        if j % 2:
            duplicate(shapes[j % 3], p=(x, y - 4, 1.24), r=(0, 0, j * 0.77), scale=U(0.764, 1.362))
    g.out("回湾 · low bank")
    # Empty skiff hauled against the shore, as in the village at the right.
    o = build_hull(5.966, 1.517, "skiff", 18).out("小艇 · village boat")
    bob(o, (18.377, -65.814, 0.001), 0.283, 0.82, 0.28)
    g = Mesh()
    g.tube((19.18, -63.229, -0.308), (19.16, -63.206, 1.39), 0.067, POST[2])
    g.cord([(19.17, -63.2, 1.207), (18.22, -63.185, 0.521), (17.781, -63.712, 0.615)], 0.021, LINE)
    g.out("系舟 · skiff line")
