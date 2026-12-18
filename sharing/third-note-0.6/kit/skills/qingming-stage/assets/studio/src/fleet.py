"""Waiting vessels, working landings and a small ferry. S01, S05, S06.
All hulls point +Y in object space, and use local water level z = 0.
"""

from paint import *
from kinetic import *
from quay import LANDINGS
from bazaar import chest, basket
from junk import wicker, lash, coil
from town import crock, VATS, lamp

rnd = Random(281135)
U = rnd.uniform
WATERLINE = mat("Oiled planking", "513627", 0.41)
REEVE = mat("Basket binding", "523520")
CLOTH = texture(mat("Boat mat", "ba9a68"), stretch=(7, 1, 1), freq=13, contrast=0.276, bump=0.003)
BLUE = texture(mat("Ferry cloth", "4f7274"), freq=6, bump=0.002)
# landing, length, beam, kind, y adjustment, yaw in degrees, position of forward end
CRAFT = [
    (0, 5.39, 1.61, "skiff", 1.724, 2),
    (1, 9.34, 2.64, "grain", -1.324, 181),
    (2, 11.96, 3.35, "cabin", -0.842, -2.35),
    (3, 13.414, 3.342, "grain", -1.34, 7.1),
    (4, 11.779, 3.141, "cabin", 0.413, 182.7),
    (5, 8.343, 2.37, "mat", -1.73, 3.5),
    (6, 9.41, 2.498, "grain", 1.036, 177),
    (7, 13.328, 3.25, "cabin", -1.34, -3.59),
]
NAMES = {"skiff": "小舢", "mat": "篷舟", "grain": "粮船", "cabin": "客船"}


def breadth(v):
    return 1 - 0.148 * v * v - 0.394 * v**6


