"""Timber riverboats, cargo and hand-held quant. The rower uses the same local time."""

from palette import *
from forms import hoop, sweep, cord
from wharf import hemp

plank = [
    grain(mat("Camphor " + str(i), c, 0.5), 3.1, 0.39, (9, 1, 9), 0.004)
    for i, c in enumerate(("82492c", "6b3a25", "965337", "c08748", "5b3023"))
]
rush = [
    grain(mat("Reed mat " + str(i), c, 0.73), 7.2, 0.22, (11, 0.38, 13), 0.003)
    for i, c in enumerate(("d8b675", "998058", "cba66c"))
]
iron = mat("Black fittings", "403b35", 0.42, 0.51)


def edge(u, z, s):
    return V((s * (1.21 + z * 0.33) * (1 - 0.69 * u**4), u * 5.45, z + 0.59 * u**4))


def deck(y):
    return 0.433 + 0.59 * (y / 5.45) ** 4


def plank_height(y):
    """Height of the rotated top face, including the offset from the plank centre."""
    u = (round(20 * y / 5.45 - 0.5) + 0.5) / 20
    slope = 2.36 * u**3 / 5.45
    return deck(5.45 * u) + (y - 5.45 * u) * slope + 0.041 * (sqrt(1 + slope**2) - 1)


def hull(g, idx):
    for side in (-1, 1):
        # Sweep each plank through the compound curve, tapering at both ends.
        for i, (z, thick, depth, material) in enumerate(
            [
                (-0.37, 0.15, 0.20, plank[4]),
                (-0.176, 0.104, 0.195, plank[0]),
                (0.017, 0.095, 0.194, plank[2]),
                (0.21, 0.095, 0.193, plank[0]),
                (0.401, 0.115, 0.184, plank[1]),
                (0.582, 0.106, 0.162, plank[3]),
                (0.749, 0.145, 0.112, plank[4]),
            ]
        ):
            section = []
            for j in range(49):
                u = j / 24 - 1
                path = []
                for off, dz in (
                    (-0.5, 0),
                    (0.37, 0),
                    (0.5, 0.011),
                    (0.5, depth - 0.012),
                    (0.36, depth),
                    (-0.5, depth),
                ):
                    p = edge(u, z + dz, side)
                    path.append(p + V((off * thick * side, 0, 0)))
                section.append(path if side < 0 else path[::-1])
            g.rings(section, material, True, False)
        for j in range(13):
            u = j / 6 - 1
            p, q = edge(u, 0.31, side), edge(u, 0.78, side)
            g.beam(p - V((0.087 * side, 0, 0)), q - V((0.086 * side, 0, 0)), 0.107, timber)
            for z in (0.13, 0.34, 0.641, 0.804):
                pt = edge(u, z, side)
                g.ball(
                    pt + V((side * (0.074 if z > 0.75 else 0.055), 0, 0)),
                    (0.015, 0.024, 0.024),
                    iron,
                    8,
                    5,
                )
        for z in (0.435, 0.549):
            sweep(
                g,
                [edge(j / 24 - 1, z, side) + V((0.05 * side, 0, 0)) for j in range(49)],
                0.017,
                cloths[4] if idx == 0 else cloths[0],
                7,
            )
        # End boards rest against the deck and hide the internal ribs.
        g.box((0, 5.433 * side, 0.82), (0.956, 0.136, 1.259), plank[1])
        for z in (0.71, 0.93, 1.128, 1.332):
            g.box((0, 5.504 * side, z), (0.943, 0.051, 0.19), plank[2])
        for x in (-0.39, 0.39):
            g.box((x, 5.535 * side, 1), (0.069, 0.07, 0.858), plank[4])
            g.ball((x, 5.576 * side, 1.32), (0.025, 0.018, 0.025), iron)
        g.box((0, 5.444 * side, 1.45), (1.138, 0.19, 0.11), oak)
        g.tube((0, side * 5.31, 1.18), (0, side * 5.31, 1.65), 0.082, bark, n=12)
        for j in range(3):
            hoop(g, (0, side * 5.31, 1.474 + 0.039 * j), 0.091, 0.021, hemp, 18)
    for j in range(40):
        u = (j - 19.5) / 20
        y = u * 5.45
        g.box(
            (0, y, deck(y) - 0.041),
            (2.65 * (1 - 0.69 * u**4), 0.272, 0.082),
            plank[(j * 3) % 4],
            (atan2(2.36 * u**3, 5.45), 0, 0),
        )
    g.box((0, 0, -0.24), (1.54, 9.89, 0.18), plank[4])


