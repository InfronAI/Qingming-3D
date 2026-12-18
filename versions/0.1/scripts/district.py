from palette import *
import architecture as arch, greenery, river, people, props
from camera import camera, sky
from random import uniform as U, choice


def creek():
    sky()
    import marsh

    surface = river.water()
    reed_rng = random.Random(1001)
    for i in range(2):
        marsh.duck(surface, i)
    g = Mesh()
    g.box((0, 57.34, 0.2), (54, 26, 1.86), earth)
    g.box((1, 51, 1.17), (11.5, 10, 0.24), brick)
    for i in range(4):
        for j in range(-6, 7):
            g.box(
                (j * 1.31 + 0.65 * (i % 2), 44.27, i * 0.29 + 0.12),
                (1.3, 0.36, 0.274),
                wet if not i else brick,
            )
    for j in range(4):
        g.box((0.45, 43.91 - j * 0.39, 0.421 - 0.14 * j), (3.62, 0.447, 1.35 - 0.27 * j), brick)
    for k in (-1, 1):
        greenery.willow((k * 4.86, 46.21, 1.127), 1.11, k * 2.85)
        arch.house((k * 10.28, 49.9, 1.13), 0, 2, False)

    def deck(x):
        return 1.13 + 1.34 * (1 - (x / 6.5) ** 2)

    from wharf import hemp
    from forms import hoop

    for side in (-1, 1):
        g.box((side * 18, 7, 0), (24, 93, 2.26), earth)
        for i in range(-25, 42):
            x = side * U(5.67, 6.33)
            g.ball(
                (x, i, 0.16),
                (U(0.6, 0.88), U(0.66, 1.16), U(0.46, 1.14)),
                choice([wet, brick]),
                8,
                6,
                smooth=False,
            )
            for _ in range(2):
                marsh.reed_patch(
                    g,
                    x - side * reed_rng.uniform(0.77, 1.11),
                    i + reed_rng.uniform(-0.38, 0.38),
                    reed_rng,
                )
        for i, y in enumerate([-15, -4, 6, 17, 32]):
            if side == 1 or i % 2:
                arch.house((side * 12, y, 1.13), -side * pi / 2, 1, i < 3, i + 1)
            # Keep the roots off the abutments, and leave the full width of
            # the small bridge clear of the drooping side branches.
            bank_y = (3.83 if side < 0 else 4.66) if i == 1 else y + 3.85
            greenery.willow((side * 6.6, bank_y, 1.11), U(0.79, 1.25), i + side, i % 2)
        for y in range(-10, 45, 9):
            arch.house((side * 22, y, 1.13), -side * pi / 2, 2, False)
        for x in (-4.4, -2.2, 2.2, 4.4):
            y = side * 1.06
            g.tube((x, y, -0.28), (x, y, deck(x) - 0.08), 0.19, timber, n=14)
            g.box((x, 0, deck(x) - 0.293), (0.326, 2.884, 0.228), timber)
            g.box((x, side * 1.45, deck(x) - 0.292), (0.262, 0.043, 0.171), oak)
            for v in (-0.06, 0, 0.06):
                hoop(g, (x, y, deck(x) - 0.57 + v), 0.193, 0.032, hemp, n=16)
            for v in (-0.065, 0.065):
                g.tube(
                    (x + v, side * 1.45, deck(x) - 0.29),
                    (x + v, side * 1.49, deck(x) - 0.29),
                    0.026,
                    bark,
                    n=8,
                )
            g.beam((x, y, 0.44), (x * 0.63, y, deck(0.63 * x) - 0.128), 0.168, wood)

    for j in range(52):
        x = -6.5 + 0.25 * j
        z = deck(x)
        g.beam(
            (x, 0, z - 0.07),
            (x + 0.248, 0, deck(x + 0.248) - 0.07),
            2.58,
            choice([wood, timber, oak]),
            0.14,
        )
        for side in (-1, 1):
            y = 1.19 * side
            if j % 4 == 0:
                g.box((x, y, z + 0.368), (0.122, 0.122, 1.073), timber)
                g.lathe(
                    (x, y, z + 0.876),
                    [(0.099, 0), (0.099, 0.043), (0.067, 0.078), (0.036, 0.127)],
                    oak,
                    8,
                )
                for v in (0.14, 0.67):
                    g.box((x, y, z + v), (0.14, 0.14, 0.037), wood)
            for off in [-0.19, 0.104, 0.76]:
                g.beam(
                    (x, y, z + off),
                    (x + 0.25, y, deck(x + 0.25) + off),
                    0.12,
                    wood,
                    0.13 if off > 0 else 0.21,
                )
    g.out("Village bridge", bevel=0.009)
    for j, x in enumerate([-5.9, -2, 0.42]):
        people.person(j + 1, (x, 0.27), 0, 0.76, lambda a, b: deck(a))
    for i, x in enumerate([-7, 7]):
        people.person(i + 4, (x, -5.71), pi if x > 0 else 0, ground=lambda a, b: 1.13)
    from streetlife import flower_tree

    flower_tree((-6.92, -6.53, 1.134), 0.94, 15)
    flower_tree((7.12, 3.19, 1.134), 1.25, 18)
    boat = river.boat(1, -2.95, -9.31)
    boat.scale = (0.78,) * 3
    from water import trailing_ripples

    trailing_ripples([boat])
    people.crew(6, boat)
    import ripples

    ripples.bake()
    arch.pagoda((2, 51, 1.29))
    greenery.hills()
    greenery.swifts()
    camera(
        [
            (1, 2.78, -20, 1.37, -1.56, -3, 2.16),
            (60, 1.58, -15.2, 1.77, -1.1, -1, 2.11),
            (120, 0.55, -10, 2.8, 0, 1, 2.54),
        ],
        29,
        name="Spring",
    )