def build_hull(length, beam, kind, idx):
    g = Mesh()
    h = beam * 0.245
    half = length * 0.5

    def row(t, s, z):
        k = 0.66 + 0.346 * sin(0.54 * pi * z)
        return V((s * k * beam * 0.5 * breadth(t), t * half, h * (mix(-0.68, 1, z) + 0.706 * t**4)))

    # Hull strakes run between end caps, with a narrow black rubbing rail.
    for s in (-1, 1):
        for j in range(8):
            u, v = j / 8, (j + 1) / 8
            strip = [[row(t, s, u), row(t, s, v)] for t in points(-1, 1, 22)]
            g.shell(strip, WATERLINE if j < 4 else TEAK[(j + idx) % 5], True, s > 0)
        for q in (0.47, 0.614, 0.796, 1):
            g.cord(
                [row(t, s, q) for t in points(-1, 1, 27)],
                0.049 if q == 1 else 0.028,
                HEART if q < 1 else FLAX[1],
                7,
            )
        for j in range(4):
            g.shell(
                [
                    [
                        row(t, s, (j + 6) / 10) - V((0.046 * s, 0, 0)),
                        row(t, s, (j + 7) / 10) - V((0.046 * s, 0, 0)),
                    ]
                    for t in points(-1, 1, 22)
                ],
                TEAK[4],
                True,
                s < 0,
            )
        for t in points(-0.87, 0.87, 11):
            q = row(t, s, 1)
            q.x -= s * 0.083
            g.tube((q.x * 0.926, q.y, 0.126), q + V((0, 0, 0.057)), 0.051, HEART, n=6)
        for t in (-0.69, 0.18, 0.72):
            q = row(t, s, 0.987)
            g.cord(
                [
                    q + V((-0.171 * s, 0, -0.079)),
                    q + V((-0.048 * s, 0, 0.045)),
                    q + V((0.081 * s, 0, 0.056)),
                    q + V((0.117 * s, 0, -0.346)),
                ],
                0.021,
                LINE,
            )
            for j in range(2):
                g.hoop(
                    q + V((0.079 * s, 0, -0.297 + 0.036 * j)), (1, 0, 0), 0.128, 0.032, HEMP, 13, 5
                )
    for t in (-1, 1):
        g.shell(
            [[row(t, -1, u), row(t, 1, u)] for u in points(0, 1, 9)],
            FLAX[(idx + 1) % 5],
            reverse=t > 0,
        )
        for u in (0.51, 0.764, 1):
            g.tube(row(t, -1, u), row(t, 1, u), 0.038, HEART)
    g.shell([[row(t, -1, 0), row(t, 1, 0)] for t in points(-1, 1, 24)], WET, reverse=True)
    # Fore and after benches. A central, lower floor carries the cargo.
    for j in range(10):
        a, b = j * 0.2 - 1, (j + 1) * 0.2 - 1.007
        g.shell(
            [
                [
                    (beam * 0.447 * u * breadth(t), t * half, h * 0.416 + h * 0.706 * t**4)
                    for u in (a, b)
                ]
                for t in points(-1, 1, 23)
            ],
            TEAK[j % 6],
            True,
        )
    for a, b in ((-0.995, -0.634), (0.693, 0.995)):
        pts = points(a, b, 8)
        for u, v in zip(pts, pts[1:]):
            k = (u + v) / 2
            g.box(
                (0, k * half, h * 1.13 - 0.036),
                (beam * breadth(k) * 0.955, (v - u) * half - 0.009, 0.069),
                FLAX[int(67 * k) % 5],
            )
    for s in (-1, 1):
        g.tube(
            (0, s * 0.893 * half, h * 0.771), (0, s * 0.893 * half, h * 1.62), 0.071, POST[2], n=10
        )
        lash(
            g,
            (0, s * 0.893 * half, h * 1.352),
            (0, s * 0.893 * half, h * 1.475),
            0.081,
            HEMP,
            4,
            0.015,
        )
    coil(g, (-beam * 0.132, 0.786 * half, h * 1.132 + 0.027), min(0.186, 0.111 * beam), 4, 0.015)
    # Spare pole and stowed oar. These do not disturb the water.
    a, b = V((0.286 * beam, -half * 0.858, h * 1.463)), V((0.296 * beam, half * 0.777, h * 1.292))
    g.tube(a, b, 0.037, BAMBOO, 0.029, n=8)
    g.tube(a, mix(a, b, 0.147), 0.051, HEART, 0.037, n=8)
    if kind == "cabin":
        span = beam * 0.326
        z = h * 0.938
        for s in (-1, 1):
            x = s * span
            for i, y in enumerate(points(-0.626 * half, 0.536 * half, 6)):
                if i < 6:
                    d = half * 1.162 / 6
                    g.box(
                        (x, y + d * 0.5, z + 0.501),
                        (0.051, d - 0.028, 1.283),
                        DYE[9] if i in (1, 4) else SHADOW,
                    )
                    for j in range(6):
                        y0 = y + (j + 0.5) * d / 6
                        g.box(
                            (x + s * 0.047, y0, z + 0.528),
                            (0.036, 0.022 if i in (1, 4) else d / 6 - 0.014, 0.996),
                            FLAX[(i + idx) % 4],
                        )
                g.box((x + s * 0.032, y, z + 0.54), (0.125, 0.097, 1.37), TEAK[4])
            for zz in (-0.029, 0.214, 0.967, 1.145):
                g.box(
                    (x + 0.056 * s, -0.045 * half, z + zz),
                    (0.114, 1.216 * half, 0.083),
                    TEAK[2 if zz == 0.214 else 4],
                )
        for y in (-0.621 * half, 0.54 * half):
            g.box((0, y, z + 0.419), (span * 2, 0.098, 1.345), SHADOW)
            for j in (-4, -3, -2, 2, 3, 4):
                g.box(
                    (j * span * 0.221, y + 0.063, z + 0.537),
                    (span * 0.219, 0.049, 1.234),
                    TEAK[j % 5],
                )
            lamp(g, (span * 0.734, y + 0.218, z + 0.789), 0.451)
        wicker(g, -0.666 * half, 0.59 * half, span + 0.181, z + 1.21, 0.405, False)
        g.tube((0, 0.64 * half, z - 0.344), (0, 0.64 * half, z + 3.081), 0.085, POST[1], 0.054, 10)
        for s in (-1, 1):
            g.cord(
                sag((0, 0.64 * half, z + 2.928), (s * span, -0.676 * half, z + 1.233), 0.131),
                0.018,
                LINE,
            )
        if idx in (4, 7):
            g.tube(
                (0, -0.341 * half, z + 1.44),
                (0, -0.341 * half, z + 5.827),
                0.102,
                POST[3],
                0.049,
                12,
            )
            for s in (-1, 1):
                top = V((0, -0.341 * half, z + 5.601))
                for y in (-0.672, 0.715):
                    g.cord(sag(top, (s * span, y * half, z + 1.424), 0.194), 0.021, LINE)
    elif kind == "mat":
        for j in range(3):
            a = half * (-0.63 + 0.337 * j)
            b = half * (-0.291 + 0.337 * j)

            def ribs(y, k=0):
                return [
                    (beam * 0.404 * cos(v) * (1 + k), y, h * 0.925 + beam * 0.539 * sin(v) * (1 + k))
                    for v in points(0, pi, 19)
                ]

            g.shell([ribs(a), ribs(b)], STRAW[(idx + j) % 4], True)
            for y in points(a, b, 4):
                g.cord(
                    ribs(y, 0.018),
                    0.031 if y in (a, b) else 0.016,
                    HEART if y in (a, b) else BAMBOO,
                    7,
                )
            for s in (-1, 1):
                g.box((s * beam * 0.393, (a + b) / 2, h * 0.878), (0.072, b - a, 0.298), HEART)
    elif kind == "grain":
        # Piled bundles and larger storage jars beneath two spans of reed mat.
        for k in range(5):
            y = half * (-0.513 + 0.241 * k)
            for j in (-1, 0, 1):
                xx = j * beam * 0.233
                a = h * (0.42 + 0.706 * (y / half) ** 4)
                if j == 0 and k == 4:
                    crock(g, (xx, y, a), 0.249, 0.671, VATS[k % 5], True)
                    continue
                for level in range(2 + (j == 0)):
                    q = V((xx, y, a + 0.218 + level * 0.365))
                    g.ball(q, (0.342, 0.478, 0.229), rnd.choice(STRAW), 10, 5)
                    for yy in (-0.19, 0.19):
                        g.cord(
                            [q + V((0.32 * cos(v), yy, 0.216 * sin(v))) for v in points(0, tau, 16)],
                            0.021,
                            LINE,
                            5,
                            closed=True,
                        )
        for j in (-0.512, -0.271, 0.035):
            y = half * j
            g.cord(
                [
                    (-beam * 0.461, y, h * 1.05),
                    (-beam * 0.336, y, h + 0.587),
                    (0, y, h + 0.844),
                    (beam * 0.331, y, h + 0.573),
                    (beam * 0.461, y, h * 1.05),
                ],
                0.026,
                LINE,
            )
        g.shell(
            [
                [
                    (x * beam, y, h + height)
                    for x, height in (
                        (-0.45, -0.06),
                        (-0.361, 0.512),
                        (0, 0.821),
                        (0.361, 0.512),
                        (0.45, -0.17),
                    )
                ]
                for y in (-0.583 * half, 0.186 * half)
            ],
            BLUE,
            True,
        )
        if idx == 1:
            for s in (-1, 1):
                p = V((0, -half * 0.303, 4.466))
                g.cord(sag(p, (s * beam * 0.411, half * 0.534, h + 0.079), 0.166), 0.023, HEMP)
                g.cord(sag(p, (s * beam * 0.333, -half * 0.72, h * 0.972), 0.1), 0.019, LINE)
            g.tube((0, -half * 0.303, 0.552), (0, -half * 0.303, 4.62), 0.086, FLAX[0], 0.046, n=10)
    else:
        for k in (-0.501, 0.44):
            g.box((0, k * half, h * 0.94), (beam * 0.866, 0.31, 0.065), FLAX[1])
        basket(g, (0.146, 0.073, h * 0.416), 0.216, 0.236, -1, True, 1)
        crock(g, (-0.137, -0.496, h * 0.431), 0.157, 0.358, VATS[2], True)
    return g