def steering(g):
    """An immersed steering blade, pinned and banded to the stern."""
    g.tube((0, -5.689, -0.373), (0, -5.637, 1.746), 0.059, plank[4], 0.054, 14, True)
    rows = []
    for y, top, bottom, r in [
        (-5.66, 0.474, -0.376, 0.057),
        (-5.83, 0.401, -0.456, 0.041),
        (-6.038, 0.244, -0.492, 0.026),
        (-6.126, 0.169, -0.438, 0.009),
    ]:
        rows.append([(-r, y, bottom), (r, y, bottom), (r, y, top), (-r, y, top)])
    g.rings(rows, plank[0], True, False)
    for z in (0.594, 1.229):
        g.box((0, -5.552, z), (0.642, 0.056, 0.079), iron)
        g.box((0, -5.604, z), (0.116, 0.11, 0.081), iron)
        for x in (-0.251, 0.251):
            g.ball((x, -5.589, z), (0.025, 0.019, 0.025), gilt)
        for h in (-0.021, 0.021):
            hoop(g, (0, -5.677 + z * 0.025, z + h), 0.073, 0.023, iron, 20)
    for j in range(4):
        hoop(g, (0, -5.647, 1.412 + 0.032 * j), 0.078, 0.018, hemp, 20)
    g.ball((0, -5.637, 1.745), (0.064, 0.066, 0.054), plank[3])
    sweep(
        g,
        [(0, -5.729, 1.626), (0, -5.32, 1.624), (0.24, -4.792, 1.756), (0.366, -4.284, 1.755)],
        [0.041, 0.05, 0.034, 0.039],
        wood,
        10,
    )
    for s in (-1, 1):
        cord(g, (s * 0.389, -5.591, 1.387), (s * 0.109, -5.564, 1.472), 0.158, 0.018, hemp)
        g.ball((s * 0.39, -5.574, 1.383), (0.035, 0.027, 0.035), gilt)
        for z in (0.698, 0.866, 1.075):
            g.ball((s * 0.391, -5.585, z), (0.021, 0.013, 0.021), iron)


def canopy(g, idx):
    def arc(t, y, r=0.0):
        return V(((1.36 + r) * cos(t), y, 0.7 + (1.57 + r) * sin(t)))

    ribs = [-1.75, -0.58, 0.56, 1.72, 2.92]
    for j in range(4):
        y0, y1 = ribs[j], ribs[j + 1]
        strips = []
        for i in range(41):
            t = i * pi / 40
            strips.append(
                [arc(t, y0, -0.021), arc(t, y0, 0.016), arc(t, y1, 0.016), arc(t, y1, -0.021)]
            )
        g.rings(strips, rush[idx], True, False)
    for y in ribs:
        sweep(
            g,
            [arc(i * pi / 40, y) for i in range(41)],
            0.061 if y in ribs[::4] else 0.047,
            plank[1],
            10,
        )
        for a in (-0.068, 0.068):
            sweep(g, [arc(i * pi / 40, y + a, 0.02) for i in range(41)], 0.009, hemp, 5)
    for i in range(1, 12):
        angle = i * pi / 12
        g.tube(arc(angle, -1.76, -0.038), arc(angle, 2.94, -0.038), 0.027, wood, n=7)
    for s in (-1, 1):
        for y in ribs:
            for j in range(3):
                g.tube(
                    (s * 1.434, y - 0.043 + j * 0.042, 0.935),
                    (s * 1.545, y - 0.043 + j * 0.042, 0.737),
                    0.014,
                    hemp,
                    n=6,
                )
        for k in range(4):
            cord(g, (s * 1.41, ribs[k], 0.91), (s * 1.41, ribs[k + 1], 0.91), 0.084, 0.017, hemp)
        g.tube((1.29 * s, -1.8, 0.42), (1.29 * s, -1.8, 1.062), 0.042, timber)
    g.tube((-1.21, -1.78, 1.17), (1.21, -1.78, 1.17), 0.035, wood)

    # Folded cotton curtain, tied at the ends.
    def roll_height(x):
        t = 0.5 + x / 2.318
        return 1.731 + 0.36 * sin(pi * t) - 0.046 * cos(5 * t)

    line = [
        ((i / 56 - 0.5) * 2.318, -1.795, roll_height((i / 56 - 0.5) * 2.318)) for i in range(57)
    ]
    sweep(g, line, [0.097 + 0.006 * sin(1.27 * i) for i in range(57)], cloths[[0, 4, 6][idx]], 14)
    sweep(g, [V(p) + V((0, -0.091, -0.014)) for p in line], 0.013, hemp, 6)
    for x in (-0.861, 0.788):
        for j in range(3):
            hoop(
                g,
                (x + j * 0.032, -1.794, roll_height(x + j * 0.032)),
                0.098,
                0.018,
                hemp,
                16,
                5,
                "X",
            )