def gatehouse():
    g = Mesh()
    stonework = [
        grain(mat("Sandstone " + str(i), color, 0.78), 2.17, 0.274, bump=0.023)
        for i, color in enumerate(["a99c8a", "a39583", "9d917d", "8d836f", "8c8779"])
    ]
    for s in (-1, 1):
        g.box((s * 18.55, 0, 3.45), (30, 5.6, 6.9), brick)
        for i in range(21):
            x = s * (3.91 + i * 1.42)
            g.box((x, 0, 7.29), (0.96, 5.67, 0.86), brick)
        g.box((s * 3.58, 0, 2.61), (0.32, 6.06, 5.22), timber)
        for i in range(16):
            for j in range(11):
                g.box(
                    (s * (4.16 + j * 1.32 + 0.65 * (i % 2)), -2.805, (i + 0.5) * 0.41),
                    (1.308, 0.045, 0.398),
                    random.choice(stonework[1:] if i < 3 else stonework[:4]),
                )
        for z in [0.34, 5.9, 6.81]:
            g.box((s * 18.3, 0, z), (29.65, 6.02, 0.28), timber if z > 5 else wet)
        for y in (-2.38, 1.94):
            g.tube((s * 3.1, y, 0), (s * 3.1, y, 5.25), 0.24, red)
        g.box((s * 2.91, -3.11, 5.443), (0.167, 0.593, 0.128), wood)
        g.box((s * 2.91, -3.404, 5.443), (0.125, 0.035, 0.091), gilt)
        arch.lantern(g, s * 2.91, -3.16, 4.43, 1.52)
        for j in range(12):
            g.box(
                (3.386 * s, -2.644 + 0.478 * j, 2.55),
                (0.128, 0.459, 4.946),
                timber if j % 2 else wood,
            )
        for z in (0.322, 1.36, 2.593, 3.734, 4.66):
            g.box((3.298 * s, 0, z), (0.118, 5.74, 0.154), bark)
            for j in range(9):
                g.ball((s * 3.217, -2.285 + j * 0.561, z), (0.069, 0.071, 0.071), gilt, 10, 7)
        for y0 in (-2.38, 1.94):
            for dz in (0.129, 0.343, 4.593, 4.797):
                g.lathe(
                    (s * 3.1, y0, dz), [(0.251, -0.035), (0.261, -0.011), (0.257, 0.035)], gilt, 24
                )
        for k in range(4):
            x = s * (2.184 + 1.348 * k)
            for m in range(3):
                g.box(
                    (x, -3.331, 6.579 + 0.176 * m),
                    (0.447 + m * 0.296, 0.986, 0.125),
                    [timber, wood, oak][m],
                )
            g.box((x, -3.824, 6.771), (0.282, 0.062, 0.117), red)
    for j in range(7):
        g.box((0, -2.731 + 0.89 * j, 4.991), (6.72, 0.215, 0.21), timber)
    g.box((0, 0, 6.09), (7.1, 5.9, 1.78), brick)
    g.box((0, 0, 5.25), (8.1, 6.2, 0.39), timber)
    arch.plaque(g, None, "東門", (0, -3.227, 6.16), 3.308, 1.182, arch.sign)
    g.out("City wall", bevel=0.022)
    tower = arch.house((0, 0, 6.98), 0, 2, False)
    tower.scale = (1.85, 1.14, 1)
    arch.roof(tower, (0, 0, 3.41), 8, 7.4, 1.15, True)
    # Wooden gallery, bracket sets and a gilded fascia above the arch.
    lanterns = Mesh()
    for j in range(-12, 13):
        x = j * 0.504
        lanterns.box((x, -3.74, 7.486), (0.073, 0.072, 0.868), timber)
        if j % 4 == 0:
            lanterns.box((x, -3.74, 7.682), (0.13, 0.133, 1.201), red)
            lanterns.ball((x, -3.74, 8.34), (0.092, 0.092, 0.13), gilt)
    for z0 in (7.074, 7.932):
        lanterns.box((0, -3.74, z0), (12.49, 0.16, 0.151), red)
        lanterns.box((0, -3.83, z0 + 0.031), (12.35, 0.027, 0.022), oak)
    for x in (-5.4, -3.618, 3.618, 5.4):
        lanterns.box((x, -3.516, 10.159), (0.161, 0.983, 0.163), wood)
        arch.lantern(lanterns, x, -3.614, 9.427, 1.103)
    for z0 in (10.08, 13.44):
        for j in range(-6, 7):
            lanterns.box((j * 0.965, -3.554, z0), (0.309, 0.889, 0.245), timber)
            lanterns.box((j * 0.965, -3.661, z0 + 0.12), (0.668, 1.022, 0.129), wood)
        lanterns.box((0, -3.979, z0 - 0.125), (12.313, 0.174, 0.146), red)
    lanterns.out("City wall · gallery", bevel=0.007)


