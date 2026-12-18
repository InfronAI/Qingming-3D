"""Small trades on the slopes. Compare S03 umbrella repairs, reed screens,
pottery, bird-topped markers and the crossed feet of portable counters.
"""

from paint import *
from town import crock, VATS, JADE, SLIP, GOLD, text
from junk import coil
from kinetic import shape_sequence

rnd = Random(312086)
OIL = family(
    "Oiled paper",
    "dfb671 d29b62 c07849 a85132 e4c78c 869981",
    lambda k, c: texture(mat(k, c, 0.59), freq=5, contrast=0.155, bump=0.0007),
)
KILN = family("Bowl", "8cae9c d4c7a7 62796e aabeb3 e8d9b1", lambda k, c: mat(k, c, 0.239))
FRUIT = family("Produce", "afb454 d3a245 9aab56 a5542b bf6134 798443")
FOOD = mat("Bread", "e6d4ad")
WEAVE = texture(mat("Split reed", "b79a63"), stretch=(1, 1, 3), freq=19, bump=0.002, contrast=0.47)
PURPLE = mat("Aubergine", "503146")


def pole(x, y):
    z = deck(x) - 0.135
    g = Mesh()
    h = 5.203
    g.tube((0, 0, 0), (0, 0, h), 0.115, PINE, 0.057, 10)
    for at in (0, 0.16, 0.401, 0.811, h - 1.61, h - 1.435, h - 0.807, h - 0.661, h - 0.12):
        r = 0.118 - 0.059 * at / h
        g.tube((0, 0, at), (0, 0, at + 0.082), r + 0.011, CARMINE, n=10)
        g.hoop((0, 0, at + 0.046), (0, 0, 1), r + 0.016, 0.013, HEART, 12, 5)
    for j in (-1, 1):
        a, b = (
            V((-0.794, j * 0.08, h - 1.587 - 0.371 * j)),
            V((0.794, j * 0.08, h - 1.587 + 0.371 * j)),
        )
        g.slab(a, b, 0.061, 0.183, FLAX[3])
        for t in (0.013, 0.977):
            g.slab(mix(a, b, t), mix(a, b, t + 0.021), 0.078, 0.188, HEART)
    g.lathe(
        (0, 0, h),
        [(0.087, -0.06), (0.183, -0.027), (0.196, 0), (0.17, 0.032), (0.036, 0.048)],
        HEART,
        12,
    )
    # Stylized pale bird with dark primaries and a long bill.
    bird = Mesh()
    for s in (-1, 1):
        bird.cord(
            [(-0.039, s * 0.065, 0.319), (0.005, s * 0.063, 0.19), (-0.047, s * 0.055, 0.032)],
            [0.026, 0.021, 0.017],
            IRON,
            7,
        )
        bird.tube((-0.049, s * 0.055, 0.038), (0.07, s * 0.055, 0.038), 0.014, IRON, 0.008, n=6)
    bird.ball((-0.037, 0, 0.376), (0.276, 0.102, 0.113), PAPER, 14, 8, (0, -0.116, 0))
    bird.cord(
        [
            (0.066, 0, 0.414),
            (0.166, 0, 0.433),
            (0.215, 0, 0.524),
            (0.203, 0, 0.603),
            (0.254, 0, 0.648),
        ],
        [0.081, 0.059, 0.04, 0.034, 0.042],
        PAPER,
        8,
    )
    bird.ball((0.275, 0, 0.65), (0.066, 0.048, 0.051), PAPER, 12, 6)
    bird.ball((0.251, 0, 0.686), (0.044, 0.032, 0.021), VERMILION, 10, 6)
    bird.tube((0.306, 0, 0.648), (0.541, 0, 0.658), 0.024, BRONZE, 0.004, n=8)
    for s in (-1, 1):
        bird.ball((0.284, 0.046 * s, 0.657), (0.008, 0.007, 0.009), INK, 8, 5)
        bird.ball(
            (-0.12, 0.067 * s, 0.409), (0.245, 0.064, 0.065), PAPER, 10, 5, (0.1 * s, -0.128, 0)
        )
        for j in range(4):
            bird.tube(
                (-0.142, 0.082 * s, 0.428),
                (-0.447 + 0.021 * j, (0.086 + j * 0.019) * s, 0.38 - j * 0.024),
                0.039,
                INK,
                0.006,
                n=6,
            )
    marker = g.out("华表 · crossed marker", (x, y, z))
    bird.out("木鸟 · waterbird", (0, 0, h), marker)
    return marker


