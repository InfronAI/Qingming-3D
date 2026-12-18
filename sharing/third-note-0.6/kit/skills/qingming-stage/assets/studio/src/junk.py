"""Song river freighter. Bow at local +Y. Rig pivots forward of midships."""

from paint import *
from kinetic import *

# waterline section, pre-sheer width, raised rail, relative sheer across the deck
LINES = [
    (-8.23, 1.30, 0.93),
    (-7.82, 1.48, 0.82),
    (-7.1, 1.67, 0.68),
    (-6.2, 1.86, 0.45),
    (-5.5, 1.98, 0.30),
    (-4.45, 2.06, 0.16),
    (-3.25, 2.12, 0.07),
    (-1.3, 2.15, 0),
    (1.1, 2.15, 0),
    (3.5, 2.09, 0.045),
    (4.8, 2.0, 0.105),
    (5.8, 1.87, 0.175),
    (6.6, 1.73, 0.25),
    (7.36, 1.48, 0.39),
    (7.78, 1.19, 0.52),
]
NOSE = LINES[-1][0]
TAIL = LINES[0][0]


def lines(y):
    return curve(LINES, y)


def at(y):
    return 0.96 + lines(y)[1]


def sidewall(y, s, u):
    w, r = lines(y)
    x = w * (0.66 + 0.36 * sin(u * pi * 0.56))
    return V((s * x, y, mix(-0.659 + r * 0.456, 0.975 + r, u)))


FORE = 2.21
HEAD = 1.386
STERN = 1.785
RIDGE = 2.613


def ship():
    section("30  大船   •   Hull")
    o = obj("漕舟   •   Main boat")
    o["reference"] = "S01 · S02 · R01 · R04 · R11"
    animate(o, samples(0, LAST + 1, 5), hull_pose)
    hull(o, True)
    houses(o, True)
    winches(o, True)
    rig(o)
    rudder(o)
    return o


def lash(g, a, b, r, m=HEMP, turns=6, thick=0.012, sides=6):
    a, b = V(a), V(b)
    axis = (b - a).normalized()
    basis = axis.to_track_quat("Z", "Y")
    pts = [
        mix(a, b, t) + basis @ V((r * cos(t * tau * turns), r * sin(t * tau * turns), 0))
        for t in points(0, 1, max(18, int(turns * 14)))
    ]
    g.cord(pts, thick, m, sides)


def coil(g, xyz, r=0.25, n=5, w=0.017, color=HEMP, tilt=None):
    q = Euler(tilt).to_matrix() if tilt else Matrix.Identity(3)
    pts = []
    for t in points(0, 1, n * 26):
        theta = t * n * tau
        radius = (r - w * 2.1 * n * (1 - t)) * (1 + 0.023 * sin(theta * 3))
        pts.append(
            V(xyz)
            + q
            @ V(
                (
                    cos(theta) * radius,
                    sin(theta) * radius * 0.84,
                    w * sin(2 * theta) * 0.3 + 0.018 * t,
                )
            )
        )
    g.cord(pts, w, color, n=6)


