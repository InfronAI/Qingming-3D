"""Stone landing, distant canal and details along the Bian river."""

from palette import *

sandstone = grain(mat("Limestone", "bead91", 0.7), 5, 0.22, bump=0.009)
hemp = grain(mat("Hemp", "b98b54", 0.73), 69, 0.24, bump=0.0011)
slate = grain(mat("Damp stone", "827d6a", 0.65), 3.4, 0.22, bump=0.012)


def mooring(g, x, y, level):
    # Coils catching on the notch at the top of the mooring pile.
    for i in range(5):
        g.lathe(
            (x, y, level + 0.038 * i),
            [(0.142, -0.016), (0.163, -0.009), (0.164, 0.01), (0.142, 0.017)],
            hemp,
            16,
            closed=False,
        )
    g.lathe((x, y, 1.12), [(0.148, 0), (0.147, 0.047), (0.119, 0.05)], bark, 16)
    pts = [
        (x + 0.146, y, level),
        (x + 0.19, y + 0.04, level - 0.09),
        (x + 0.17, y + 0.08, level - 0.43),
        (x + 0.16, y + 0.057, level - 0.55),
    ]
    for a, b in zip(pts, pts[1:]):
        g.tube(a, b, 0.017, hemp, n=6)


def landing():
    g = Mesh()
    rng = random.Random(701)
    for side in (-1, 1):
        for y in [-19, -5, 13, 30]:
            for s in (-1, 1):
                mooring(g, side * 11.05, y + s * 1.91, 0.76)
        for j in range(-26, 37):
            y = j * 1.4
            g.box(
                (side * 13.84, y, 1.606), (0.91, 1.392, 0.12), rng.choice([brick, sandstone, slate])
            )
            if not any(abs(y - k) < 2.3 for k in [-19, -5, 13, 30]) and abs(y) > 3.6:
                x = side * 13.393
                for k in range(rng.randint(0, 3)):
                    size = rng.uniform(0.067, 0.26)
                    g.ball(
                        (x, y + rng.uniform(-0.61, 0.61), rng.uniform(0.04, 0.29)),
                        (0.03, size, 0.064 + 0.43 * size),
                        rng.choice([wet, slate]),
                        8,
                        5,
                    )
        for j, y in enumerate([-26, -15, -9, 8.8, 16, 25, 35, 46]):
            x = side * 13.86
            if not j % 2:
                g.tube((x, y, 1.63), (x, y, 2.24), 0.15, brick, 0.131, 10)
                g.lathe((x, y, 2.21), [(0.153, 0), (0.153, 0.05), (0.093, 0.11)], sandstone, 12)
                continue
            cargo(g, x, y, 1.66, side, j)
    g.out("Quays · moorings and cargo", bevel=0.007)


def cargo(g, x, y, z, side, j):
    for k in range(3):
        pos = (x + side * (0.03 + 0.07 * k), y + 0.59 * k, z)
        if k and j % 3:
            g.box((pos[0], pos[1], z + 0.246), (0.53, 0.52, 0.48), wood)
            for hgt in (0.048, 0.446):
                g.box((pos[0], pos[1], z + hgt), (0.552, 0.552, 0.077), oak)
            for t in (-1, 1):
                g.box((pos[0], pos[1] + t * 0.145, z + 0.246), (0.56, 0.028, 0.501), hemp)
        else:
            g.lathe(
                pos,
                [
                    (0.18, 0),
                    (0.244, 0.18),
                    (0.236, 0.37),
                    (0.155, 0.5),
                    (0.097, 0.536),
                    (0.11, 0.59),
                ],
                tiles[j % 3],
                18,
            )
            g.lathe(
                pos, [(0.16, 0.508), (0.138, 0.608), (0.08, 0.621)], cloths[(j + 2 * k) % 6], 18
            )
            g.lathe(pos, [(0.145, 0.551), (0.144, 0.571)], hemp, 16)


