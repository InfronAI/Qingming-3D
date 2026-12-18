"""Lanterns, fabric awnings, hanging signs and the wares arranged below them."""

from palette import *
from forms import hoop, sweep, cubic, cord
from wharf import hemp
from costume import linen

names = ["客店", "茶坊", "布莊", "食店", "香鋪", "酒肆", "果子", "麵店", "茗茶", "藥坊"]
glazes = [
    grain(mat("Stoneware " + str(i), v, 0.27), 12, 0.13, bump=0.001)
    for i, v in enumerate(("9caf96", "704431", "365258", "b5874d", "ccba99", "4a3832", "606b58"))
]
silks = [
    grain(mat("Canopy " + str(i), c, 0.79), 18, 0.085, bump=0.00086)
    for i, c in enumerate(
        (
            "7b3b2e",
            "567062",
            "504c50",
            "ab622d",
            "a24632",
            "315c61",
            "896144",
            "967553",
            "6d7d62",
            "555d4d",
        )
    )
]


def lantern(g, x, y, z, size=1):
    paper_lamp = grain_once()
    trim = mat("Red silk thread", "80341e", 0.58)

    def pt(a, b, c):
        return (x + a * size, y + b * size, z + c * size)

    def ring(height, r):
        return [pt(r * cos(a), r * sin(a), height) for a in [j * tau / 32 for j in range(32)]]

    profile = [
        (-0.31, 0.12),
        (-0.282, 0.168),
        (-0.205, 0.226),
        (-0.104, 0.262),
        (0, 0.271),
        (0.104, 0.262),
        (0.205, 0.226),
        (0.282, 0.168),
        (0.31, 0.12),
    ]
    g.rings([ring(z0, r) for z0, r in profile], paper_lamp)
    for j in range(12):
        a = tau * j / 12
        sweep(
            g,
            [pt((r + 0.001) * cos(a), (r + 0.001) * sin(a), h) for h, r in profile],
            0.0047 * size,
            trim,
            5,
        )
    for h, r in profile[1:-1]:
        hoop(g, pt(0, 0, h), r * size, 0.0038 * size, trim, 32, 4)
    for s in (-1, 1):
        g.lathe(
            pt(0, 0, 0),
            [
                (0.147 * size, (s * 0.321 - 0.033) * size),
                (0.149 * size, (s * 0.321 + 0.033) * size),
            ],
            timber,
            20,
        )
        for v in (-0.028, 0.028):
            hoop(g, pt(0, 0, s * 0.321 + v), 0.147 * size, 0.009 * size, gilt, 24, 5)
        hoop(g, pt(0, 0, s * 0.21), 0.223 * size, 0.0071 * size, gilt, 28, 4)
    # Braided suspension and knots at the tassel. Keep every dimension in
    # lamp units, including the hoops, from the small room to the city gate.
    g.tube(pt(0, 0, 0.35), pt(0, 0, 0.68), 0.011 * size, trim)
    for h in (0.39, 0.46, 0.613, -0.376, -0.442):
        hoop(g, pt(0, 0, h), 0.014 * size, 0.006 * size, gilt, 14, 5)
    for h in (-0.451, -0.463, -0.474):
        hoop(g, pt(0, 0, h), 0.024 * size, 0.004 * size, trim if h == -0.463 else gilt, 16, 5)
    g.tube(pt(0, 0, -0.35), pt(0, 0, -0.451), 0.014 * size, trim)
    g.ball(pt(0, 0, -0.41), (0.036 * size,) * 3, gilt, 12, 8)
    for j in range(12):
        t = j * tau / 12
        g.tube(
            pt(0.021 * cos(t), 0.021 * sin(t), -0.434),
            pt(0.045 * cos(t), 0.045 * sin(t), -0.668 - 0.018 * sin(3 * t)),
            0.009 * size,
            red,
            0.013 * size,
            5,
        )


def grain_once():
    m = bpy.data.materials.get("Lamp paper")
    if not m:
        m = grain(mat("Lamp paper", "d74c26", 0.67), 32, 0.108, bump=0.00033)
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Color"].default_value = (1.0, 0.143, 0.032, 1)
        b.inputs["Emission Strength"].default_value = 0.392
    return m


