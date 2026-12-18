"""Table setting for the toast. A fluted ewer, dishes, pears and chopsticks."""

from macro import *
from ceramics import jade, gold, porcelain, clay
from steamer import bun, bamboo, lacquer, reeds
from orchard import pear
from forms import frame_path

black = mat("Tray · black lacquer", "372826", 0.328)
brown = grain(
    mat("Tray · mulberry lacquer", "813a23", 0.303), 87, 0.226, (1.8, 8.31, 2.47), 0.000125
)
tea_shadow = mat("Spout · shadow", "211d19", 0.764)


def ewer():
    g = Mesh()
    # A small foot, shoulder and fluted body. A shallow gallery receives the lid.
    profile = [
        (0.042, 0),
        (0.044, 0.004),
        (0.0431, 0.009),
        (0.0461, 0.0121),
        (0.055, 0.0169),
        (0.0641, 0.028),
        (0.0711, 0.044),
        (0.0736, 0.0612),
        (0.071, 0.0795),
        (0.0642, 0.0956),
        (0.054, 0.1055),
        (0.0416, 0.1116),
        (0.042, 0.119),
        (0.045, 0.122),
        (0.0447, 0.124),
        (0.04, 0.125),
    ]

    def at(r, z, t):
        u = ease((z - 0.009) / 0.031) * ease((0.114 - z) / 0.03)
        w = r + 0.00196 * u * cos(12 * t)
        return (w * cos(t), w * sin(t), z)

    g.rings(
        [[at(r, z, t) for t in (j * tau / 144 for j in range(144))] for r, z in spline(profile, 5)],
        ceramic,
    )
    for r, z, w, m in [
        (0.044, 0.0041, 0.00091, clay),
        (0.043, 0.0081, 0.00121, jade),
        (0.0418, 0.117, 0.00151, jade),
        (0.045, 0.123, 0.00116, gold),
        (0.05, 0.127, 0.00111, jade),
    ]:
        hoop(g, (0, 0, z), r, w, m, 80, 7)
    for j in range(12):
        angle = tau * (j + 0.5) / 12
        pts = [at(r + 0.00014, z, angle) for r, z in spline(profile[4:11], 5)]
        sweep(g, pts, 0.00072, jade, 7)
    prof = [
        (0.041, 0.124),
        (0.046, 0.1241),
        (0.05, 0.126),
        (0.0496, 0.128),
        (0.044, 0.13),
        (0.034, 0.138),
        (0.021, 0.142),
        (0.01, 0.143),
        (0.007, 0.146),
        (0.008, 0.149),
        (0.0131, 0.155),
        (0.0125, 0.162),
        (0.007, 0.168),
        (0.0012, 0.169),
    ]
    g.lathe((0, 0, 0), list(spline(prof, 4)), ceramic, 88)
    hoop(g, (0, 0, 0.145), 0.0091, 0.00171, gold, 56)
    hoop(g, (0, 0, 0.137), 0.0359, 0.000803, jade, 72)
    # The spout curves twice and terminates in a rolled, hollow mouth.
    path = list(
        spline(
            [
                (-0.043, 0, 0.043, 0.024),
                (-0.077, 0, 0.054, 0.0217),
                (-0.098, 0, 0.073, 0.0179),
                (-0.11, 0, 0.099, 0.0142),
                (-0.122, 0, 0.118, 0.0116),
                (-0.137, 0, 0.129, 0.0118),
                (-0.146, 0, 0.134, 0.0131),
            ],
            6,
        )
    )
    frames = frame_path([pt[:3] for pt in path], (0, 1, 0))

    def ring(i, off, r):
        p, u, v = frames[i]
        return [
            p + u.cross(v) * off + (u * cos(a) + v * sin(a)) * r
            for a in [j * tau / 48 for j in range(48)]
        ]

    g.rings([ring(i, 0, pt[3]) for i, pt in enumerate(path)], ceramic, False)
    g.rings(
        [
            ring(-1, h, r)
            for h, r in [
                (0, 0.0131),
                (0.00095, 0.0132),
                (0.0016, 0.0116),
                (0.0015, 0.00967),
                (0, 0.00941),
            ]
        ],
        gold,
        False,
    )
    g.rings([ring(i, 0, path[i][3] - 0.00369) for i in range(-1, -12, -1)], jade, False)
    g.rings([ring(-11, 0, 0.0091), ring(-12, 0, 0.0091)], tea_shadow)
    # Rattan-wrapped ceramic handle. The binding follows a continuous helix.
    curve = list(
        spline(
            [
                (0.045, 0, 0.103),
                (0.077, 0, 0.118),
                (0.104, 0, 0.114),
                (0.12, 0, 0.099),
                (0.122, 0, 0.074),
                (0.111, 0, 0.049),
                (0.082, 0, 0.033),
                (0.053, 0, 0.029),
            ],
            28,
        )
    )
    sweep(
        g,
        curve,
        [0.00717 + 0.00516 * abs(i * 2 / (len(curve) - 1) - 1) ** 3 for i in range(len(curve))],
        ceramic,
        24,
    )
    frames = frame_path(curve, (0, 1, 0))
    pts = []
    for k in range(18 * 28 + 1):
        t = k / (18 * 28)
        i = 38 + t * (len(curve) - 83)
        u, v, w = frames[int(i)]
        p, q, r = frames[int(i) + 1]
        a = t * tau * 28
        d = 0.0079 + 0.00481 * abs(i * 2 / (len(curve) - 1) - 1) ** 3
        pts.append(u.lerp(p, i % 1) + d * (cos(a) * v.lerp(q, i % 1) + sin(a) * w.lerp(r, i % 1)))
    sweep(g, pts, 0.00163, reeds[1], 7)
    return g.out("Pot", (-0.134, -0.193, 0.00355), r=(0, 0, 0.462))


