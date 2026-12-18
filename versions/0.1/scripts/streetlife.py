"""Handcarts, well-worn road surfaces, doorstep planters and spring branches."""

from palette import *
from forms import cubic, sweep, hoop, cord
from wharf import hemp
from frontage import glazes

litter = [
    mat("Leaf fall " + str(i), v) for i, v in enumerate(("9f853e", "a29953", "927239", "88713d"))
]
petal = [mat("Petal " + str(i), v) for i, v in enumerate(("f3c5ae", "f6dfc7", "d78f76", "eab49b"))]


def cart(p, angle, kind=0):
    g = Mesh()
    for side in (-1, 1):
        x = side * 0.584
        p0 = V((x, 0, 0.451))
        for r, w, m in [(0.386, 0.051, wood), (0.43, 0.018, bark), (0.306, 0.019, timber)]:
            hoop(g, p0, r, w, m, 40, 8, "X")
        for j in range(14):
            a = j * tau / 14
            g.beam(p0, p0 + V((0, 0.373 * cos(a), 0.373 * sin(a))), 0.033, oak)
        g.tube(p0 - V((0.081, 0, 0)), p0 + V((0.081, 0, 0)), 0.096, timber, n=16)
        g.tube(p0 - V((0.111, 0, 0)), p0 + V((0.111, 0, 0)), 0.054, oak, n=12)
        x *= 0.781
        g.beam((x, -0.749, 0.586), (x, 1.51, 0.632), 0.075, timber)
        g.beam((x, 1.485, 0.631), (x, 1.73, 0.69), 0.058, wood)
        g.box((x, -0.655, 0.271), (0.084, 0.081, 0.554), timber)
        for y in (-0.696, 0.696):
            g.box((x, y, 0.826), (0.067, 0.064, 0.573), wood)
            for z in (0.726, 0.937):
                g.box((0, y, z), (0.977, 0.062, 0.153), oak)
        for z in (0.778, 0.981):
            g.box((x, 0, z), (0.069, 1.41, 0.168), wood)
    for i in range(11):
        g.box((0, (i - 5) * 0.13, 0.638), (0.902, 0.128, 0.063), oak)
    g.tube((-0.659, 0, 0.459), (0.659, 0, 0.459), 0.056, timber, n=12)
    rng = random.Random(kind + 227)
    for j in range(3):
        y = (j - 1) * 0.381
        if kind % 2:
            for s in (-1, 1):
                x = s * 0.188
                g.lathe(
                    (x, y, 0.67),
                    [(0.142, 0), (0.179, 0.228), (0.162, 0.337), (0.093, 0.42), (0.112, 0.469)],
                    glazes[(kind + j + s) % 7],
                    18,
                )
                g.lathe((x, y, 1.097), [(0.123, 0), (0.119, 0.045), (0.08, 0.063)], cloths[2], 16)
        else:
            for j0 in range(3):
                g.ball(
                    (0, y, 0.786 + j0 * 0.188),
                    (0.421, 0.196, 0.135),
                    [cloths[1], cloths[8], cloths[7]][(j + j0) % 3],
                    18,
                    10,
                    r=(rng.uniform(-0.123, 0.099), rng.uniform(-0.123, 0.098), 0),
                )
            for x in (-0.226, 0.226):
                sweep(
                    g,
                    [
                        (x, y - 0.17, 0.652),
                        (x, y - 0.186, 1.127),
                        (x, y - 0.086, 1.266),
                        (x, y, 1.283),
                        (x, y + 0.109, 1.229),
                        (x, y + 0.172, 1.128),
                        (x, y + 0.17, 0.679),
                    ],
                    0.013,
                    hemp,
                )
    g.out("Cart", p, r=(0, 0, angle), bevel=0.004)


def dropped_leaves(g, x, y, z, rng, n, radius):
    for k in range(n):
        a = rng.uniform(0, tau)
        start = V((x + rng.uniform(-radius, radius), y + rng.uniform(-radius, radius), z))
        d = V((cos(a), sin(a), 0)) * rng.uniform(0.039, 0.081)
        h = V((-d.y, d.x, 0)) * 0.31
        # Leaves collect along the curb, outside the worn tracks of the
        # walkers. Keep the tips on the same level as the stem.
        side = 1 if x > 0 else -1
        lo, hi = (2.27, 2.626) if z < 0 else (2.659, 3.852)
        centre = min(hi - abs(d.x), max(lo + abs(d.x), abs(start.x + d.x)))
        start.x = side * centre - d.x
        mid = start + d + V((0, 0, 0.007))
        g.part(
            [start, mid + h, mid + V((0, 0, 0.005)), mid - h, start + d * 2],
            [(0, 1, 2), (0, 2, 3), (3, 2, 4), (2, 1, 4)],
            rng.choice(litter),
        )


def track(g, y0, y1, x, rng, colors):
    n = round((y1 - y0) / 0.226)

    def p(j, r):
        # A worn track is a mark on the earth, flush beneath a planted sole.
        t = j / n
        return (x + r + 0.178 * sin(7 * t + x) + 0.023 * cos(31 * t), mix(y0, y1, t), -0.009952)

    for i in range(n):
        if rng.random() < 0.29:
            continue
        w = rng.uniform(0.013, 0.037)
        g.part(
            [p(i, -w), p(i, w), p(i + 1, w * 0.73), p(i + 1, -w * 0.78)],
            [(0, 1, 2, 3)],
            rng.choice(colors),
        )


