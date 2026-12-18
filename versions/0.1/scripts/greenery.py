from palette import *
from random import uniform as U, choice

from willow import willow


crown_data = []


def crown(x, y, z, scale, seed):
    rng = random.Random(19102 + seed)
    if len(crown_data) < 3:
        g = Mesh()
        for i in range(21):
            a = i * 2.39
            r = 0.41 + 1.326 * sqrt(i / 20)
            pos = V((r * cos(a), r * sin(a), 1.76 - 0.086 * i + rng.uniform(-0.441, 0.438)))
            g.tube((0, 0, -1.58), pos, 0.12, bark, 0.049, 6)
            shade = rng.choice([greens[0], greens[3], greens[4]])
            # Overlapping branching sprays break up the silhouette in distant alleys.
            for j in range(7):
                t = j * tau / 7
                center = pos + V((0.52 * cos(t), 0.52 * sin(t), rng.uniform(-0.44, 0.45)))
                g.ball(center, (0.486, 0.419, 0.396), shade, 7, 4)
                for k in range(5):
                    az = k * 2.39
                    v = V((cos(az), sin(az), rng.uniform(-0.219, 1.15)))
                    side = V((-v.y, v.x, 0.16))
                    g.part(
                        [
                            center - v * 0.089,
                            center + 0.33 * v + 0.113 * side,
                            center + 0.886 * v,
                            center + 0.41 * v - 0.128 * side,
                        ],
                        [(0, 1, 2, 3)],
                        rng.choice([shade, greens[1], greens[3]]),
                    )
        tree = g.out("Grove · canopy", (x, y, z))
        crown_data.append(tree.data)
    else:
        tree = obj("Grove · canopy", crown_data[seed % 3], (x, y, z))
    tree.rotation_euler.z = seed * 2.37
    tree.scale = (scale, scale, scale * 0.937)


def landscape():
    for i, (x, y) in enumerate(
        [
            (-14, -28),
            (14, -14),
            (-14, -12),
            (14, 4),
            (-14, 12),
            (14, 21),
            (-14, 27),
            (14, 37),
            (-14, 42),
        ]
    ):
        scale = U(0.95, 1.43)
        clearance = 2.18 / scale if (x, y) == (-14, 12) else 0
        willow((x, y, 1.64), scale, i * 2.4, i % 2, headroom=clearance)
    g = Mesh()
    for s in (-1, 1):
        for j in range(46):
            x = s * U(30, 49)
            y = U(-45, 58)
            z = U(4, 7.7)
            g.tube((x, y, 1), (x, y, z), 0.35, bark, 0.18)
            crown(x, y, z, U(0.86, 1.243), j + 13 * s)
        for j in range(160):
            x = s * U(12.8, 13.57)
            y = U(-36, 51)
            for k in range(9):
                a = U(0, tau)
                g.part(
                    [
                        (x - 0.05, y, 0),
                        (x + 0.05, y + 0.056, 0),
                        (x + 0.31 * cos(a), y + 0.31 * sin(a), U(0.18, 0.86)),
                    ],
                    [(0, 1, 2)],
                    choice(greens),
                )
    g.out("Grove and rushes")
    hills()
    from streetlife import flower_tree

    for j, (x, y) in enumerate(
        [(-14.19, -19.1), (14.3, -8.69), (-14.25, 4.56), (14.27, 27.32), (-14.4, 34.57)]
    ):
        flower_tree((x, y, 1.643), 1.04 + 0.1 * (j % 3), j + 5)


def hills():
    # Receding profiles carry irregular ridges and tiny forest silhouettes.
    g = Mesh()
    for i in range(3):
        hue = grain(
            mat("Hill " + str(i), ["40584d", "556b60", "748271"][i]), 0.213, 0.17, bump=0.16
        )
        rng = random.Random(802 + i)

        def peak(x):
            center = exp(-((x - 37) ** 2) / 480) + exp(-((x + 41) ** 2) / 674)
            return (
                5.2
                + 3 * i
                + (7.7 + 1.8 * i) * center
                + 2.6 * sin(0.137 * x + 2.1 * i)
                + 1.43 * cos(0.319 * x + 1.3 * i)
                + 0.83 * sin(0.967 * x + i)
                + 0.37 * sin(2.52 * x + i * 1.75)
                + 0.18 * sin(6.2 * x)
            )

        def pt(x, k):
            return (
                x,
                y - 6 * (1 - k) + 0.93 * cos(x * 0.18 + i),
                k * (peak(x) + 1) - 1 - (15 if not k else 0),
            )

        y = 87 + i * 13
        points = [pt(n / 2 - 300, level) for level in (0, 0.45, 0.79, 1) for n in range(1201)]
        g.part(
            points,
            [(m, m + 1, m + 1202, m + 1201) for m in range(3 * 1201) if m % 1201 != 1200],
            hue,
            True,
        )
        for j in range(820):
            lo = j / 2 - 205
            if rng.random() < 0.36:
                base = V(pt(lo, 0.91))
                g.tube(base, base + V((0, 0, rng.uniform(0.36, 1.44))), 0.31, hue, 0.02, 6)
    if S.name == "return":
        for j in range(42):
            x = rng.uniform(43, 85)
            y = rng.uniform(8, 86)
            crown(x, y, rng.uniform(5.1, 8.719), rng.uniform(1.413, 1.877), j + 555)
    g.out("Grove · mountain ridges")


def swifts():
    offset, duration = street_clock()
    for j in range(7):
        o = obj("Swift")
        g = Mesh()
        g.ball((0, 0, 0), (0.19, 0.048, 0.048), ink)
        for s in [-1, 1]:
            g.part([(-0.12, 0, 0), (-0.37, s * 0.11, 0), (-0.04, s * 0.04, 0)], [(0, 1, 2)], ink)
            wing = Mesh()
            wing.part(
                [
                    (0, 0, 0),
                    (0.14, s * 0.22, 0.043),
                    (0.006, s * 0.51, 0.013),
                    (-0.02, s * 0.18, 0.04),
                    (-0.13, 0, 0),
                ],
                [(0, 1, 3, 4), (1, 2, 3)],
                ink,
            )
            w = wing.out("Wing", parent=o)
            for f in range(-offset, duration + 4 - offset, 2):
                key(w, f, rotation_euler=(s * 0.62 * sin((f + offset) * 1.02 + j * 3.43), 0, 0))
        g.out("Body", parent=o)
        for f in range(0, duration + 18, 16):
            key(
                o,
                f - offset,
                location=(
                    -24 + f * 0.29 - j * 1.84,
                    16 + j * 2.4 + 0.026 * f,
                    12 + 0.018 * f + 1.18 * sin(j + f * 0.058),
                ),
                rotation_euler=(0.34 * sin(f * 0.05), 0.08, 0.09),
            )