def hull(root, fine=False):
    g = Mesh()
    ys = points(TAIL, NOSE, 54 if fine else 27)
    for s in (-1, 1):
        for j in range(10):
            u, v = j / 10, (j + 1) / 10
            matl = WET if j < 4 else TEAK[(j * 7) % 6]
            g.shell([[sidewall(y, s, u), sidewall(y, s, v)] for y in ys], matl, True, s > 0)
        for u, r, m in (
            (0.395, 0.05, WET),
            (0.477, 0.026, TEAK[4]),
            (0.677, 0.044, TEAK[4]),
            (0.90, 0.039, HEART),
            (0.965, 0.063, HEART),
            (1, 0.058, PINE),
        ):
            g.cord([sidewall(y, s, u) for y in ys], r, m, 10 if fine else 6)
        if fine:
            for u in (0.5, 0.6, 0.7, 0.8):
                g.cord([sidewall(y, s, u) for y in ys], 0.0065, HEART, 5)
            for j, y in enumerate(points(TAIL + 0.125, NOSE - 0.125, 66)):
                for u in (0.557, 0.773, 0.850):
                    p = sidewall(y, s, u)
                    g.tube(p - V((s * 0.007, 0, 0)), p + V((s * 0.017, 0, 0)), 0.019, IRON, n=7)
                    if j % 3 == 0:
                        g.tube(
                            p + V((s * 0.016, 0, 0)), p + V((s * 0.019, 0, 0)), 0.011, BRONZE, n=6
                        )
        for yy in (-7.65, -6.28, -4.65, -3.16, -1.55, 0, 1.52, 3.03, 4.5, 5.93, 7.24):
            x = lines(yy)[0]
            p = (s * (x - 0.10), yy, at(yy))
            g.box((p[0], yy, p[2] + 0.077), (0.116, 0.128, 0.29), POST[1])
            g.box((p[0], yy, p[2] + 0.215), (0.12, 0.131, 0.04), PINE)
        for a, b in ((-8.0, -3.12), (-3.16, 1.51), (1.5, 4.39), (4.61, 7.35)):
            g.cord(
                [(s * (lines(y)[0] - 0.10), y, at(y) + 0.139) for y in points(a, b, 12)],
                0.056,
                TEAK[3],
                8,
            )
        for y in (-7.65, -4.65, -0.05, 3.03, 5.93):
            x = lines(y)[0]
            z = at(y)
            for dy in (-0.053, 0, 0.053):
                p, q = (s * (x - 0.47), y + dy, z + 0.018), (s * (x + 0.11), y + dy, z * 0.3)
                g.cord(
                    [
                        p,
                        (s * (x - 0.11), y + dy, z + 0.209),
                        (s * (x + 0.145), y + dy, z + 0.024),
                        (s * (x + 0.184), y + dy, z * 0.62),
                        q,
                    ],
                    0.024,
                    HEMP,
                )
            if y < 0:
                for j in range(3):
                    g.hoop((s * (x + 0.148), y, 0.41 + j * 0.075), (1, 0, 0), 0.205, 0.042, LINE, 15)
    for y in (NOSE, TAIL):
        for j in range(10):
            u, v = j / 10, (j + 1) / 10
            g.shell(
                [[sidewall(y, -1, k), sidewall(y, 1, k)] for k in (u, v)],
                WET if j < 2 else FLAX[(j + 1) % 5],
                reverse=y > 0,
            )
            if fine:
                a, b = sidewall(y, -1, (u + v) / 2), sidewall(y, 1, (u + v) / 2)
                normal = V((0, 1 if y > 0 else -1, 0))
                for f in (0.082, 0.178, 0.392, 0.642, 0.846, 0.911):
                    p = mix(a, b, f)
                    g.tube(p, p + 0.013 * normal, 0.0182, IRON, n=9)
                    if j % 3 == 0:
                        g.tube(p + 0.012 * normal, p + 0.016 * normal, 0.009, BRONZE, n=8)
        for u in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1):
            a = sidewall(y, -1, u)
            b = sidewall(y, 1, u)
            g.tube(
                a,
                b,
                (0.011 if u < 0.4 else 0.023) if u < 0.9 else 0.057,
                HEART if u < 1 else PINE,
                n=8,
            )
        for f in (-0.74, 0.74):
            g.cord(
                [
                    (lines(y)[0] * f, y + (0.027 if y > 0 else -0.027), sidewall(y, 1, u).z)
                    for u in points(0.29, 1, 6)
                ],
                0.052,
                HEART,
            )
    g.shell([[sidewall(y, -1, 0), sidewall(y, 1, 0)] for y in ys], WET, reverse=True)
    for i in range(18):
        f0 = 2 * i / 18 - 1
        f1 = 2 * (i + 1) / 18 - 1
        g.shell(
            [[(u * lines(y)[0], y, at(y)) for u in (f0, f1)] for y in ys],
            TEAK[(i * 3 + 2) % 5],
            True,
        )
        if fine:
            g.cord([(f0 * lines(y)[0], y, at(y)) for y in ys], 0.005, WET, 5)
    g.out("舷板与麻护舷   •   Planks & fenders", parent=root)
    g = Mesh()
    # Raised working decks. Broad bow has a crosswise windlass.
    for riser, y0, y1, floor in ((0.088, 5.88, 7.37, HEAD), (0.095, -7.81, -6.20, STERN)):
        for j in range(14):
            x = (j - 6.5) * 0.18
            g.box(
                (x, (y0 + y1) / 2, floor - riser * 0.5), (0.175, y1 - y0, riser), TEAK[(j + 3) % 6]
            )
        for y in (y0 + 0.19, y1 - 0.19):
            z = (floor + at(y)) * 0.5
            g.box((0, y, z - 0.03), (2.47, 0.135, max(floor - at(y), 0.10)), HEART)
    if fine:
        for x, y, z in ((0.77, 6.26, HEAD), (-0.75, -6.73, STERN), (0.88, -2, 1.0)):
            if y > -5 and y < 4:
                continue
            coil(g, (x, y, z + 0.022), 0.29, 5)
        for x, y in ((1.83, -2.2), (-1.79, 0.15)):
            g.box((x, y, at(y) + 0.035), (0.25, 0.92, 0.075), PINE)
    g.out("船首尾 · raised soles", parent=root, bevel=0.006 if fine else 0)


