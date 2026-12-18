"""A bridge market with painted parasols, woven fruit trays, buns and a tea stall."""

from palette import *
from forms import hoop, sweep, cubic
from costume import cord, linen
from frontage import glazes
from wharf import hemp

fruit = [
    grain(mat("Orchard " + str(i), c, 0.39), 81, 0.13, bump=0.00036)
    for i, c in enumerate(("dea438", "bcad3c", "953122", "899447"))
]


def umbrella(g, x, y, z, rad, m):
    base = h(x)
    g.tube((x, y, base), (x, y, z + 2.629), 0.041, wood, n=12)
    for zz in (0.06, 0.53):
        g.lathe((x, y, base + zz), [(0.071, 0), (0.071, 0.055), (0.053, 0.089)], timber, 12)
    g.lathe((x, y, z + 2.079), [(0.053, 0), (0.084, 0.067), (0.069, 0.132)], oak)

    def pts(t, r, sag=0):
        return V((x + rad * r * cos(t), y + rad * r * sin(t), z + 2.65 - 0.407 * r**1.45 - sag * r))

    for j in range(24):
        a, b = j * tau / 24, (j + 1) * tau / 24
        levels = [0.018, 0.153, 0.172, 0.397, 0.61, 0.798, 0.815, 0.951, 0.987, 1]
        for i, (r1, r2) in enumerate(zip(levels, levels[1:])):
            mid = 0.5 * (a + b)
            cloth = [m, cord, m, m, m, linen, m, linen, m][i]
            g.part(
                [
                    pts(a, r1),
                    pts(a, r2),
                    pts(mid, r2, 0.023),
                    pts(mid, r1, 0.023),
                    pts(b, r2),
                    pts(b, r1),
                ],
                [(0, 1, 2, 3), (3, 2, 4, 5)],
                cloth,
            )
        sweep(g, [pts(a, r) for r in levels], 0.0097, oak, 5)
        g.tube(pts(a, 1), pts(b, 1), 0.012, hemp)
        if j % 2 == 0:
            g.tube((x, y, z + 2.164), pts(a, 0.58), 0.009, oak, n=6)
        if not j % 3:
            p = pts(a, 1)
            g.tube(p, p - V((0, 0, 0.11)), 0.005, cord, n=6)
            g.ball(p - V((0, 0, 0.112)), (0.022, 0.022, 0.031), gilt, 8, 5)
            g.tube(p - V((0, 0, 0.139)), p - V((0, 0, 0.222)), 0.011, cloths[4], 0.028, 7)
    g.lathe(
        (x, y, z + 2.616),
        [(0.135, 0), (0.127, 0.028), (0.081, 0.059), (0.041, 0.147), (0.025, 0.201)],
        timber,
    )
    g.ball((x, y, z + 2.824), (0.038,) * 3, gilt, 12, 8)


def pear(g, p, r, shade=1, seed=2):
    x, y, z = p
    g.lathe(
        (x, y, z),
        [
            (a * r, b * r)
            for a, b in [
                (0.35, 0),
                (0.77, 0.104),
                (1, 0.567),
                (0.94, 0.948),
                (0.53, 1.406),
                (0.32, 1.594),
                (0.092, 1.612),
            ]
        ],
        fruit[shade],
        16,
    )
    a = 2.39 * seed
    tip = V((x + r * 0.237 * cos(a), y + r * 0.237 * sin(a), z + r * 1.94))
    g.tube((x, y, z + r * 1.503), tip, r * 0.053, timber, r * 0.031, 6)
    if seed % 3:
        d = V((cos(a), sin(a), 0))
        v = V((-d.y, d.x, 0)) * r * 0.18
        start = tip - V((0, 0, r * 0.15))
        center = start + r * (0.41 * d + V((0, 0, 0.173)))
        g.part([start, center + v, start + 0.81 * d * r, center - v], [(0, 1, 2, 3)], greens[0])


def wicker(g, x, y, z):
    for k in range(38):
        a = k * tau / 38
        g.tube(
            (x + 0.207 * cos(a), y + 0.207 * sin(a), z),
            (x + 0.269 * cos(a), y + 0.269 * sin(a), z + 0.171),
            0.0068,
            wood,
            n=5,
        )
    for j in range(7):
        ring = []
        for layer in (0, 0.023):
            a = []
            for k in range(114):
                t = k * tau / 114
                h = 0.024 * j + layer
                r = 0.207 + 0.356 * h + 0.0076 * sin(19 * t + j * pi)
                a.append((x + r * cos(t), y + r * sin(t), z + h))
            ring.append(a)
        g.rings(ring, oak if j % 3 else hemp, False)
    hoop(g, (x, y, z + 0.167), 0.269, 0.018, hemp)
    g.lathe((x, y, z), [(0.207, 0), (0.213, 0.018)], timber, 32)