def plaque(g, parent, label, position, width, height, sign):
    x, y, z = position
    ground = mat("Lacquered plaque", "331e18", 0.35)
    g.box((x, y + 0.128, z), (width + 0.16, 0.161, height + 0.128), timber)
    g.box((x, y + 0.048, z), (width + 0.088, 0.071, height + 0.074), oak)
    g.box((x, y + 0.013, z), (width, 0.049, height), ground)
    for side in (-1, 1):
        g.box((x, y - 0.017, z + side * (height / 2 - 0.046)), (width - 0.08, 0.015, 0.014), gilt)
        g.box((x + side * (width / 2 - 0.046), y - 0.017, z), (0.014, 0.015, height - 0.08), gilt)
        dx = x + side * (width / 2 - 0.204)
        for s in (-1, 1):
            dz = z + s * (height / 2 - 0.147)
            g.box((dx, y - 0.033, dz), (0.063, 0.027, 0.063), gilt, (0, pi / 4, 0))
            g.box((dx + side * 0.071, y - 0.028, dz - s * 0.05), (0.145, 0.022, 0.015), gilt)
            g.box((dx - side * 0.067, y - 0.028, dz + s * 0.035), (0.016, 0.022, 0.098), gilt)
        g.ball((x + side * (width * 0.5 - 0.14), y - 0.024, z), (0.027, 0.018, 0.027), gilt, 10, 6)
    letter = sign(parent, label, (x, y - 0.042, z), height * 0.694)
    return letter


def goods(g, x, y, z, idx, side, parent, sign):
    kind = idx % 10

    def jar(cx, cy, r, hh, m):
        g.lathe(
            (cx, cy, z),
            [
                (a * r, b * hh)
                for a, b in (
                    (0.64, 0),
                    (0.72, 0.09),
                    (0.97, 0.37),
                    (1, 0.62),
                    (0.86, 0.771),
                    (0.44, 0.887),
                    (0.45, 0.954),
                    (0.538, 0.98),
                    (0.55, 1),
                )
            ],
            m,
            24,
        )
        hoop(g, (cx, cy, z + 0.948 * hh), 0.469 * r, 0.011, hemp, 16, 5)
        if kind in (5, 9):
            g.lathe(
                (cx, cy, z),
                [(0.73 * r, hh * 0.91), (0.55 * r, hh * 1.059), (0.42 * r, hh * 1.08)],
                red if kind == 5 else cloths[8],
                20,
            )
            hoop(g, (cx, cy, z + 0.987 * hh), 0.649 * r, 0.008, hemp, 20, 4)
            g.box(
                (cx, cy - r - 0.003, z + hh * 0.493),
                (0.107, 0.008, 0.107),
                red if kind == 5 else paper,
                (0, pi / 4, 0),
            )
            glyph = sign(
                parent, "酒" if kind == 5 else "藥", (cx, cy - r - 0.01, z + hh * 0.493), 0.073
            )
            glyph.scale.z = 0.096
            if kind == 9:
                glyph.data.materials[0] = ink

    if kind == 2:
        for j in range(5):
            a = x + 0.318 * (j - 2)
            for i in range(2):
                g.tube(
                    (a, y - 0.345, z + 0.154 + i * 0.302),
                    (a, y + 0.335, z + 0.154 + i * 0.302),
                    0.145,
                    cloths[(j + 2 * i) % 10],
                    n=24,
                )
                for radius in (0.035, 0.075, 0.112):
                    hoop(
                        g, (a, y - 0.346, z + 0.154 + i * 0.302), radius, 0.0036, linen, 24, 4, "Y"
                    )
        return
    if kind in (6, 3, 7):
        for j in range(3):
            a = x + 0.569 * (j - 1)
            for k in range(6 if kind == 7 else 2):
                h = z + 0.045 + 0.109 * k
                g.lathe(
                    (a, y, h),
                    [(0.218, -0.04), (0.256, -0.019), (0.259, 0.071), (0.23, 0.077)],
                    oak,
                    24,
                )
                hoop(g, (a, y, h + 0.048), 0.256, 0.012, timber, 26, 5)
            if kind != 7:
                for k in range(13):
                    m = [greens[2], red, cloths[5]][j] if kind == 6 else linen
                    g.ball(
                        (a + cos(2.4 * k) * 0.142, y + sin(2.4 * k) * 0.15, z + 0.232 + 0.012 * k),
                        (0.073, 0.071, 0.071),
                        m,
                        10,
                        6,
                    )
        return
    for j in range(4):
        jar(
            x + 0.409 * (j - 1.5),
            y + 0.099 * sin(j),
            0.183,
            0.38 + 0.172 * (0.5 + 0.5 * sin(j * 4 + side)),
            glazes[(j + idx + side) % 7 if kind != 5 else [5, 1, 5, 3][j]],
        )