def canal():
    # One opening, 11 metres across, with a stepped towpath at either end.
    g = Mesh()
    center = 56.2
    for s in (-1, 1):
        g.box((s * 10.13, 63.4, 0.65), (7.9, 20, 2.0), brick)
        for j in range(4):
            for k in range(6):
                g.box(
                    (s * (6.69 + k * 1.28), 53.314, j * 0.414 + 0.19),
                    (1.26, 0.24, 0.398),
                    [wet, slate, brick, brick][j],
                )
        for i in range(6):
            g.box(
                (s * 9, 53.06 - 0.37 * i, 0.58 - 0.128 * i), (3.2, 0.445, 2 - 0.256 * i), sandstone
            )
        for u in (-1, 1):
            x = s * 9 + u * 1.89
            g.tube((x, 50.63, -0.2), (x, 50.63, 1.17), 0.14, timber)
            mooring(g, x, 50.63, 0.77)
        cargo(g, s * 11.8, 53.69, 1.65, s, 7)
    g.box((0, 75.36, 0.45), (62, 17.4, 2.4), brick)
    # Set the full rotated footprint of the pagoda on the stone landing.
    g.box((2.4, 69.63, 0.879), (12.819, 12.894, 2.83), slate)
    g.box((2.4, 69.63, 2.36), (13.06, 13.061, 0.16), sandstone)
    for j in range(6):
        for k in range(11):
            g.box(
                (-3.484 + 1.175 * k, 63.152, 0.178 + j * 0.382),
                (1.162, 0.186, 0.368),
                [wet, slate, slate, brick, brick, brick][j],
            )
    for s in (-1, 1):
        x = 2.4 + s * 6.34
        for i in range(9):
            y = 63.362 + 1.562 * i
            g.box((x, y, 2.916), (0.22, 0.22, 1.039), sandstone)
            g.lathe(
                (x, y, 3.32),
                [(0.161, 0), (0.16, 0.107), (0.106, 0.184), (0.034, 0.226)],
                sandstone,
                12,
            )
            if i < 8:
                for z in (2.67, 3.164):
                    g.beam((x, y, z), (x, y + 1.562, z), 0.115, sandstone)
        for j in range(4 if s > 0 else 1):
            x = s * (3.576 + j * 1.415)
            g.box((x, 63.332, 2.953), (0.221, 0.221, 1.068), sandstone)
            if j:
                for z in (2.67, 3.164):
                    g.beam((x - s * 1.415, 63.332, z), (x, 63.332, z), 0.115, sandstone)
    # The stone stair leading up to the pagoda remains visible through the arch.
    for j in range(10):
        g.box(
            (0, 59.16 + j * 0.462, -0.217 + 0.118 * j),
            (7.032, 0.479, 0.528 + j * 0.236),
            sandstone if j % 3 else brick,
        )
    for s in (-1, 1):
        for j in range(4):
            x = s * (4.444 + j * 0.494)
            g.box((x, 62.92, 0.677), (0.467, 2.792, 1.553), brick)
        g.tube((s * 3.753, 59.78, -0.273), (s * 3.753, 59.78, 1.17), 0.14, timber)
        mooring(g, s * 3.753, 59.78, 0.77)
        for j in range(6):
            y = 59.33 + 0.829 * j
            z = 0.227 + j * 0.42
            g.box((s * 3.491, y, z + 0.281), (0.221, 0.239, 1.146), slate)
            g.ball((s * 3.491, y, z + 0.854), (0.136, 0.136, 0.149), sandstone)
            if j < 5:
                g.beam(
                    (s * 3.491, y, z + 0.681), (s * 3.491, y + 0.829, z + 1.101), 0.148, sandstone
                )

    def arch(t, r):
        return V((r * cos(t), 0, (r - 2.36) * sin(t) - 0.053))

    def path(x):
        return 1.654 + 2.75 * max(0, cos(0.5 * pi * x / 12.5)) ** 1.57

    def prism(verts, a, b, material):
        g.part(
            [(v.x, y, v.z) for y in (a, b) for v in verts],
            [(0, 1, 2, 3), (7, 6, 5, 4)]
            + [(k, k + 4, 4 + (k + 1) % 4, (k + 1) % 4) for k in range(4)],
            material,
        )

    for i in range(35):
        a = (i + 0.014) * pi / 35
        b = (i + 0.986) * pi / 35
        prism(
            [arch(a, 5.44), arch(a, 6.05), arch(b, 6.05), arch(b, 5.44)],
            center - 2.2,
            center + 2.2,
            sandstone if i % 5 else brick,
        )
        left, right = arch(b, 5.96), arch(a, 5.96)
        prism(
            [left, right, V((right.x, 0, path(right.x))), V((left.x, 0, path(left.x)))],
            center - 2.12,
            center + 2.12,
            slate,
        )
    for i in range(42):
        x = -12.6 + i * 0.6
        a, b, c, d = x, x + 0.599, path(x), path(x + 0.599)
        if abs(a + 0.3) > 6:
            prism(
                [V((a, 0, -0.1)), V((b, 0, -0.1)), V((b, 0, d)), V((a, 0, c))],
                center - 2.12,
                center + 2.12,
                brick,
            )
        g.beam((a, center, c - 0.08), (b, center, d - 0.08), 4.48, sandstone, 0.18)
        for s in (-1, 1):
            y = center + 2 * s
            if i % 2 == 0:
                g.box((a, y, c + 0.5), (0.2, 0.2, 1.17), sandstone)
                g.ball((a, y, c + 1.12), (0.163, 0.163, 0.194), sandstone, 10, 7)
            for dz in (0.17, 0.8):
                g.beam((a, y, c + dz), (b, y, d + dz), 0.148, brick)
            g.box((a, y, c + 0.46), (0.088, 0.13, 0.57), brick)
    g.out("Quays · stone arch", bevel=0.016)
    if S.name != "environment":
        from people import person

        for i, (x, side) in enumerate([(-8, 1), (-6, 1), (4, -1), (6.25, -1)]):
            person(
                50 + i,
                (x, center + 0.77 * side),
                0 if side == 1 else pi,
                0.67,
                ground=lambda a, b: path(a),
            )