def moor(idx, length, beam, kind, dy, yaw):
    s, y, edge, width, tip = LANDINGS[idx]
    d = beam * 0.5 + 0.371
    p = V((s * (edge - d), y + dy, 0))
    a = radians(yaw)
    name = f"{NAMES[kind]} {idx + 1} · moored"
    root = build_hull(length, beam, kind, idx).out(name)
    phase = idx * 0.971
    bob(root, p, a, phase, 0.78)
    root["landing"] = idx + 1
    root["length"] = length
    root["beam"] = beam
    for sign in (-1, 1):
        post = V((s * (edge + 0.138), y + sign * (width / 2 - 0.142), 0.913))
        u = sign if cos(a) > 0 else -sign
        cleat = V((0, u * length * 0.4465, beam * 0.346))

        def rope(t):
            k = tau * t / 7.5 + phase
            c = p + V((0.028 * sin(k), 0.053 * cos(k), 0.025 * sin(2 * k - 0.4))) * 0.78
            rot = Euler(
                (0.007 * cos(2 * k) * 0.78, 0.013 * sin(k + 0.6) * 0.78, a + 0.004 * sin(k))
            ).to_matrix()
            # Take the line across a chock at the gunwale, above the end plank.
            toe = c + rot @ V(
                (s * beam * 0.319 * (1 if cos(a) > 0 else -1), u * length * 0.412, beam * 0.371)
            )
            return [c + rot @ cleat] + sag(toe, post, 0.151 + 0.037 * sin(k + sign), 8)

        moving_cord("系泊缆 · mooring", None, between(0, 7.5, 9), rope, 0.022, LINE, n=6, cycle=True)
    return root