def stalls():
    for i, (x, s) in enumerate([(-6, -1), (5, -1), (-1.3, 1), (9, 1)]):
        g = Mesh()
        z = h(x)
        umbrella(g, x - 0.524, s * 2.447, z, 1.271, cloths[[2, 5, 1, 0][i]])
        y = s * 1.533
        for a in (-0.81, 0.81):
            for b in (-0.249, 0.249):
                g.box(
                    (x + a, y + b, (z + 0.873 + h(x + a)) / 2),
                    (0.089, 0.095, z + 0.873 - h(x + a)),
                    timber,
                )
                g.box((x + a, y + b, h(x + a) + 0.045), (0.113, 0.119, 0.104), wood)
            g.box((x + a, y, z + 0.692), (0.102, 0.662, 0.068), wood)
        for b in (-0.266, 0.266):
            g.box((x, y + b, z + 0.742), (1.79, 0.085, 0.103), timber)
        g.box((x, y, z + 0.853), (1.924, 0.712, 0.087), wood)
        g.box((x, y, z + 0.91), (1.98, 0.737, 0.041), oak)
        # A small indigo runner bends over the near edge of the stall.
        cloth = cloths[[0, 4, 2, 3][i]]
        g.box((x, y, z + 0.933), (1.882, 0.723, 0.006), cloth)
        for k in range(7):
            u = x + (k - 3) * 0.266
            g.box(
                (u, y - 0.368 * s, z + 0.764), (0.263, 0.017, 0.334 + 0.021 * sin(k * 1.33)), cloth
            )
            for v in (0.64, 0.662):
                g.box((u, y - 0.381 * s, z + v), (0.256, 0.008, 0.011), linen)
        for j in range(3):
            X = x + 0.617 * (j - 1)
            if i in (0, 2):
                wicker(g, X, y, z + 0.937)
                # Two staggered layers and a single crown, with an inner fruit as support.
                g.lathe((X, y, z + 0.957), [(0.206, 0), (0.226, 0.065)], hemp, 28)
                for k in range(15):
                    a = (k * tau / 8 if k < 8 else (k - 9) * tau / 5 + 0.45) + 0.317 * j
                    length = 0.17 if k < 8 else (0.115 if 9 <= k < 14 else 0)
                    p = V(
                        (
                            X + length * cos(a),
                            y + length * sin(a),
                            z + 1.023 + 0.097 * (k >= 9) + 0.061 * (k == 14),
                        )
                    )
                    if j == 1 or (j == 0 and i == 2):
                        pear(g, p, 0.063, 1 if j else 3, k)
                    else:
                        g.ball(p + V((0, 0, 0.046)), (0.065, 0.065, 0.059), fruit[j], 12, 8)
                        g.tube(
                            p + V((0, 0, 0.091)), p + V((0.009, -0.006, 0.131)), 0.004, bark, n=5
                        )
            elif i == 1:
                for k in range(2 + j % 2):
                    level = z + 0.936 + 0.129 * k
                    g.lathe(
                        (X, y, level),
                        [
                            (0.231, 0),
                            (0.248, 0.012),
                            (0.248, 0.127),
                            (0.224, 0.127),
                            (0.222, 0.101),
                        ],
                        oak,
                        40,
                    )
                    for v in (0.019, 0.106):
                        hoop(g, (X, y, level + v), 0.245, 0.008, wood, 40)
                for k in range(7):
                    r = 0.147 if k < 6 else 0
                    xx = X + r * cos(tau * k / 6)
                    yy = y + r * sin(tau * k / 6)
                    g.lathe(
                        (xx, yy, level + 0.098),
                        [
                            (0.045, 0),
                            (0.065, 0.033),
                            (0.059, 0.071),
                            (0.021, 0.096),
                            (0.013, 0.112),
                        ],
                        linen,
                        14,
                    )
            else:
                for k in range(2):
                    g.lathe(
                        (X, y - 0.175 + 0.35 * k, z + 0.935),
                        [
                            (0.071, 0),
                            (0.127, 0.047),
                            (0.147, 0.302),
                            (0.076, 0.416),
                            (0.086, 0.463),
                        ],
                        glazes[(j + k) % 5],
                        24,
                    )
                    g.lathe(
                        (X, y - 0.175 + 0.35 * k, z + 1.392),
                        [(0.092, 0), (0.089, 0.047), (0.033, 0.086)],
                        wood,
                        18,
                    )
        g.out("Market · " + ["fruit", "buns", "pears", "tea"][i])