def flag(g, parent, idx, label, sign):
    # The double-sided plaque follows the crossbar. Tassels swing about the lower edge.
    g.tube((3, -2.82, 3.26), (3, -5.75, 3.26), 0.048, wood, n=12)
    g.tube((3, -2.86, 2.69), (3, -4.39, 3.26), 0.042, wood)
    g.ball((3, -5.767, 3.26), (0.078,) * 3, gilt, 12, 8)
    banner = Mesh()
    for s in (-1, 1):
        banner.box((0, s * 0.385, -0.816), (0.051, 0.045, 1.593), paper)
        banner.box((0, s * 0.324, -0.815), (0.052, 0.014, 1.46), gilt)
    for z in (-0.165, -1.478):
        banner.box((0, 0, z), (0.053, 0.65, 0.024), paper)
    banner.box((0, 0, -0.816), (0.033, 0.774, 1.59), silks[idx % 10])
    banner.tube((0, -0.466, -1.617), (0, 0.466, -1.617), 0.031, timber)
    o = banner.out("Pennant", (3, -5.182, 3.229), parent)
    for s in (-1, 1):
        for j, ch in enumerate(label):
            glyph = sign(o, ch, (s * 0.032, 0, -0.529 - j * 0.589), 0.447)
            glyph.rotation_euler = (pi / 2, 0, s * pi / 2)
    fringe = Mesh()
    for i in range(9):
        y = -0.334 + i * 0.083
        fringe.tube(
            (0, y, 0),
            (0, y, -0.179 - 0.043 * cos(i * 1.58)),
            0.016,
            red if idx % 2 else hemp,
            0.032,
        )
    loose = fringe.out("Tassels", (0, 0, -1.61), o)
    start, duration = street_clock()
    for f in range(-8 - start, duration + 11 - start, 4):
        t = (f + start) / fps
        key(
            o,
            f,
            rotation_euler=(
                0.027 * sin(t * 1.9 + idx),
                0.117 + 0.091 * sin(t * 2.76 + idx),
                0.043 * sin(t * 1.506),
            ),
        )
        key(loose, f, rotation_euler=(0.04, 0.27 * sin(t * 2.76 + idx - 0.89), 0))


def canopy(g, idx):
    for x in (-3, 3):
        g.tube((x, -4.68, 0), (x, -4.68, 2.3), 0.057, wood, n=12)
        g.tube((x, -4.68, 2.267), (x, -2.79, 2.54), 0.051, wood)
        for h in (0.12, 2.178):
            for k in range(4):
                hoop(g, (x, -4.68, h + 0.026 * k), 0.062, 0.014, hemp, 16, 5)
        g.tube((x, -4.68, 1.85), (x, -4.19, 2.34), 0.039, timber)
    g.tube((-3.1, -4.694, 2.269), (3.1, -4.694, 2.269), 0.047, wood)
    for i in range(12):
        x = -3 + 0.5 * i
        m = silks[idx % 10] if (idx % 3 or i % 4 not in (0, 3)) else cloths[1]

        def top(u, t):
            return (
                x + 0.5 * u,
                -2.839 - 1.862 * t,
                2.575 - 0.263 * t - 0.058 * sin(pi * t) - 0.017 * sin(pi * u),
            )

        def edge(u, t):
            return (
                x + 0.5 * u,
                -4.701 - 0.044 * sin(t * pi) - 0.026 * t * cos(u * 2 * pi),
                2.312 - 0.291 * t - 0.046 * t * sin(pi * u) - 0.021 * t * cos(i),
            )

        for func in (top, edge):
            vs = [func(k / 8, j / 6) for j in range(7) for k in range(9)]
            for j in range(6):
                for k in range(8):
                    a = j * 9 + k
                    g.part(
                        [vs[a], vs[a + 9], vs[a + 10], vs[a + 1]],
                        [(0, 1, 2, 3)],
                        linen if (func == edge and j == 4) or k == 0 and i % 2 == 0 else m,
                    )
        sweep(g, [top(0, k / 8) for k in range(9)], 0.007, hemp, 5)
        sweep(g, [edge(k / 8, 1) for k in range(9)], 0.011, hemp, 5)