FERRIER = V((-0.267, -2.983, 0.5697))


def ferry_track(t):
    return (
        (-6.41 + 0.683 * sin(0.089 * t), 61.83 - 0.563 * t, 0.031 * sin(t * 1.67)),
        (0.011 * cos(0.93 * t), 0.018 * sin(0.84 * t), pi + 0.108 * cos(t * 0.089)),
    )


def scull(t):
    k = tau * t / 3.25
    center = FERRIER + V((-0.476, 0.154 * sin(k), 1.103 + 0.121 * cos(k)))
    d = V((-0.58, 0.443 * sin(k), -0.733 - 0.082 * cos(k))).normalized()
    return center, d, k


def ferry():
    from figure import human, hold

    root = build_hull(7.66, 2.058, "mat", 12).out("对渡 · returning ferry")
    animate(root, samples(0, LAST + 1, 6), ferry_track)
    origin = FERRIER
    g = Mesh()
    g.tube((0, 0, -0.604), (0, 0, 2.734), 0.031, PALE, 0.033, n=8)
    g.ball((0, 0, 2.364), (0.112, 0.035, 0.476), FLAX[0], 10, 7)
    o = g.out("小舟橹", parent=root)
    frames = between(0, 3.25, 4)

    def fn(t):
        c, d, k = scull(t)
        return c, align(c, c + d)

    animate(o, frames, fn, True)

    def rowing(t):
        c, d, k = scull(t)
        m = Matrix.Rotation(pi, 3, "Z")
        p = m @ (c - origin)
        u = m @ d
        return dict(
            hips=(0.026, 0.036 * sin(k), 0.786 + 0.032 * cos(k)),
            feet={1: (0.069, 0.147, 0, 0), -1: (-0.096, -0.161, 0, 0)},
            nod=(0, 0.116 + 0.156 * sin(k), -1.086),
            lean=(0, 0.224 + 0.079 * sin(k), -0.236),
            hands={-1: hold(p - u * 0.182, u), 1: hold(p + u * 0.174, u)},
        )

    human(
        109,
        origin,
        pi,
        root,
        name="小舟橹手",
        role="deck",
        hat="straw",
        beard=2,
        dye=DYE[3],
        pose=rowing,
        frames=frames,
        cycle=True,
        fine=False,
    )
    return root


def build():
    section("32  埠边行舟   •   Fleet")
    boats = [moor(*spec) for spec in CRAFT]
    ferry()
    return boats
