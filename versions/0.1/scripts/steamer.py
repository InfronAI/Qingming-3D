"""Bamboo lattice, a hand lifting the lid and a chopstick grip solved against the bun."""

from macro import *
from vapor import vapour
from mathutils.bvhtree import BVHTree
from forms import frame_path

reeds = [
    grain(mat("Bamboo · " + str(i), c, 0.566), 127, 0.169, (0.66, 0.911, 12.39), 0.000116)
    for i, c in enumerate(["d9a25e", "c08849", "e1b36b", "ad713d", "d39d54"])
]
slats = [
    grain(mat("Bamboo · slat " + str(i), c, 0.58), 44, 0.16, (0.65, 14, 2), 0.000216)
    for i, c in enumerate(["cf9752", "dbac68", "b27d41"])
]
binding = mat("Reed binding", "88512a", 0.651)
wrapper = grain(mat("Lotus wrapper", "9d9e59", 0.569), 256, 0.217, bump=0.000121)
bread = grain(mat("Leavened skin", "ffebc4", 0.627), 296, 0.117, bump=0.000324)
bs = bread.node_tree.nodes["Principled BSDF"]
bs.inputs["Subsurface Weight"].default_value = 0.105
bs.inputs["Subsurface Scale"].default_value = 0.0046
bamboo = grain(mat("Chopstick · bamboo", "ac6431", 0.423), 147, 0.28, (6, 8, 0.3), 0.000105)
lacquer = grain(mat("Chopstick · lacquer", "813521", 0.295), 146, 0.141, bump=0.000034)
table_height = 0.125


def bun(p, index=0, hero=False):
    g = Mesh()
    n = 154 if hero else 88
    profile = [
        (0, 0.022, 0),
        (0.0014, 0.0255, 0),
        (0.0054, 0.033, 0.02),
        (0.013, 0.0394, 0.096),
        (0.022, 0.0421, 0.165),
        (0.031, 0.0428, 0.307),
        (0.038, 0.04056, 0.519),
        (0.047, 0.0347, 0.837),
        (0.054, 0.0263, 1),
        (0.058, 0.0187, 0.908),
        (0.061, 0.0136, 0.714),
        (0.065, 0.01068, 0.672),
        (0.0659, 0.008, 0.55),
        (0.063, 0.005, 0.364),
        (0.0594, 0.004, 0.124),
        (0.0586, 0.0009, 0),
    ]

    def fold(z, r, h, t):
        turn = 0.682 * ease((z - 0.027) / 0.043)
        t += 0.029 * sin(4 * t + index * 2.16)
        phase = 11 * (t - turn) + 0.263 * sin(3 * t + index)
        pinch = ((1 + cos(phase + 0.42 * sin(phase))) * 0.5) ** 3
        width = r + 0.00472 * h * (0.32 - pinch) + 0.000691 * cos(2 * t + index)
        width *= 1 + 0.011 * sin(7 * t + index)
        x = width * cos(t) + 0.00228 * turn * cos(index * 1.34)
        y = width * sin(t) + 0.00385 * turn * sin(index * 0.94 - 0.51)
        height = z + h * (
            0.0023 * sin(phase + 0.26)
            + 0.00146 * cos(4 * t + index)
            + 0.000739 * sin(2 * t + index)
        )
        return (x, y, max(0, height))

    rows = [
        [fold(*section, a * tau / n) for a in range(n)]
        for section in spline(profile, 4 if hero else 2)
    ]
    g.rings(rows, bread)
    o = g.out("Pleated bun", p)
    if hero:
        o["hero"] = True
        o.shape_key_add(name="Proofed")
        grip = o.shape_key_add(name="Finger pressure", from_mix=False)
        for v in grip.data:
            x, y, z = v.co
            v.co.y -= math.copysign(
                0.00144 * exp(-(((x - 0.004) / 0.018) ** 2) - ((z - 0.03) / 0.016) ** 2), y
            )
        for f, t in [(1, 0), (15, 0), (17, 1), (49, 1)]:
            key(grip, f, value=t)
    return o