def platter(x, y, r, food=True):
    g = Mesh()
    material = porcelain if food else brown
    rim = jade if food else black
    outer = [
        (0.47, 0),
        (0.495, 0.0022),
        (0.491, 0.0052),
        (0.541, 0.0068),
        (0.73, 0.0084),
        (0.861, 0.0137),
        (0.968, 0.0214),
        (1, 0.0256),
        (0.997, 0.0278),
        (0.97, 0.0291),
        (0.93, 0.0271),
        (0.804, 0.017),
        (0.687, 0.014),
        (0.582, 0.0137),
        (0.01, 0.0137),
    ]
    h = 1 if food else 0.741
    g.lathe((0, 0, 0), [(r * w, z * h) for w, z in outer], material, 96)
    for w, z, d, m in [
        (0.956, 0.028, 0.00197, rim),
        (0.999, 0.0266, 0.00092, gold),
        (0.829, 0.019, 0.00116, rim),
        (0.707, 0.01471, 0.00076, gold),
        (0.675, 0.01399, 0.00071, rim),
    ]:
        hoop(g, (0, 0, z * h), r * w, d, m, 96)
    return g.out("Serving dish" if food else "Tea tray", (x, y, 0))


def sticks(s):
    g = Mesh()
    x = s * 0.251
    y = 0.114
    for i in (-1, 1):
        path = [
            (x + s * (k - 0.5) * 0.213, y + 0.011 * i, 0.0177 - 0.0161 * (k - 0.28))
            for k in [0, 0.688, 0.698, 0.992, 1]
        ]
        sweep(g, path[:2], [0.0034, 0.00491], bamboo, 16)
        sweep(g, path[1:], [0.00494, 0.00521, 0.00586, 0.00519], lacquer, 18)
        for j in (0.679, 0.719, 0.741, 0.953):
            p = V(path[0]).lerp(V(path[-1]), j)
            g.tube(p, p + V((s * 0.00192, 0, -0.00014)), 0.00599, gold, n=16, smooth=True)
    g.ball((x - 0.047 * s, y, 0.00675), (0.016, 0.033, 0.00675), ceramic, 31, 16)
    for k in (-1, 1):
        g.ball((x - 0.047 * s, y + 0.026 * k, 0.011), (0.011, 0.0069, 0.008), jade, 19, 11)
    g.out("Chopsticks")
    g = Mesh()
    g.lathe(
        (0, 0, 0),
        [
            (0.035, 0),
            (0.036, 0.003),
            (0.052, 0.006),
            (0.062, 0.012),
            (0.063, 0.0141),
            (0.061, 0.016),
            (0.058, 0.0153),
            (0.049, 0.009),
            (0.026, 0.0061),
            (0.023, 0.005),
            (0.002, 0.005),
        ],
        ceramic,
        72,
    )
    for r, z, w, m in [
        (0.0625, 0.0144, 0.00064, gold),
        (0.047, 0.0087, 0.00054, jade),
        (0.0234, 0.0055, 0.00061, jade),
    ]:
        hoop(g, (0, 0, z), r, w, m, 76)
    g.out("Tea tray · saucer", (s * 0.345, -0.127, 0))


def tea_service():
    for s in (-1, 1):
        sticks(s)
    matting((-0.134, -0.193, 0.00049), 0.097)
    ewer()
    platter(0, 0.124, 0.1261)
    for j in range(3):
        a = 0.284 + j * tau / 3
        o = bun((0.0499 * cos(a), 0.124 + 0.0499 * sin(a), 0.01373), j + 4)
        o.scale = (0.927, 0.927, 0.973)
        o.rotation_euler.z = a
    platter(0.14, -0.183, 0.117, False)
    for j, r in enumerate((0.0406, 0.0352, 0.0327)):
        a = 0.644 + j * tau / 3
        pear(
            (0.14 + 0.047 * cos(a), -0.183 + 0.047 * sin(a), 0.01017),
            r,
            seed=13 + j,
            angle=0.771 - j,
            with_leaf=j != 1,
        )