def parasol(p, r=1.239, h=2.762, col=0, n=28, tilt=0.038):
    """A woven bamboo hub, tension rods and a scalloped oiled-paper edge."""
    g = Mesh()
    g.tube((0, 0, -h), (0, 0, 0.164), 0.035, BAMBOO, 0.028, 10)
    g.lathe(
        (0, 0, 0.031),
        [
            (0.086, -0.041),
            (0.08, 0.023),
            (0.064, 0.063),
            (0.047, 0.078),
            (0.048, 0.149),
            (0.028, 0.179),
        ],
        HEART,
        12,
    )
    g.lathe(
        (0, 0, -0.656),
        [(0.042, -0.129), (0.064, -0.104), (0.078, -0.048), (0.076, 0), (0.055, 0.041)],
        FLAX[0],
        12,
    )
    for z in (-0.681, -0.736, 0.11):
        g.hoop((0, 0, z), (0, 0, 1), 0.056 if z > 0 else 0.078, 0.011, BRASS, 14)

    def cover(a, q, u=0):
        d = q * r
        return V(
            (d * cos(a), d * sin(a), -0.421 * r * (0.53 * q + 0.47 * q * q) - 0.019 * q * q * u)
        )

    for j in range(n):
        a = j * tau / n
        tip = cover(a, 1)
        # Split gores keep a sharp fold at each rib.
        for u, v, m in (
            (0.041, 0.857, OIL[col]),
            (0.857, 0.886, HEART),
            (0.886, 0.919, PAPER),
            (0.919, 0.995, OIL[col]),
            (0.995, 1.007, FLAX[0]),
        ):
            g.shell(
                [
                    [cover(a + t * tau / n, q, sin(t * pi)) for t in (0, 0.5, 1)]
                    for q in points(u, v, 5 if u < 0.2 else 1)
                ],
                m,
                True,
                True,
            )
        path = [cover(a, q) - V((0, 0, 0.006)) for q in points(0.041, 1.022, 9)]
        g.cord(path, 0.0097, BAMBOO, 5)
        g.tube(
            (0.065 * cos(a), 0.065 * sin(a), -0.666),
            cover(a, 0.646) - V((0, 0, 0.009)),
            0.0081,
            PALE,
            n=5,
        )
        g.ball(path[-1], (0.015, 0.015, 0.018), HEART, 7, 4)
    a = g.out(
        "油纸大伞 · bamboo ribs",
        (p[0], p[1], p[2] + h),
        r=(tilt, -0.044 if col % 2 else 0.028, rnd.uniform(0, 3)),
    )
    # Rope-secured ballast on the sloping deck.
    b = Mesh()
    b.lathe(
        (0, 0, -h),
        [(0.184, -0.083), (0.179, 0.05), (0.138, 0.131), (0.05, 0.168)],
        STONE[col % 6],
        10,
        False,
    )
    for dz in (0.152, 0.183, 0.222):
        b.hoop((0, 0, -h + dz), (0, 0, 1), 0.045, 0.013, LINE, 12, 5)
    b.out("伞墩", parent=a)
    return a