def wicker(g, y0, y1, half, base, rise, fine):
    def wh(t):
        return base + rise * (1 - t * t)

    steps = 24 if fine else 12
    for i in range(steps):
        f = i * 2 / steps - 1
        end = f + 2 / steps
        g.shell(
            [[(u * half, y, wh(u)) for u in (f, end)] for y in (y0, y1)],
            STRAW[(i // 3 + i % 3) % 4],
            True,
        )
        if fine:
            for j in (0, 0.34, 0.67):
                k = mix(f, end, j)
                g.tube(
                    (k * half, y0, wh(k) + 0.003),
                    (k * half, y1, wh(k) + 0.003),
                    0.0075,
                    STRAW[2],
                    n=4,
                )
    for a in (y0, y1):
        outline = [(q * half, a, wh(q)) for q in points(-1, 1, 24)]
        g.cord(outline, 0.049, FLAX[2], 8)
        g.cord([(x, a, z - 0.059) for x, a, z in outline], 0.030, PINE)
        g.cord([(x, a, z - 0.104) for x, a, z in outline], 0.026, HEART)
        g.shell(
            [
                [(u * half, a, wh(u) - 0.052) for u in points(-1, 1, 24)],
                [(u * half, a, base - 0.12) for u in points(-1, 1, 24)],
            ],
            FLAX[3],
            reverse=a == y1,
        )
    for a in points(y0 + 0.31, y1 - 0.31, round((y1 - y0) / 0.68)):
        g.cord([(q * half, a, wh(q) + 0.014) for q in points(-1, 1, 20)], 0.024, LINE, 7)
    for s in (-1, 1):
        g.tube((s * half, y0, base - 0.024), (s * half, y1, base - 0.024), 0.063, TEAK[1], n=10)
        g.tube(
            (s * (half - 0.14), y0, base - 0.105),
            (s * (half - 0.14), y1, base - 0.105),
            0.051,
            HEART,
            n=8,
        )


def houses(o, fine=False):
    g = Mesh()
    # Fore cabin with a boarded working platform on its gently cambered roof.
    for s in (-1, 1):
        x = s * 1.196
        g.box((x, 3.93, 1.50), (0.06, 3.74, 1.014), HEART)
        for i in range(19):
            y = 2.16 + i * 0.20
            z = 1.49 + 0.054 * (y - 2)
            g.box((x + 0.044 * s, y, z), (0.037, 0.193, 0.831), FLAX[i % 5])
        for y in points(2.1, 5.75, 6):
            g.box((x + 0.085 * s, y, 1.542), (0.082, 0.073, 1.01), POST[2])
    for y in (2.13, 5.75):
        g.box((0, y, 1.57), (2.45, 0.12, 0.857), SHADOW)
        for i in (-5, -4, -3, 3, 4, 5):
            g.box((i * 0.207, y + 0.063, 1.58), (0.203, 0.028, 0.895), FLAX[(i + 5) % 6])
        g.box((0, y + 0.090, 1.92), (2.47, 0.061, 0.113), HEART)
        for s in (-1, 1):
            g.box((s * 0.566, y + 0.085, 1.577), (0.095, 0.078, 0.81), TEAK[2])
        g.box((0.106, y + 0.074, 1.743), (0.837, 0.024, 0.276), STRAW[3])
    wicker(g, 1.991, 5.863, 1.426, 1.906, 0.239, fine)
    # Flat part of the roof securely supports the hands who work the pole.
    for j in range(18):
        x = (j - 8.5) * 0.122
        g.box((x, 3.901, FORE - 0.045), (0.117, 3.696, 0.09), TEAK[(j + 2) % 6])
    for y in (2.22, 3.85, 5.59):
        g.box((0, y, 2.061), (2.72, 0.091, 0.214), HEART)
    g.out("前舱与踩台 · foredeck", parent=o, bevel=0.004 if fine else 0)
    g = Mesh()
    for s in (-1, 1):
        x = s * 1.443
        g.box((x, -2.6, 1.738), (0.058, 7.396, 1.46), SHADOW)
        for j in range(8):
            y = -5.785 + j * 0.922
            w = 0.858
            for z in (1.23, 2.218):
                g.box((x + s * 0.076, y, z), (0.065, w + 0.083, 0.090), TEAK[j % 5])
            if j not in (3, 6):
                for k in range(7):
                    dy = 0.12 * (k - 3)
                    g.box(
                        (x + 0.045 * s, y + dy, 1.723), (0.041, 0.115, 0.887), FLAX[(j + 2 * k) % 6]
                    )
                for d in (-0.35, 0.35):
                    g.box((x + 0.088 * s, y + d, 1.728), (0.064, 0.061, 0.944), HEART)
                if j % 2 == 0:
                    g.slab(
                        (x + 0.104 * s, y - 0.32, 1.38),
                        (x + 0.104 * s, y + 0.32, 2.075),
                        0.048,
                        0.051,
                        FLAX[1],
                    )
            else:
                # Lower ledge and irregular latticed opening.
                for k in range(7):
                    g.box((x + 0.051 * s, y + (k - 3) * 0.117, 1.769), (0.038, 0.025, 0.944), PINE)
                for k in range(4):
                    g.box((x + 0.06 * s, y, 1.45 + 0.162 * k), (0.031, w, 0.031), PINE)
                g.box((x + 0.09 * s, y, 1.36), (0.112, w, 0.171), FLAX[1])
            g.box((x + s * 0.096, y - 0.46, 1.742), (0.132, 0.1, 1.552), POST[j % 4])
            if j % 3 == 1:
                boss_bolt(g, (x + 0.165 * s, y - 0.468, 2.19), s)
        g.box((x, 1.127, 1.737), (0.152, 0.119, 1.592), POST[2])
        g.box((x, -2.622, 2.346), (0.15, 7.46, 0.164), TEAK[4])
        for y in (-5.88, -4.4, -2.62, -0.88, 0.51):
            g.slab((x, y, 2.17), (x + 0.29 * s, y, 2.42), 0.072, 0.077, FLAX[1])
    for y in (-6.254, 1.097):
        g.box((0, y, 1.745), (2.896, 0.083, 1.436), HEART)
        for k in range(-7, 8):
            g.box(
                (k * 0.182, y + 0.062 * (1 if y > 0 else -1), 1.73),
                (0.179, 0.047, 1.29),
                FLAX[(k + 1) % 5],
            )
        for z in (1.49, 2.22):
            g.box((0, y + 0.1 * (1 if y > 0 else -1), z), (2.932, 0.08, 0.09), TEAK[2])
    wicker(g, -6.426, 1.211, 1.744, 2.333, 0.270, fine)
    for s in (-1, 1):
        for y in (-4.608, -0.74):
            # Rolled edge of the mat, tied off in two places.
            x = 1.64 * s
            g.tube((x, y - 1.50, 2.429), (x, y + 1.50, 2.429), 0.109, STRAW[1], n=14, smooth=True)
            for d in (-1.43, -0.45, 0.58, 1.32):
                g.tube((x, y + d, 2.429), (x, y + d + 0.044, 2.429), 0.118, LINE, n=12)
    g.out("货舱 · reed roof, shutters and glazing", parent=o, bevel=0)
    if not fine:
        return
    # Goods lashed low on the roof, always clear of the falling spar.
    g = Mesh()
    for s in (-1, 1):
        for i, y in enumerate((-5.55, -4.47, -3.41)):
            x = s * 0.947
            z = 2.55
            for j in range(3):
                xx = x + (j - 1) * 0.199
                g.tube(
                    (xx, y - 0.47, z + 0.089),
                    (xx, y + 0.47, z + 0.089),
                    0.110,
                    STRAW[(i + 2 * j) % 4],
                    n=12,
                    smooth=True,
                )
            for a in (y - 0.34, y + 0.33):
                g.cord(
                    [
                        (s * 1.60, a, 2.45),
                        (s * 1.25, a, 2.71),
                        (s * 1.09, a, 2.764),
                        (s * 0.69, a, 2.758),
                        (s * 0.41, a, 2.61),
                    ],
                    0.016,
                    LINE,
                )
            if i == 2:
                for j in range(7):
                    xx = x - 0.19 + 0.062 * j
                    g.tube((xx, y - 0.37, z + 0.218), (xx, y + 0.425, z + 0.218), 0.037, PALE, n=8)
        # Side sweeps cross the direction of the strakes.
        for i in range(2):
            x = s * (1.73 + 0.035 * i)
            g.tube((x, -6.84, 2.11 - i * 0.17), (x, 0.87, 1.15 + i * 0.3), 0.042, BAMBOO, 0.032, n=8)
    g.out("舷侧备篙与篾卷", parent=o)


def boss_bolt(g, p, s):
    g.tube(p, V(p) + V((s * 0.013, 0, 0)), 0.032, IRON, n=7)
    g.ball(V(p) + V((s * 0.016, 0, 0)), (0.012, 0.021, 0.021), BRONZE, 7, 4)


def winches(o, fine=False):
    g = Mesh()
    for x in (-0.90, 0.90):
        s = -1 if x < 0 else 1
        g.slab((x, 7.06, HEAD), (x, 7.57, 1.97), 0.122, 0.134, FLAX[2])
        g.box((x, 7.54, 1.71), (0.145, 0.189, 0.596), POST[1])
        g.box((x, 7.54, 1.99), (0.18, 0.222, 0.078), HEART)
        g.box((x, 7.27, HEAD + 0.065), (0.168, 0.84, 0.116), TEAK[4])
        g.tube((x - s * 0.068, 7.535, 1.824), (x + s * 0.096, 7.535, 1.824), 0.13, IRON, n=14)
        for d in (-1, 1):
            p = (x + s * (0.226 + d * 0.048), 7.54, 1.825)
            g.tube(
                V(p) + V((0, d * 0.32, -0.14)), V(p) + V((0, -d * 0.32, 0.14)), 0.04, POST[2], n=8
            )
    g.tube((-1.27, 7.54, 1.824), (1.27, 7.54, 1.824), 0.102, FLAX[1], n=20, smooth=True)
    for x in (-1.29, -0.57, 0.57, 1.29):
        g.tube((x - 0.018, 7.54, 1.824), (x + 0.018, 7.54, 1.824), 0.16, HEART, n=16)
        g.tube((x - 0.012, 7.54, 1.824), (x + 0.012, 7.54, 1.824), 0.17, IRON, n=16)
    g.tube((-0.54, 7.54, 1.824), (0.54, 7.54, 1.824), 0.126, LINE, n=18, smooth=True)
    if fine:
        lash(g, (-0.518, 7.54, 1.824), (0.513, 7.54, 1.824), 0.135, HEMP, 23, 0.021)
        lash(g, (-0.194, 7.54, 1.824), (0.328, 7.54, 1.824), 0.166, LINE, 12, 0.020)
    g.cord(
        [
            (0.227, 7.71, 1.83),
            (0.197, 7.788, 1.59),
            (0.159, 7.88, 1.51),
            (0.086, 7.914, 0.93),
            (-0.24, 7.893, 0.795),
            (-0.714, 7.882, 0.86),
            (-1.32, 7.62, 1.24),
            (-1.33, 7.32, 1.583),
        ],
        0.026,
        LINE,
    )
    g.tube((-1.63, 7.77, 1.419), (1.63, 7.77, 1.419), 0.096, FLAX[1], n=16, smooth=True)
    for s in (-1, 1):
        u = 1.44 * s
        g.tube((u, 7.759, 1.395), (u, 7.784, 1.583), 0.065, HEART, n=8)
        g.tube((u - 0.118, 7.789, 1.558), (u + 0.118, 7.789, 1.558), 0.033, BRONZE, n=8)
        g.box((0.837 * s, -7.92, 2.02), (0.131, 0.15, 0.652), POST[2])
        g.slab((0.81 * s, -7.13, STERN), (0.837 * s, -7.92, 2.24), 0.092, 0.09, PINE)
    g.tube((-1.5, -7.91, 2.264), (1.5, -7.91, 2.264), 0.106, FLAX[3], n=12, smooth=True)
    g.box((0, -7.94, 2.379), (2.8, 0.12, 0.116), HEART)
    for y in (-7.62, -6.88):
        for s in (-1, 1):
            g.box((1.28 * s, y, 2.02), (0.085, 0.108, 0.49), POST[3])
            g.box((s * 1.28, -7.39, 2.256), (0.087, 1.05, 0.084), TEAK[1])
    g.out("辘轳与缆桩 · bow windlass", parent=o, bevel=0.006 if fine else 0)


def rudder(o):
    g = Mesh()
    for h in (1.25, 1.76, 2.14):
        g.box((0, -8.30, h), (0.55, 0.29, 0.121), HEART)
        g.box((0, -8.52, h), (0.284, 0.26, 0.13), IRON)
        for s in (-1, 1):
            g.tube((s * 0.136, -8.532, h), (s * 0.166, -8.532, h), 0.041, BRONZE, n=9)
            g.ball((s * 0.167, -8.532, h), (0.01, 0.025, 0.025), IRON, 9, 5)
    g.out("舵承", parent=o)
    g = Mesh()
    g.tube((0, 0, -1.1), (0, 0, 2.971), 0.104, POST[1], 0.091, 16, True)
    for z in (0.84, 1.16, 2.04, 2.39, 2.75):
        g.tube((0, 0, z), (0, 0, z + 0.09), 0.116, IRON, n=12)
    for i in range(5):
        v = i / 5
        y = -0.183 - i * 0.20
        a, b = y - 0.099, y + 0.099

        def edge(y):
            return 0.808 - 0.272 * abs(y) - 0.161 * y * y

        def plank(z):
            return [(-0.064, a, z(a)), (0.064, a, z(a)), (0.064, b, z(b)), (-0.064, b, z(b))]

        g.rings(
            [plank(lambda y: -1.20 + 0.248 * y * y), plank(edge)], POST[(i + 3) % 4], True, False
        )
        g.beam((0, a, edge(a)), (0, b, edge(b)), 0.143, WET, 0.036)
        for s in (-1, 1):
            g.tube((s * 0.064, a, 0.038), (s * 0.064, a, edge(a)), 0.0047, HEART, n=6)
            g.ball((s * 0.069, y, edge(y) - 0.079), (0.009, 0.019, 0.019), IRON, 9, 6)
    for h in (-0.774, 0.276):
        g.box((0, -0.484, h), (0.163, 1.076, 0.104), WET)
        for s in (-1, 1):
            g.box((s * 0.083, -0.517, h), (0.009, 0.96, 0.058), IRON)
            for i in range(5):
                y = -0.186 - i * 0.19
                g.tube((s * 0.083, y, h), (s * 0.095, y, h), 0.027, BRONZE, n=11)
                g.ball((s * 0.097, y, h), (0.009, 0.016, 0.016), IRON, 9, 6)
    for h in (0.789, 0.931):
        g.hoop((0, 0, h), (0, 0, 1), 0.108, 0.011, BRONZE)
    lash(g, (0, 0, 0.546), (0, 0, 0.711), 0.107, LINE, 6, 0.014)
    g.tube((0, -0.23, 2.846), (0, 1.94, 2.531), 0.078, BAMBOO, 0.055, n=12, smooth=True)
    lash(g, (0, 1.16, 2.645), (0, 1.80, 2.552), 0.064, LINE, 14, 0.021)
    p = g.out("尾舵 • sweep", p=(0, -8.55, 0), parent=o, bevel=0.007)
    for f in samples(1, LAST, 5):
        key(p, f, rotation_euler=(0, 0, helm(seconds(f))))
    linear(p)
    return p


def helm(t):
    return radians(
        4 * sin(t * 1.68)
        - 8 * ramp(t, 12, 22, 27, 31)
        + 10 * ramp(t, 29, 36, 43, 48)
        + 6 * ramp(t, 52, 55, 61, 64)
    )


def rig(root):
    section("31  活桅   •   Spar")
    x, y, z = SHIP["heel"]
    o = obj("倒桅   •   Heel", None, (x, y, z), root)
    length = SHIP["mast"]
    g = Mesh()
    g.tube((0, 0, -0.135), (0, 0, length), 0.148, POST[2], 0.076, n=20, smooth=True)
    for h in (0.22, 1.0, length - 0.65, length - 0.38, length - 0.09):
        r = 0.16 - 0.069 * h / length
        g.tube((0, 0, h), (0, 0, h + 0.071), r, IRON, n=18)
        g.tube((0, 0, h + 0.058), (0, 0, h + 0.072), r + 0.004, BRONZE, n=18)
    for h in (1.4, length * 0.55, length - 0.96):
        lash(g, (0, 0, h), (0, 0, h + 0.246), 0.16 - 0.07 * h / length, HEMP, 8, 0.015)
    # Twin cheeks hold the halyard sheaves above the head of the spar.
    for s in (-1, 1):
        g.box((s * 0.072, 0.066, length - 0.34), (0.041, 0.197, 0.456), POST[1])
    g.tube((-0.16, 0.128, length - 0.352), (0.16, 0.128, length - 0.352), 0.039, IRON, n=10)
    g.tube((-0.05, 0.128, length - 0.352), (0.05, 0.128, length - 0.352), 0.098, PINE, n=14)
    # A stowed spar and short lanyards are attached to the folding topmast.
    g.tube((-0.117, 0.104, 0.6), (-0.096, 0.082, length - 0.93), 0.043, BAMBOO, 0.034, n=10)
    g.cord(
        [
            (0.105, 0.054, 0.33),
            (0.171, 0.092, 2.8),
            (0.17, 0.09, 5.5),
            (0.12, 0.09, 7.5),
            (0.091, 0.061, length - 0.49),
        ],
        0.017,
        HEMP,
    )
    g.out("杉桅与滑轮", parent=o)
    animate(o, between(16, 45, 3), lambda t: (None, (tip_angle(t), 0, 0)))
    g = Mesh()
    for s in (-1, 1):
        g.box((s * 0.232, y, 1.94), (0.16, 0.21, 2.007), POST[2])
        for h in (1.19, 2.43, 2.90):
            g.box((s * 0.232, y, h), (0.17, 0.217, 0.073), IRON)
        g.slab((s * 0.67, y, 0.988), (s * 0.238, y, 2.54), 0.157, 0.12, FLAX[2])
        g.box((s * 0.356, -7.46, 2.44), (0.114, 0.122, 1.33), POST[1])
        g.slab((s * 0.52, -6.98, STERN), (s * 0.356, -7.46, 2.892), 0.086, 0.086, HEART)
    g.tube((-0.51, y, z), (0.51, y, z), 0.094, IRON, n=14)
    for a in (-0.51, 0.51):
        g.ball((a, y, z), (0.037, 0.089, 0.089), BRONZE, 12, 6)
    # The tapered top rests in the padded crutch at 86.6 degrees.
    g.tube((-0.5, -7.46, 3.165), (0.5, -7.46, 3.165), 0.061, FLAX[1], n=12)
    lash(g, (-0.275, -7.46, 3.165), (0.275, -7.46, 3.165), 0.075, LINE, 14, 0.018)
    # Pin rack for four running lines and cheek pulleys at the folding hinge.
    g.tube((-0.81, 1.92, 2.735), (0.81, 1.92, 2.735), 0.041, HEART, n=10)
    g.box((0, 2.40, 2.339), (1.48, 0.112, 0.078), HEART)
    for j in (-1, 1):
        g.box((j * 0.697, 2.4, 2.284), (0.082, 0.131, 0.22), POST[1])
        for h in (0.422, 0.619):
            a = h * j
            g.tube((a - 0.041, 1.92, 2.74), (a + 0.041, 1.92, 2.74), 0.074, BRONZE, n=15)
            g.tube((a, 2.4, 2.238), (a, 2.4, 2.483), 0.034, BAMBOO, n=10)
            lash(g, (a, 2.4, 2.38), (a, 2.4, 2.425), 0.042, LINE, 2, 0.012)
    # Transom fairleads for the two outer stays. A separate central pin
    # takes the tail rope aft of the helmsman when the spar is lowered.
    for xx, yy, zt in ((-1.371, -7.875, 2.361), (1.371, -7.875, 2.361), (0.558, -8.099, 2.518)):
        g.tube((xx, yy, at(yy) - 0.101), (xx, yy, zt + 0.054), 0.077, POST[2], 0.068, n=12)
        g.tube((xx - 0.131, yy, zt - 0.071), (xx + 0.131, yy, zt - 0.071), 0.038, HEART, n=10)
        g.hoop((xx, yy, zt - 0.171), (0, 0, 1), 0.078, 0.013, BRONZE, n=15)
        lash(g, (xx, yy, zt - 0.062), (xx, yy, zt + 0.021), 0.076, LINE, 4, 0.013)
    g.out("桅座与承木", parent=root, bevel=0.009)
    if not ROUGH:
        rig_lines(root)
    return o


def rig_lines(root):
    # Lines lead to fixed cleats on the moving deck. Shape keys increase the sag
    # as the shrouds unload, instead of allowing them to cut through the house.
    for s in (-1, 1):
        for j, (ratio, yy, xx) in enumerate(
            ((0.97, -5.95, 1.735), (0.92, -3.19, 1.90), (0.552, -0.48, 1.98), (0.86, 0.70, 1.90))
        ):

            def shroud(t):
                h = 0.149 - 0.095 * ratio
                a = V(spar(t, ratio, h * s, 0.037))
                if j == 0:
                    b = V((1.371 * s, -7.875, 2.361))
                    fold = sin(tip_angle(t))
                    return [
                        mix(a, b, u) + V((s * 0.185, 0.032, -0.081 - 0.116 * fold)) * sin(u * pi)
                        for u in points(0, 1, 24)
                    ]
                b = V((xx * s, yy, at(yy) + 0.16))
                fold = sin(tip_angle(t))
                c = V((s * 1.881, mix(a.y, yy, 0.629), max(2.68, mix(a.z, b.z, 0.6))))
                d = V((s * 1.948, mix(a.y, yy, 0.86), 1.88))
                pts = []
                for u in points(0, 1, 24):
                    mid = mix(a, b, u) + V(
                        (s * 0.108 * sin(pi * u), 0.086 * sin(u * pi), -0.17 * sin(u * pi))
                    )
                    if u < 0.66:
                        q = mix(a, c, u / 0.66) + V((0, 0.127 * fold, -0.05)) * sin(pi * u / 0.66)
                    elif u < 0.85:
                        q = mix(c, d, (u - 0.66) / 0.19)
                    else:
                        q = mix(d, b, (u - 0.85) / 0.15)
                    blend = smooth(fold, 0.20, 0.88)
                    p = mix(mid, q, blend)
                    p.x += s * 0.12 * sin(pi * u)
                    pts.append(p)
                return pts

            moving_cord(
                f"索 · {s:+d} / {j + 1}",
                root,
                between(16, 44, 6),
                shroud,
                0.016 if j else 0.023,
                LINE if j % 2 == 0 else HEMP,
            )
        for j in range(2):

            def halyard(t):
                top = V(spar(t, 0.968 - j * 0.03, s * 0.082, 0.133))
                # Fore tackle returns to the pivot through an elevated cheek.
                guide = V((s * (0.422 + j * 0.197), 1.92, 2.76))
                return sag(top, guide, 0.08 + 0.031 * j) + [V((guide.x, 2.4, 2.38))]

            moving_cord(
                f"走绳 {s:+d} / {j + 1}",
                root,
                between(16, 44, 5),
                halyard,
                0.017,
                LINE if j else HEMP,
            )

    # Tail running cable. One end stays high enough to remain over the roof.
    def back(t):
        a = V(spar(t, 0.954, 0.08, 0.11))
        b = V((0.558, -8.099, 2.518))
        return sag(a, b, 0.054 + 0.057 * sin(tip_angle(t))) + [
            V((0.648, -8.062, 2.317)),
            V((0.616, -7.819, 1.831)),
        ]

    moving_cord("后索", root, between(16, 44, 6), back, 0.023, LINE)