def leaf(g, x, y, z, a):
    # A small steamed leaf under each bun; radial veins catch the low rim light.
    center = V((x, y, z))
    d = V((cos(a), sin(a), 0))
    b = V((-sin(a), cos(a), 0))

    def at(u, v):
        w = sin(u * pi) ** 0.632
        edge = 0.0056 * abs(v) ** 4 + 0.0029 * (1 - w) ** 2
        return (
            center
            + d * (u - 0.5) * 0.102
            + b * (v * w * 0.0446)
            + V((0, 0, edge * (0.8 + 0.19 * sin(u * 19 + v * 2.65 + a))))
        )

    g.part(
        [at(i / 24, j / 6) for i in range(25) for j in range(-6, 7)],
        [(k, k + 13, k + 14, k + 1) for k in range(24 * 13) if k % 13 != 12],
        wrapper,
        True,
    )
    for j in range(3):
        for s in (-1, 1):
            sweep(
                g,
                [at(0.24 + j * 0.148 + 0.024 * k, s * 0.1 * k) for k in range(11)],
                0.000396,
                greens[3],
                5,
            )


def basket():
    g = Mesh()
    for i in range(3):
        z = 0.05275 * i
        g.lathe(
            (0, 0, z),
            [
                (0.167, 0),
                (0.169, 0.0011),
                (0.17, 0.003),
                (0.1703, 0.0477),
                (0.1699, 0.0513),
                (0.1691, 0.0525),
                (0.161, 0.0525),
                (0.16, 0.05),
                (0.16, 0),
                (0.167, 0),
            ],
            reeds[[0, 4, 0][i]],
            120,
            closed=False,
        )
        for zz in (0.006, 0.0437):
            g.lathe(
                (0, 0, z + zz),
                [(0.17, 0), (0.1716, 0.0007), (0.1716, 0.004), (0.17, 0.005)],
                reeds[3],
                120,
                closed=False,
            )
            hoop(g, (0, 0, z + zz + 0.0017), 0.1717, 0.000536, reeds[2], 120, 5)
        for j in range(9):
            a = j * tau / 9 + i * 0.34

            def pin(xx, h, w=0.1706):
                return (w * cos(a + xx), w * sin(a + xx), z + h)

            for u in (-1, 1):
                for h in (0.0142, 0.036):
                    g.ball(pin(0.038 * u, h), (0.00195,) * 3, binding, 10, 6)
                sweep(
                    g,
                    [pin((k - 4) * 0.0095 * u, 0.0142 + 0.0027 * k, 0.1713) for k in range(9)],
                    0.001064,
                    reeds[1],
                    6,
                )
    g.lathe((0, 0, 0.105), [(0.161, 0), (0.161, 0.003)], reeds[3], 72)
    for j in range(-11, 12):
        y = j * 0.0136
        g.box((0, y, 0.1193), (2 * sqrt(0.1612**2 - y * y), 0.0118, 0.0096), slats[j % 3])
    for x in (-0.091, 0.091):
        g.box((x, 0, 0.111), (0.009, 0.263, 0.0083), reeds[3])
    g.out("Bamboo steamer", bevel=0.000411)
    g = Mesh()
    for j in range(7):
        a = j * tau / 7
        x = 0.108 * cos(a)
        y = 0.108 * sin(a)
        leaf(g, x, y, 0.12438, a + 1.016)
        o = bun((x, y, table_height), j + 1)
        o.scale = (1 + 0.02 * cos(j * 6.78), 0.98 + 0.043 * sin(j), 0.955 + 0.038 * sin(2 * j))
        o.rotation_euler.z = j * 2.17
    leaf(g, 0, 0, 0.12438, 0.434)
    g.out("Lotus leaves")