def drums(g, idx):
    rng = random.Random(813 + idx)
    for j in range(2):
        for k in range(-1, 2):
            x, y = k * 0.597, -2.16 - 0.66 * j
            z = deck(y)
            if idx == 1 and j == 1 and k == 0:
                g.box((x, y, z + 0.28), (0.552, 0.55, 0.56), plank[0])
                for u in (-0.153, 0.153):
                    g.box((x + u, y, z + 0.28), (0.031, 0.56, 0.576), hemp)
                continue
            h = rng.uniform(0.59, 0.664)
            g.lathe((x, y, z), [(0.229, 0), (0.28, 0.29), (0.241, h)], oak, 24)
            for i in range(20):
                a = tau * i / 20
                sweep(
                    g,
                    [
                        (x + r * cos(a), y + r * sin(a), z + dz)
                        for r, dz in [(0.231, 0.01), (0.279, 0.29), (0.242, h)]
                    ],
                    0.0051,
                    timber,
                    n=4,
                )
            for dz in (0.073, 0.14, h - 0.09):
                r = 0.257 if dz != 0.14 else 0.269
                g.lathe(
                    (x, y, z + dz),
                    [(r - 0.011, 0), (r + 0.012, 0.004), (r + 0.012, 0.036), (r, 0.043)],
                    plank[4],
                    24,
                    closed=False,
                )
            hoop(g, (x, y, z + h), 0.239, 0.018, hemp, 24)
            for k2 in range(-3, 4):
                g.box(
                    (x + 0.063 * k2, y, z + h + 0.005),
                    (0.061, sqrt(0.217**2 - (k2 * 0.063) ** 2) * 2, 0.012),
                    oak,
                )
            g.box((x, y, z + h + 0.026), (0.336, 0.068, 0.047), timber)
    # Coiled bow line and a pair of ties around the cargo.
    for j in range(6):
        hoop(
            g,
            (0.267, -3.824, deck(-3.824) + 0.035 + 0.016 * j),
            0.162 + j * 0.028,
            0.024,
            hemp,
            32,
            8,
        )
    for j in range(2):
        y = -2.16 - j * 0.66
        for k in (-1, 1):
            cord(g, (k * 1.39, y, 0.798), (k * 0.716, y + 0.056, 1.113), 0.016, 0.024, hemp, 6)


def wind_strip(parent, p, idx, material, length=1.35, depth=0.388):
    g = Mesh()
    n = 22
    for i in range(n + 1):
        t = i / n
        g.verts.extend([(0, -length * t, -v * depth * (1 - 0.53 * t) - 0.22 * t) for v in (0, 1)])
    g.faces = [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(n)]
    g.ids = [0 if j not in (2, 3, n - 3) else 1 for j in range(n)]
    g.mats = [material, paper]
    g.smooth = [True] * n
    o = g.out("Pennant · river breeze", p, parent)
    o.shape_key_add(name="Flat")
    for k in range(2):
        sk = o.shape_key_add(name="Wave " + str(k), from_mix=False)
        sk.slider_min = -1
        for i, vert in enumerate(sk.data):
            t = (i // 2) / n
            vert.co.x += t**0.6 * 0.18 * sin(10 * t + k * pi / 2)
            vert.co.z += t * 0.105 * sin(5 * t + k * pi / 2 + (i % 2) * 0.52)
        for f in range(-2, S.frame_end + 6, 3):
            key(sk, f, value=0.82 * cos(f * 0.181 - idx * 1.36 + k * pi / 2))


def boat(idx, x, y):
    root = obj(f"Sampan {idx}")
    g = Mesh()
    hull(g, idx)
    steering(g)
    canopy(g, idx)
    drums(g, idx)
    g.tube((-0.91, 2.86, 0.4), (-0.86, 2.86, 4.78), 0.067, wood, 0.041)
    g.ball((-0.86, 2.86, 4.8), (0.073, 0.073, 0.087), gilt)
    for j in range(5):
        hoop(g, (-0.86, 2.86, 4.089 + j * 0.03), 0.058, 0.019, hemp, 12)
    cord(g, (-0.86, 2.86, 4.11), (-1.441, -2.118, 0.883), 0.128, 0.017, hemp, 24)
    cord(g, (-0.86, 2.86, 4.135), (-0.42, 5.32, 1.39), 0.104, 0.017, hemp, 18)
    g.out("Reed awning & hull", parent=root, bevel=0.007)
    wind_strip(root, (-0.86, 2.86, 4.634), idx, [red, cloths[0], cloths[5]][idx])
    return movement(root, idx, x, y)


def movement(root, idx, x, y):
    """Shared staging of the full and blocking hulls, including current and roll."""
    for f in range(0, S.frame_end + 9, 6):
        t = f / fps
        key(
            root,
            f,
            location=(x + 0.137 * sin(f * 0.026), y + 0.221 * t, 0.027 * sin(f * 0.075 + idx)),
            rotation_euler=(
                0.009 * cos(0.064 * f + idx),
                0.019 * sin(f * 0.064),
                [-0.16, 0.12, 0.22][idx],
            ),
        )
    return root