def flower_tree(p, scale=1, seed=0):
    """Craggy plum branches with irregular spur clusters and warm white petals."""
    g = Mesh()
    rng = random.Random(106 + seed)
    choose, rand = rng.choice, rng.uniform
    trunk = cubic((0, 0, -0.13), (0.2, 0.14, 1.041), (-0.38, -0.19, 1.433), (0.09, 0.18, 2.768), 10)
    sweep(g, trunk, [0.19 - 0.014 * j for j in range(11)], bark, 10, (0, 1, 0))
    for i in range(9):
        alpha = i * 2.42
        v = V((cos(alpha), sin(alpha), 0))
        origin = trunk[4 + i % 7]
        end = origin + v * rand(1.041, 1.886) + V((0, 0, rand(0.73, 1.46)))
        limb = cubic(
            origin, origin + v * 0.446 + V((0, 0, 0.714)), end - v * 0.46 - V((0, 0, 0.328)), end, 7
        )
        sweep(g, limb, [0.085 - 0.01 * k for k in range(8)], bark, 7)
        for j in range(9):
            start = limb[3 + j % 5]
            a = alpha + rand(-1.32, 1.32)
            tip = start + V((cos(a), sin(a), rand(0.076, 1.2))) * rand(0.29, 0.862)
            stem = cubic(
                start, start + v * 0.112 + V((0, 0, 0.15)), tip - V((0.077, 0.061, 0.24)), tip, 6
            )
            sweep(g, stem, [0.018 - 0.002 * k for k in range(7)], bark, 5)
            for k in range(4):
                a = rand(0, tau)
                twig = stem[2 + k] + V((0.177 * cos(a), 0.177 * sin(a), rand(-0.121, 0.286)))
                g.tube(stem[2 + k], twig, 0.0058, bark, 0.0022, 5)
                for z in range(5):
                    core = stem[2 + k].lerp(twig, 1 - 0.156 * z) + V(
                        (rand(-0.043, 0.043), rand(-0.041, 0.041), rand(-0.031, 0.031))
                    )
                    shade = choose(petal)
                    direction = V((rand(-1, 1), rand(-1, 1), rand(-0.69, 1))).normalized()
                    u = direction.orthogonal().normalized()
                    v2 = direction.cross(u)
                    ring = []
                    for n in range(10):
                        t = n * tau / 10
                        radius = 0.033 if n % 2 else 0.063
                        ring.append(
                            core
                            + (cos(t) * u + sin(t) * v2) * radius
                            + direction * radius * (0.52 if not n % 2 else 0.31)
                        )
                    g.part(
                        [core] + ring,
                        [(0, n + 1, (n + 1) % 10 + 1) for n in range(10)],
                        shade,
                        True,
                    )
                    if not z % 2:
                        g.part(
                            [
                                core,
                                core - u * 0.076 + v2 * 0.033,
                                core - u * 0.125,
                                core - u * 0.056 - v2 * 0.033,
                            ],
                            [(0, 1, 2, 3)],
                            choose(greens),
                        )
    tree = g.out("Grove · flowering plum", p, r=(0, 0, seed * 1.45))
    tree.scale = (scale,) * 3


def district_details():
    g = Mesh()
    rng = random.Random(152)
    tones = [
        grain(mat("Cart track " + str(i), c), 3.5, 0.33)
        for i, c in enumerate(("a4865c", "b08f61", "b8996e"))
    ]
    for s in (-1, 1):
        for y in (-18, 0, 21, 38):
            track(g, y, y + 17, 0.681 * s + 0.27 * sin(y * 0.23), rng, tones)
        for _ in range(67):
            x = rng.uniform(2.711, 3.777) * s
            y = rng.uniform(-22, 52)
            dropped_leaves(g, x, y, 0.026, rng, 3, 0.082)
        for _ in range(16):
            dropped_leaves(
                g, rng.uniform(2.11, 2.474) * s, rng.uniform(-25, 52), -0.0067, rng, 8, 0.169
            )
        for y in (-19, -12, 10.43, 17.0, 25.13, 35.8, 42.51):
            x = s * 4.379
            g.lathe(
                (x, y, 0),
                [(0.244, 0), (0.308, 0.331), (0.335, 0.366), (0.297, 0.453)],
                rng.choice(glazes),
                20,
            )
            for j in range(41):
                a = j * 2.4
                base = V((x + 0.051 * cos(a), y + 0.051 * sin(a), 0.392))
                end = base + V((0.344 * cos(a), 0.344 * sin(a), rng.uniform(0.121, 0.433)))
                mid = base.lerp(end, 0.6) + V((0, 0, 0.26))
                d = V((-sin(a) * 0.043, cos(a) * 0.043, 0))
                g.part([base, mid + d, end, mid - d], [(0, 1, 2, 3)], rng.choice(greens))
    g.out("Road · leaves and planters")
    for i, (x, y, a) in enumerate(
        [
            (-3.71, -17.7, 0.03),
            (-3.563, 6, -0.073),
            (3.47, 21, pi + 0.023),
            (-3.627, 27.19, pi + 0.09),
            (3.51, 33.39, -0.123),
            (-3.69, 47, 0.073),
        ]
    ):
        cart((x, y, 0.023), a, i)
    for i, (x, y, s) in enumerate(
        [(-4.41, -15.48, 1.23), (4.43, 4.96, 1.171), (-4.68, 21.9, 1.253), (4.47, 47.47, 1.39)]
    ):
        flower_tree((x, y, -0.013), s, 8 + i)