def awning(x, y, w=1.279, d=1.06, h=2.363):
    g = Mesh()

    def row(t, q):
        # A slightly sagging mat follows the grade, held by crossed bamboo members.
        return V(
            (
                x + w * t,
                y + d * q,
                deck(x)
                + h
                + 0.6 * (deck(x + t * w) - deck(x))
                + 0.122 * q
                - 0.123 * q * q
                - 0.058 * (1 - t * t),
            )
        )

    for i in (-1, 1):
        for j in (-1, 1):
            a = row(i * 0.92, j * 0.877)
            z = deck(a.x)
            g.tube(
                (a.x + i * 0.044, a.y - j * 0.011, z - 0.028),
                a + V((0, 0, 0.168)),
                0.037,
                BAMBOO,
                0.031,
                n=9,
            )
            b = row(i * 0.52, j * 0.875)
            g.tube(a - V((0, 0, 0.538)), b - V((0, 0, 0.052)), 0.023, BAMBOO, n=7)
            for dz in (-0.139, 0.044):
                for k in range(3):
                    g.hoop(a + V((0, 0, dz + k * 0.022)), (0, 0, 1), 0.039, 0.011, LINE, 10, 5)

    def cordway(u, v, r, m, lift=0):
        g.cord([row(*mix(V(u), V(v), k)) + V((0, 0, lift)) for k in points(0, 1, 8)], r, m, 6)

    for q in (-0.916, 0, 0.925):
        cordway((-1.09, q), (1.09, q), 0.041, BAMBOO, -0.086)
    for j in (-0.924, -0.466, 0, 0.466, 0.924):
        cordway((j, -1.139), (j, 1.123), 0.031, PALE, -0.06)
    g.shell(
        [[row(t, q) - V((0, 0, 0.012)) for q in points(-1, 1, 9)] for t in points(-1, 1, 9)],
        WEAVE,
        True,
        True,
    )
    for t in points(-1, 1, 72):
        cordway(
            (t, -1 - rnd.uniform(0, 0.046)),
            (t, 1 + rnd.uniform(0.006, 0.061)),
            0.019,
            rnd.choice(STRAW),
        )
    for v in points(-0.967, 0.967, 9):
        cordway((-1, v), (1, v), 0.012, LINE, 0.019)
    for j in (-1, 1):
        cordway((-1, -j), (1, j), 0.021, HEART, 0.048)
        cordway((-0.942 * j, -1.078), (-0.942 * j, 1.081), 0.028, BAMBOO, 0.041)
        cordway((-1.088, -0.883 * j), (1.086, -0.883 * j), 0.027, BAMBOO, 0.057)
    g.out("篾棚 · crossed bamboo")


def basket(g, p, r=0.234, h=0.257, kind=-1, fine=True, handle=0):
    n = 24 if fine else 12
    x, y, z = p

    def rad(q):
        return r * (0.763 + 0.307 * q - 0.088 * q * q)

    g.lathe(
        p,
        [(rad(u), u * h) for u in (0, 0.11, 0.49, 0.848, 0.965, 1)]
        + [(r * 0.889, h * 0.965), (r * 0.813, h * 0.637), (r * 0.667, h * 0.062)],
        WEAVE,
        n,
    )
    for q in (0.07, 0.296, 0.562, 0.86, 0.988) if fine else (0.051, 0.93):
        g.hoop(
            (x, y, z + q * h),
            (0, 0, 1),
            rad(q),
            0.012 if q > 0.90 else 0.0065,
            STRAW[1] if q > 0.9 else STRAW[2],
            n,
            5,
        )
    for i in range(22 if fine else 10):
        t = tau * i / (22 if fine else 10)
        g.cord(
            [(x + rad(u) * cos(t), y + rad(u) * sin(t), z + h * u) for u in (0, 0.421, 0.751, 1.01)],
            0.0064,
            BAMBOO,
            n=4,
        )
    if handle:
        g.cord(
            [(x + r * 0.983 * cos(a), y, z + h + 0.787 * r * sin(a)) for a in points(0, pi, 17)],
            0.012,
            BAMBOO,
        )
    if kind < 0:
        return
    for k, rr in enumerate((0.673, 0.392, 0.069)):
        count = (11, 6, 1)[k]
        for i in range(count):
            a = (i + 0.649 * k) * tau / count
            b = r * rnd.uniform(0.178, 0.229)
            center = V(
                (
                    x + rr * r * cos(a),
                    y + rr * r * sin(a),
                    z + h + r * (0.252 * k + rnd.uniform(-0.092, 0.04)),
                )
            )
            m = FRUIT[(kind + (i % 3 == 0)) % len(FRUIT)] if kind < 6 else FOOD
            if kind == 8:
                tip = center + V((b * 0.36, b * 1.15, b * 0.1))
                g.ball(tip, (b, b * 0.97, b * 0.83), PURPLE, 8, 5)
                g.cord(
                    [tip, center, center + V((-0.026, -0.04, 0.06))],
                    [b, b * 0.823, b * 0.52],
                    PURPLE,
                    7,
                )
                g.ball(
                    center + V((-0.026, -0.04, 0.063)),
                    (b * 0.57, b * 0.57, b * 0.38),
                    FRUIT[5],
                    7,
                    4,
                )
            else:
                g.ball(center, (b, b, b * rnd.uniform(0.85, 1.3)), m, 9, 6)
                if fine and kind < 6:
                    g.tube(
                        center + V((0, 0, b * 0.801)),
                        center + V((b * 0.121, -b * 0.19, b * 1.29)),
                        0.0034,
                        HEART,
                        n=5,
                    )
                    if i % 3 == 0:
                        g.ball(
                            center + V((0, b * 0.328, b * 1.039)),
                            (0.01, 0.021, 0.004),
                            FRUIT[5],
                            7,
                            4,
                            (0.247, 0, 0.547),
                        )