def lid():
    g = Mesh()
    g.lathe(
        (0, 0, 0),
        [
            (0.1632, 0),
            (0.172, 0),
            (0.173, 0.003),
            (0.173, 0.021),
            (0.17, 0.025),
            (0.162, 0.024),
            (0.16, 0.02),
            (0.161, 0.002),
            (0.1632, 0),
        ],
        reeds[0],
        112,
        closed=False,
    )
    hoop(g, (0, 0, 0.005), 0.1729, 0.00156, reeds[3], 112)
    hoop(g, (0, 0, 0.018), 0.1733, 0.00104, reeds[2], 112)
    hoop(g, (0, 0, 0.024), 0.1611, 0.00395, reeds[1], 112)

    def dome(r):
        return 0.019 + 0.0635 * (1 - (r / 0.164) ** 2)

    g.lathe(
        (0, 0, 0),
        [(r, dome(r) - 0.00314) for r in np.linspace(0.163, 0.0002, 42)],
        reeds[3],
        96,
        False,
        False,
    )
    # Interleave two orthogonal families of curved bamboo strips.
    step = 0.00934
    for j in range(-17, 18):
        u = j * step
        for a in (-1, 1):
            verts = []
            for k in range(121):
                for d in (-0.474, 0, 0.474):
                    x = u + d * step
                    y = (k / 60 - 1) * sqrt(0.164**2 - x * x)
                    z = (
                        dome(sqrt(x * x + y * y))
                        + 0.001776 * cos(y * pi / step + j * pi) * a
                        + 0.000641 * (0.5 - abs(d))
                    )
                    verts.append((x, y, z) if a == 1 else (-y, x, z))
            g.part(
                verts,
                [(k, k + 1, k + 4, k + 3) for k in range(360) if k % 3 < 2],
                reeds[(17 + 3 * j + a) % 5],
                True,
            )
    for j in range(12):
        a = j * tau / 12
        for i in range(-1, 2):
            t = a + 0.02 * i
            sweep(
                g,
                [
                    (r * cos(t), r * sin(t), z)
                    for r, z in [
                        (0.174, 0.004),
                        (0.174, 0.022),
                        (0.17, 0.0255),
                        (0.163, 0.0285),
                        (0.154, 0.03),
                        (0.151, 0.027),
                    ]
                ],
                0.001052,
                binding,
                7,
            )
    # Tapered stirrup and a rounded, horizontal handhold.
    handle = 0.118
    for s in (-1, 1):
        path = cubic(
            (0, 0.036 * s, handle),
            (0, 0.054 * s, handle),
            (0, 0.057 * s, 0.096),
            (0, 0.058 * s, 0.069),
            16,
        )
        sweep(g, path, 0.00516, reeds[1], 12)
        for u in (0.078, 0.08, 0.082):
            hoop(g, (0, 0.057 * s, u), 0.00534, 0.0011, binding, 18)
    sweep(
        g,
        [(0, y, handle) for y in (0.036, 0.034, 0.031, -0.031, -0.034, -0.036)],
        [0.00516, 0.00588, 0.00615, 0.00615, 0.00588, 0.00516],
        reeds[1],
        48,
    )
    cover = g.out("Steamer lid")
    lift_hand(cover, handle)
    for f in range(1, 20):
        t = ease((f - 1) / 13)
        turn = ease((f - 3) / 13)
        key(
            cover,
            f,
            location=(-0.286 * turn, 0.135 * turn, 0.1581 + 0.322 * t),
            rotation_euler=(-0.073 * turn, 0.546 * turn, -0.085 + 0.176 * turn),
        )


def lift_hand(cover, z):
    hand = obj("Baker · lid grip", None, (0, 0, z), cover)
    g = Mesh()
    palm(
        g,
        [
            (-206, 0, 55, 34, 22),
            (-144, 0, 51, 31, 18),
            (-116, 0, 48, 31, 17),
            (-94, -1, 42, 36, 18),
            (-71, 0, 34, 41, 18),
            (-52, 0, 30, 40, 16),
            (-37, 0, 28, 39, 13),
            (-27, 0, 27, 32, 7),
        ],
    )
    for i, (y, r) in enumerate([(29, 8.61), (10, 9.61), (-9, 9.04), (-27, 8.12)]):
        path = [
            (-47, y, 27, 1.3 * r),
            (-25, y, 29, 1.18 * r),
            (-7, y, 27, 1.07 * r),
            (7, y, 22, r),
            (14, y, 13, r),
            (15, y, 1, 0.961 * r),
            (12.9, y, -8, 0.943 * r),
            (6, y, -13.2, 0.872 * r),
            (-1, y, -13.4, 0.823 * r),
            (-5, y, -12.2, 0.611 * r),
            (-7.31, y, -11.41, 0.234 * r),
        ]
        sections = list(spline(path, 4))
        frames = frame_path([p[:3] for p in sections], (0, 1, 0))
        g.rings(
            [
                [
                    mm(pt + sec[3] * (u * cos(a) + v * sin(a) * 0.926))
                    for a in (tau * k / 20 for k in range(20))
                ]
                for (pt, u, v), sec in zip(frames, sections)
            ],
            flesh,
        )
        stroke(g, [(-15, y - 4, 35), (-15.7, y, 35), (-14.84, y + 4, 35)], 0.201)
    finger(
        g,
        [
            (-94, -19, 42, 14),
            (-77, -33, 31, 15.6),
            (-58, -39, 13, 14.7),
            (-41, -36, 4, 12),
            (-28, -24, 1, 10.89),
            (-17, -13, 1, 10.3),
            (-15, -8, 0, 8.6),
            (-14, -3, 0, 6.27),
            (-14, 0, 0, 2.31),
        ],
        up=(0, -0.93, 0.45),
    )

    def seat_fingers(points):
        # Compress the soft pads under the handle, including the opposed thumb.
        x, y, z = points.copy().T
        r = np.hypot(x, z)
        contact = 1 - smoothstep(0.00772, 0.0165, r)
        contact *= 1 - smoothstep(0.0305, 0.0345, np.abs(y))
        factor = 1 + contact * (0.006185 / np.maximum(r, 0.0001) - 1)
        points[:, 0] *= factor
        points[:, 2] *= factor

    sculpt(g, "Lifting grip", hand, fit=seat_fingers)
    silk(hand, -128, -1, cloths[4], 51)