def street(shot):
    sky()
    g = Mesh()
    g.box((0, 0, -0.21), (140, 200, 0.4), earth)
    for j in range(-48, 100):
        for i in (-1, 1):
            g.box((i * 3.26, j * 0.68, 0), (1.24, 0.662, 0.046), brick)
    for j in range(40):
        x = random.choice([-1, 1]) * U(2.1, 3.1)
        g.ball((x, U(-24, 54), 0.037), (0.13, 0.07, 0.036), brick, 7, 4)
    g.out("Road", bevel=0.01)
    gatehouse()
    from streetlife import district_details

    district_details()
    for s in (-1, 1):
        for j, y in enumerate([-20, -11, 9, 17.5, 26, 34.4, 43, 52, 61]):
            arch.house(
                (s * (9.25 + U(-0.28, 0.28)), y, 0),
                -s * pi / 2,
                [1, 2, 2, 1, 2, 2, 1, 2, 1][j],
                j < 7,
                ([0, 1, 2, 8, 7, 4, 9, 3, 5] if s < 0 else [1, 2, 3, 5, 6, 0, 7, 4, 8])[j],
            )
            if j in (2, 5, 7):
                scale = 1.067 if s == 1 and j == 2 else 1.1
                greenery.willow((s * 4.48, y + 3.98, 0), scale, j * s, headroom=2.18 / scale)
            for k in range(1, 4):
                arch.house(
                    (s * (10 + 8 * k), y, 0),
                    random.choice([0, pi / 2]),
                    random.choice([1, 2, 3]),
                    False,
                )
        for j in range(9):
            people.person(
                100 + j + 10 * (s + 1),
                (
                    s * (1.513 + 0.536 * sin(j * 4.61 + s * 1.45)),
                    -11 + j * 6.26 + 1.71 * sin(2.4 * j + s),
                ),
                s * pi / 2,
                0.937 + 0.109 * sin(j * 2.69 - s),
                ground=lambda a, b: 0,
            )
        # Place bystanders between root fans and the handcarts at each shop.
        stops = [-14, -7, 9, 14.81 + 0.1 * s, 18, 23.49 if s == 1 else 24, 30, 41.23 - 0.082 * s]
        for j, y in enumerate(stops):
            people.person(
                130 + j + 10 * (s + 1),
                (s * (3.598 + 0.179 * cos(j * 2 + s)), y),
                (0 if s == 1 else pi) + 0.61 * sin(j * 3.734 + s),
                ground=lambda a, b: 0.024,
            )
    arch.pagoda((1.5, 65, 0))
    greenery.hills()
    greenery.swifts()
    paths = {
        "gate": [
            (1, -1.65, -26, 5.62, 0, 0, 7.26),
            (64, -0.66, -12, 3.28, 0, 0, 4.5),
            (120, 0.14, -4.22, 1.85, 0, 8, 2.81),
        ],
        "street": [
            (1, 0.13, -3.99, 1.86, 0, 8, 2.81),
            (59, 0.28, 7.2, 3.27, 0.85, 18, 3.38),
            (108, -0.74, 15.85, 8.82, 2.67, 29.1, 4.36),
            (144, -3.44, 21, 14.26, 4.68, 32, 4.66),
        ],
        "shop": [
            (1, -1.33, 12.23, 2.17, 6.56, 17.56, 2.28),
            (59, -0.28, 15.66, 2.68, 6.45, 17.4, 2.23),
            (120, -1.25, 18.89, 4.72, 6.65, 17.14, 3.29),
        ],
    }
    if shot == "shop":
        camera(paths[shot], 31, name="Eastern district")
    else:
        # Both halves use identical control points and tangents in sequence time.
        shared = paths["gate"] + [(f + 120, *v) for f, *v in paths["street"][1:]]
        offset = 120 if shot == "street" else 0
        camera([(f - offset, *v) for f, *v in shared], 23, name="Eastern district")