def bowl(g, p, r, h, m, n=18):
    g.lathe(
        p,
        [
            (r * u, h * q)
            for u, q in (
                (0.428, 0),
                (0.424, 0.131),
                (0.626, 0.198),
                (0.87, 0.626),
                (1, 0.963),
                (0.991, 1),
                (0.932, 0.993),
                (0.809, 0.637),
                (0.572, 0.338),
                (0.367, 0.298),
                (0.046, 0.258),
            )
        ],
        m,
        n,
    )
    x, y, z = p
    g.hoop((x, y, z + h * 0.967), (0, 0, 1), 0.985 * r, 0.0046, PAPER, n, 4)


def chest(g, p, w, d, h, m=STRAW[0]):
    x, y, z = p
    g.box((x, y, z + h * 0.5), (w, d, h), m)
    for s in (-1, 1):
        for q in (0, h):
            g.box((x, y + d * s * 0.494, z + q), (w + 0.04, 0.029, 0.031), HEART)
            g.box((x + w * s * 0.494, y, z + q), (0.03, d + 0.01, 0.031), HEART)
        for t in (-1, 1):
            g.box((x + s * (w / 2 - 0.053), y + t * d / 2, z + h / 2), (0.027, 0.024, h), BAMBOO)
        g.box((x + s * (w / 2 - 0.053), y, z + h), (0.027, d, 0.026), BAMBOO)
    g.box((x, y - d / 2, z + h), (0.08, 0.019, 0.069), BRONZE)


def wares(g, x, y, z, trade, face):
    def p(a, b=0, v=0):
        return (x + a, y + b * face, z + v)

    if trade == 0:
        for i in (-1, 0, 1):
            basket(g, p(0.531 * i), 0.239, 0.166, kind=(3, 0, 1)[i])
    elif trade == 1:
        for j, k in enumerate((4, 2, 1, 3)):
            xx = (j - 1.5) * 0.396
            for v in range(k):
                bowl(g, p(xx, 0.12, v * 0.036), 0.166, 0.094, KILN[j])
            for l in range(2):
                bowl(g, p(xx - 0.063 + l * 0.171, -0.136), 0.084, 0.055, KILN[1])
    elif trade == 2:
        for k, c in enumerate((0, 1, 2, 0)):
            x0 = (k - 1.51) * 0.391
            crock(g, p(x0, -0.086), 0.161, 0.385 - 0.044 * c, VATS[(k + 1) % 6], c == 0)
            for j in range(2):
                crock(
                    g,
                    p(x0 + (j - 0.5) * 0.168, 0.158),
                    0.073,
                    0.153,
                    KILN[(k * 2 + j) % 5],
                    False,
                    12,
                )
    elif trade == 3:
        for i in (-1, 0, 1):
            for k in range(3 - abs(i)):
                a, b, c = p(i * 0.521, 0, k * 0.061 + 0.014)
                coil(
                    g,
                    (a, b, c),
                    r=0.237,
                    n=5,
                    w=0.018,
                    color=HEMP if i else LINE,
                    tilt=(0, 0, i * 1.08),
                )
    elif trade == 4:
        # Round fans. Sticks, paper faces and contrasting rims.
        for i in range(-3, 4):
            a, b, c = p(i * 0.221, 0.038, 0.017 * (i + 4))
            g.tube((a, b - 0.29, c), (a, b + 0.121, c), 0.011, BAMBOO, n=7)
            g.tube((a, b + 0.094, c), (a, b + 0.094, c + 0.012), 0.167, DYE[(i * 3 + 12) % 14], n=22)
            g.hoop((a, b + 0.094, c + 0.006), (0, 0, 1), 0.166, 0.007, HEART, 22, 5)
            g.ball((a, b + 0.125, c + 0.014), (0.053, 0.044, 0.002), GOLD, 8, 5)
    elif trade == 5:
        for j in range(2):
            x0 = (j - 0.5) * 0.826
            for k in range(5 - j):
                a, b, c = p(x0, 0, 0.073 + k * 0.138)
                g.tube((a - 0.39, b, c), (a + 0.39, b, c), 0.073, DYE[(k * 3 + 2 * j) % 14], n=12)
                for s in (-1, 1):
                    g.tube((a + s * 0.392, b, c), (a + s * 0.435, b, c), 0.019, HEART, n=9)
                    g.hoop((a + 0.208 * s, b, c), (1, 0, 0), 0.074, 0.008, PAPER, 12, 5)
    elif trade == 6:
        for i in (-1, 1):
            a, b, c = p(0.405 * i)
            basket(g, (a, b, c), 0.286, 0.161, kind=7 if i > 0 else 8)
    elif trade == 7:
        for i in range(2):
            chest(g, p((i - 0.5) * 0.806), 0.701, 0.431, 0.243, FLAX[i])
        bowl(g, p(0.512, 0.11, 0.251), 0.119, 0.065, JADE)
        crock(g, p(0.274, -0.066, 0.251), 0.082, 0.185, SLIP)
    else:
        raise ValueError(trade)