def sticks(hero):
    skin = hero.data.shape_keys.key_blocks["Finger pressure"]
    target = BVHTree.FromPolygons(
        [v.co for v in skin.data], [p.vertices[:] for p in hero.data.polygons]
    )
    for sign in (-1, 1):
        direction = V((0.238, -0.028 * sign, 0.27)).normalized()
        g = Mesh()
        ball = 0.00352
        g.ball((0, 0, 0), (ball,) * 3, bamboo, 20, 12)
        sweep(
            g,
            [direction * t for t in (0, 0.024, 0.119, 0.183)],
            [ball, 0.00367, 0.00427, 0.00492],
            bamboo,
            20,
        )
        sweep(
            g,
            [direction * t for t in (0.182, 0.19, 0.317, 0.322)],
            [0.00489, 0.0051, 0.00561, 0.00467],
            lacquer,
            20,
        )
        for d in (0.177, 0.18, 0.188, 0.195, 0.309, 0.312):
            r = 0.00523 if d < 0.23 else 0.00589
            g.tube(direction * d, direction * (d + 0.00123), r, gilt, n=20, smooth=True)
        stick = g.out("Serving chopstick", parent=hero)
        low, high = 0.034, 0.064
        for _ in range(16):
            mid = (low + high) / 2
            p = V((0, sign * mid, 0.026))
            shape = BVHTree.FromPolygons([v + p for v in g.verts], g.faces)
            if target.overlap(shape):
                low = mid
            else:
                high = mid
        reach = high + 0.000019
        stick["closed_radius"] = reach
        for f in range(0, 21):
            x = 0.239 * (1 - ease((f - 5) / 8))
            dz = 0.143 * (1 - ease((f - 9) / 6))
            spread = reach + 0.013 * (1 - ease((f - 13) / 4))
            key(stick, f, location=(x, sign * spread, 0.026 + dz))


def steam():
    table()
    basket()
    lid()
    hero = bun((0, 0, table_height), 0, True)
    vapour((0, 0, 0.148), 0.258)
    for obj_ in [o for o in S.objects if o.name.startswith("Vapour")]:
        for f, z in [(1, 0.056), (6, 0.432), (14, 1), (48, 0.96)]:
            key(obj_, f, scale=(1, 1, z))
    sticks(hero)
    for f in range(0, 50):
        t = ease((f - 17) / 27)
        key(
            hero,
            f,
            location=(0.067 * t, 0.0063 * sin(t * pi), table_height + 0.144 * t),
            rotation_euler=(0.0152 * sin(t * pi), -0.093 * t, 0.106 * t),
        )
    for f, name in ((1, "Lift lid"), (12, "Descend"), (17, "Grip"), (44, "Serve")):
        S.timeline_markers.new(name, frame=f)
    focus = obj("Bun focus", None, (0, 0, 0.029), hero)
    for f, z in ((1, 0.135), (5, 0.133), (12, 0.038), (18, 0.029)):
        key(focus, f, location=(0, 0, z))
    camera(
        [
            (1, -0.227, -0.50, 0.535, 0, 0, 0.19),
            (18, -0.192, -0.486, 0.464, 0, 0, 0.154),
            (48, -0.105, -0.495, 0.426, 0.054, 0, 0.284),
        ],
        49,
        focus,
        9,
        "Steam",
    )