def merchant(g, parent, idx, sign):
    label = names[idx % 10]
    # Midday light falls on the sign above the fabric, never through the gold glyphs.
    plaque(g, parent, label, (0, -3.537, 2.971), 2.629, 0.738, sign)
    canopy(g, idx)
    for s in (-1, 1):
        x = s * 2
        g.box((x, -3.75, 0.461), (1.683, 0.817, 0.862), timber)
        g.box((x, -3.75, 0.907), (1.82, 0.935, 0.101), oak)
        for j in range(8):
            g.box((x + (j - 3.5) * 0.203, -4.174, 0.46), (0.189, 0.075, 0.708), wood)
        for h in (0.09, 0.779):
            g.box((x, -4.223, h), (1.755, 0.073, 0.089), timber)
        goods(g, x, -3.768, 0.96, idx, s, parent, sign)
        # Projected arms keep the lanterns clear of the canopy.
        g.tube((3.18 * s, -2.86, 3.182), (3.18 * s, -4.383, 3.182), 0.043, timber, n=10)
        lantern(g, 3.18 * s, -4.318, 2.704, 0.703)
    for x in (-1.016, 1.016):
        g.box((x, -2.53, 1.247), (0.127, 0.823, 2.405), timber)
        g.box((x, -2.944, 1.3), (0.128, 0.04, 2.254), wood)
        g.box((x, -2.994, 1.348), (0.037, 0.02, 1.974), oak)
    # Three short curtain drops and shelving inside the recessed doorway.
    for j in range(3):
        g.box(
            ((j - 1) * 0.595, -2.633, 2.18),
            (0.58, 0.034, 0.731 if j != 1 else 0.608),
            silks[idx % 10],
        )
        g.box(((j - 1) * 0.595, -2.657, 1.87 if j != 1 else 1.933), (0.575, 0.019, 0.026), hemp)
    for z in (0.42, 0.879, 1.352):
        g.box((0, -2.244, z), (1.99, 0.268, 0.066), wood)
        for j in range(-3, 4):
            g.lathe(
                (j * 0.244, -2.262, z + 0.033),
                [(0.076, 0), (0.095, 0.186), (0.042, 0.253), (0.047, 0.289)],
                glazes[(idx + 3 * j) % 7],
                12,
            )
    g.box((0, -3.119, 0.079), (2.108, 0.616, 0.158), brick)
    flag(g, parent, idx, label, sign)


def side_panels(g, z, k, y, idx, near):
    # Lattice window and sill on the end walls visible over the bridge.
    panel = linen if idx % 3 != 2 else cloths[8]
    g.box((k * 3.405, y, z + 1.7), (0.052, 1.13, 1.317), panel)
    for h in (0.991, 1.22, 2.18, 2.422):
        g.box((k * 3.484, y, z + h), (0.107, 1.339, 0.067), timber)
    for j in range(-4, 5):
        g.box(
            (k * 3.45, y + j * 0.139, z + 1.7),
            (0.059, 0.044, 1.424),
            wood if j % 2 == 0 else timber,
        )
    for m in (-1, 1):
        g.box((k * 3.428, y + 0.678 * m, z + 1.718), (0.192, 0.081, 1.58), timber)
        if near:
            g.box((k * 3.487, y + 0.476 * m, z + 1.605), (0.081, 0.229, 1.125), wood)
    g.box((k * 3.429, y, z + 0.921), (0.305, 1.524, 0.112), wood)