# Absolute x on a bank, y sign, roof kind (0 table / 1 umbrella / 2 thatch),
# commodity, umbrella palette. The central span stays open for the accident.
STANDS = [
    (-9.495, 1, 1, 1, 0),
    (-12.417, 1, 2, 6, 1),
    (-15.66, 1, 1, 0, 5),
    (-19.122, 1, 0, 3, 0),
    (-22.07, 1, 2, 4, 2),
    (-10.068, -1, 0, 4, 3),
    (-12.861, -1, 1, 3, 1),
    (-15.77, -1, 2, 2, 2),
    (-19.505, -1, 1, 1, 3),
    (-23.054, -1, 0, 6, 2),
    (9.851, -1, 1, 6, 0),
    (12.62, -1, 2, 5, 1),
    (15.583, -1, 1, 1, 3),
    (18.48, -1, 0, 0, 5),
    (22.181, -1, 2, 4, 2),
    (9.419, 1, 0, 1, 3),
    (11.865, 1, 1, 2, 5),
    (14.938, 1, 2, 3, 2),
    (18.387, 1, 1, 0, 2),
    (21.67, 1, 0, 5, 2),
]


def stand(i, x, s, roof, trade, col):
    y = s * (2.905 + 0.086 * sin(i * 1.85) + 0.65 * smooth(abs(x), 15, 19))
    z = deck(x) + 0.822
    if roof == 1:
        shift = 0.486 if i % 2 else -0.535
        parasol(
            (x + shift, y + 0.601 * s, deck(x + shift)),
            1.16 + 0.079 * sin(i * 2),
            2.883 + 0.128 * cos(i),
            col,
            28 if i < 10 else 24,
        )
    if roof == 2:
        awning(x, y + 0.313 * s)
    g = Mesh()
    for k in (-1, 1):
        u = x + k * 0.641
        for q in (-1, 1):
            v = y + 0.312 * q
            g.beam((u, v, deck(u) - 0.017), (u, y - 0.272 * q, z - 0.066), 0.048, BAMBOO)
        g.tube(
            (u - 0.054, y, (deck(u) + z) / 2), (u + 0.056, y, (deck(u) + z) / 2), 0.034, IRON, n=7
        )
        g.box((u, y, z - 0.094), (0.062, 0.71, 0.084), HEART)
        g.box((x, y - 0.276 * k, z - 0.086), (1.651, 0.074, 0.092), FLAX[0])
    for j in (-1, 0, 1):
        g.box((x, y + j * 0.222, z - 0.033), (1.814, 0.218, 0.066), FLAX[(j + i) % 4])
    if trade != 3:
        m = DYE[(i * 2 + 4) % 14]
        for k in (0, 0.076, 0.101):
            g.box(
                (x, y - 0.309 * s, z - 0.123 + k),
                (1.645, 0.061, 0.205 if not k else 0.013),
                m if not k else PAPER,
            )
        for k in range(-9, 10):
            u = x + 0.082 * k
            g.tube(
                (u, y - 0.309 * s, z - 0.212),
                (u, y - 0.31 * s, z - 0.276 - 0.02 * sin(k)),
                0.012,
                m,
                0.018,
                n=5,
            )
    wares(g, x, y, z, trade, -s)
    g.out(f"桥摊 {i + 1:02} · portable stand")
    return x, y, s


def market():
    section("52  表木与伞棚   •   Bridge fair")
    for s in (-1, 1):
        for j in (-1, 1):
            pole(9.067 * s, 4.39 * j)
    return [stand(i, *d) for i, d in enumerate(STANDS)]
