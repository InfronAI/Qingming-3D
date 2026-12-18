"""A quiet private room. Incised woodwork, glowing paper and an original ink landscape."""

from macro import *
from architecture import lantern, sign
from textile import fabric
from forms import cord
from costume import wax

walnut = grain(mat("Walnut · red polish", "5d3023", 0.405), 11, 0.39, (0.68, 21, 28), 0.00061)
edge = grain(mat("Elm · rubbed edge", "bb7f49", 0.431), 13, 0.235, (0.96, 15, 9), 0.00047)
gold_line = mat("Gilt line", "c9904e", 0.37, 0.243)
silk_line = mat("Hanging cord", "6d4030", 0.578)
black_lacquer = grain(mat("Chair · black lacquer", "42231c", 0.377), 13, 0.241, bump=0.00061)


def dining_room():
    walls()
    table_and_chairs()
    landscape_scroll()
    light_room()
    from service import tea_service

    tea_service()


def walls():
    g = Mesh()
    screen = grain(mat("Silk screen", "d9b689", 0.781), 186, 0.113, (1.7, 1, 2.1), 0.00034)
    shader = screen.node_tree.nodes["Principled BSDF"]
    shader.inputs["Emission Color"].default_value = (1, 0.61, 0.26, 1)
    shader.inputs["Emission Strength"].default_value = 0.287
    g.box((0, 0.849, 0.416), (9, 0.11, 4), walnut)
    g.box((0, 0.722, 0.416), (9, 0.14, 1.193), screen)
    # Lattice bands alternate wide openings with a smaller stepped pattern.
    for j in range(-9, 10):
        x = 0.286 * j
        for k in (-1, 1):
            g.box((x + 0.13 * k, 0.63, 0.423), (0.015, 0.026, 0.993), walnut)
            for z in (0.049, 0.732):
                inset = 0.081 if z < 0.1 else -0.081
                pts = [
                    (x + 0.125 * k, 0.628, z),
                    (x + 0.052 * k, 0.628, z),
                    (x + 0.052 * k, 0.628, z + inset * 0.66),
                    (x + 0.008 * k, 0.628, z + inset * 0.66),
                    (x + 0.008 * k, 0.628, z + inset),
                ]
                for a, b in zip(pts, pts[1:]):
                    g.beam(a, b, 0.0117, walnut)
                g.box(
                    (x + 0.081 * k, 0.629, z + inset * 0.69),
                    (0.036, 0.021, 0.036),
                    wood,
                    (0, pi / 4, 0),
                )
                g.box(
                    (x + 0.081 * k, 0.617, z + inset * 0.69),
                    (0.023, 0.006, 0.023),
                    gold_line,
                    (0, pi / 4, 0),
                )
        for k in (-1, 1):
            g.box((x + 0.057 * k, 0.634, 0.389), (0.0082, 0.018, 0.499), timber)
        for z in (0.036, 0.131, 0.146, 0.636, 0.65, 0.747):
            g.box((x, 0.613, z), (0.286, 0.018, 0.011), walnut)
        for k in (-1, 0, 1):
            g.box((x + 0.059 * k, 0.638, 0.829), (0.0082, 0.018, 0.157), walnut)
    for z in (-0.088, 0.892, 1.108):
        g.box((0, 0.602, z), (5.7, 0.151, 0.102), walnut)
        for k in (-1, 1):
            g.box((0, 0.52, z + 0.036 * k), (5.7, 0.015, 0.0097), edge)
    g.box((0, 0.667, -0.436), (5.7, 0.082, 0.654), walnut)
    for x in (-1.52, -0.975, 0.975, 1.52):
        g.tube((x, 0.53, -0.769), (x, 0.53, 1.93), 0.058, red, n=44, smooth=True)
        for z in (-0.086, 0.72, 0.765, 0.933, 1.05):
            g.lathe(
                (x, 0.53, z),
                [(0.059, 0), (0.062, 0.004), (0.062, 0.017), (0.059, 0.02)],
                gold_line,
                40,
            )
        for i in range(3):
            g.box(
                (x, 0.44, 0.814 + 0.065 * i),
                (0.16 + 0.125 * i, 0.184 + 0.056 * i, 0.062),
                [walnut, wood, walnut][i],
            )
    g.box((0, 0, -0.773), (11, 6, 0.08), dark_board)
    g.out("Private room", bevel=0.00145)
    g = Mesh()
    for x in (-0.397, 0.397):
        g.box((x, 0.428, 1.014), (0.064, 0.405, 0.058), walnut)
        g.ball((x, 0.22, 1.013), (0.021, 0.012, 0.021), gold_line, 20, 13)
        g.tube((x, 0.271, 0.981), (x, 0.271, 1.016), 0.0047, silk_line, n=10)
        lantern(g, x, 0.271, 0.794, 0.282)
    g.out("Silk lanterns")


def table_and_chairs():
    # The top of the planks defines the zero plane used by the hands and dishes.
    g = Mesh()
    for i in range(-4, 5):
        g.box(
            (0, i * 0.1, -0.027),
            (0.878, 0.09972, 0.054),
            [board, dark_board, board, sapwood, board][i % 5],
        )
    for s in (-1, 1):
        g.box((s * 0.412, 0, -0.074), (0.044, 0.887, 0.042), walnut)
        g.box((0, 0.429 * s, -0.089), (0.871, 0.039, 0.087), walnut)
        for z in (-0.065, -0.102):
            g.box((0, 0.448 * s, z), (0.878, 0.007, 0.005), gold_line)
        for t in (-1, 1):
            g.box((s * 0.394, t * 0.39, -0.39), (0.068, 0.069, 0.687), walnut)
            g.box((s * 0.394, t * 0.39, -0.691), (0.077, 0.078, 0.052), edge)
            for k in (0.084, 0.113, 0.142):
                g.box(
                    ((0.448 - k) * t, 0.449 * s, -0.082),
                    (0.017, 0.003, 0.017),
                    edge,
                    (0, pi / 4, 0),
                )
    g.out("Elm table", bevel=0.00182)

    for s in (-1, 1):
        g = Mesh()
        x, y = s * 0.716, 0.062
        g.box((x, y, -0.305), (0.498, 0.553, 0.056), black_lacquer)
        g.box((x, y, -0.278), (0.461, 0.514, 0.014), edge)
        g.box((x, y, -0.349), (0.423, 0.456, 0.066), walnut)
        back = x + s * 0.252
        for t in (-1, 1):
            for k in (-1, 1):
                leg = (x + 0.206 * t, y + k * 0.232)
                g.lathe(
                    (*leg, -0.733),
                    [
                        (0.032, 0),
                        (0.034, 0.009),
                        (0.028, 0.061),
                        (0.025, 0.352),
                        (0.036, 0.37),
                        (0.037, 0.424),
                    ],
                    black_lacquer,
                    22,
                )
            g.box((x, y + t * 0.232, -0.623), (0.44, 0.034, 0.048), walnut)
            p0 = (back - 0.038 * s, y + 0.229 * t, -0.313)
            top = (back + 0.017 * s, y + 0.224 * t, 0.357)
            g.tube(p0, top, 0.024, black_lacquer, 0.022, 24, True)
            g.ball(top, (0.024, 0.024, 0.028), black_lacquer, 20, 12)
            for z in (-0.117, 0.203, 0.312):
                a = (z + 0.313) / 0.67
                p = V(p0).lerp(V(top), a)
                hoop(g, p, 0.0239, 0.00191, gold_line, 26, 7)
        for z in (0.183, 0.24, 0.319):
            pts = []
            for k in range(33):
                u = k / 16 - 1
                pts.append(
                    (back + s * (0.061 * (1 - u * u) + 0.013), y + 0.269 * u, z + 0.016 * u * u)
                )
            sweep(g, pts, 0.022 if z > 0.3 else 0.0128, black_lacquer, 18)
        for i in (-2, -1, 0, 1, 2):
            g.tube(
                (back - s * 0.018, y + i * 0.068, -0.296),
                (back + s * 0.066, y + i * 0.068, 0.233),
                0.014,
                walnut,
                n=18,
                smooth=True,
            )
        g.out("Carved chair", bevel=0.00138)


def light_room():
    sun = S.objects.get("Morning")
    sun.data.energy = 2.421
    sun.data.angle = 0.257
    bg = S.world.node_tree.nodes["Background"]
    bg.inputs[1].default_value = 0.566

    def area(name, p, target, watts, size, color):
        light = bpy.data.lights.new(name, "AREA")
        light.energy = watts
        light.shape = "DISK"
        light.size = size
        light.color = color
        obj(name, light, p, r=(V(target) - V(p)).to_track_quat("-Z", "Y").to_euler())

    area("Warm rim", (-0.134, 0.378, 1.144), (0, 0.035, 0.405), 26.7, 0.66, (1, 0.705, 0.431))
    area("Front bounce", (0.34, -1.306, 0.868), (0, 0.022, 0.393), 22.6, 1.132, (0.937, 0.943, 1))
    area("Open casement", (-1.36, -0.557, 1.169), (0, 0, 0.475), 37.6, 0.89, (1, 0.884, 0.742))
    for x in (-0.396, 0.396):
        o = bpy.data.lights.new("Lantern glow", "POINT")
        o.energy = 0.813
        o.color = (1, 0.336, 0.078)
        o.shadow_soft_size = 0.135
        obj("Lantern glow", o, (x, 0.242, 0.714))
    highlights()
    window = S.objects["Window · reflected lattice"]
    window.location = (0.189, -0.164, 0.388)
    window.scale = (1.613, 1.0, 1.65)
    m = window.data.materials[0]
    m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.84


def landscape_scroll():
    """A hand-built river painting. Pigment layers are spaced a fraction of a mm."""
    scroll = fabric(cloths[0])
    cream = grain(mat("Xuan · fibre", "ebd4ac", 0.912), 315, 0.079, (0.84, 1, 1.92), 0.000164)
    g = Mesh()
    g.box((0, 0.558, 0.444), (0.464, 0.017, 0.765), scroll)
    g.box((0, 0.548, 0.442), (0.389, 0.005, 0.613), cream)
    for k in (-1, 1):
        for w in (0.198, 0.221):
            g.box((k * w, 0.545, 0.443), (0.00207, 0.002, 0.739), gold_line)
        for j in range(33):
            z = 0.093 + 0.0218 * j
            g.box(
                (k * 0.209, 0.546, z),
                (0.0082, 0.003, 0.0082),
                gold_line if j % 3 else wax,
                (0, pi / 4, 0),
            )
    for z in (0.061, 0.826):
        g.tube((-0.258, 0.557, z), (0.258, 0.557, z), 0.0149, black_lacquer, n=36, smooth=True)
        for s in (-1, 1):
            g.tube(
                (s * 0.239, 0.557, z), (s * 0.261, 0.557, z), 0.01594, gold_line, n=25, smooth=True
            )
            g.tube(
                (s * 0.261, 0.557, z),
                (s * 0.272, 0.557, z),
                0.0188,
                black_lacquer,
                n=25,
                smooth=True,
            )
            g.tube((s * 0.272, 0.557, z), (s * 0.277, 0.557, z), 0.0128, wax, n=25, smooth=True)
    for z in (0.106, 0.124, 0.76, 0.779):
        g.box((0, 0.546, z), (0.396, 0.0027, 0.0021), gold_line)
    for s in (-1, 1):
        g.tube((s * 0.172, 0.541, 0.827), (0, 0.507, 0.913), 0.0027, silk_line, n=10, smooth=True)
    g.ball((0, 0.503, 0.914), (0.013, 0.011, 0.013), gold_line, 20, 12)
    g.out("Brocade hanging", bevel=0.00067)
    rng = random.Random(1099)
    paint = Mesh()
    tones = [
        mat("Wash " + str(j), c, 0.89)
        for j, c in enumerate(
            ["d2c4a6", "b6b49b", "939f88", "748d7c", "566f66", "3d554d", "273f3b", "283534"]
        )
    ]
    cinnabar = mat("Chop · cinnabar", "b74227", 0.791)
    vermilion = mat("Rising sun", "cc5838", 0.803)
    river = mat("Wash · water", "bdc1a3", 0.857)
    gap = 0.000059

    def flat(j, x, z):
        return (x, 0.54529 - gap * j, z)

    def form(j, pts, m):
        paint.part([flat(j, *p) for p in pts], [tuple(range(len(pts)))], m)

    def stroke(j, pts, r, m):
        n = len(pts)
        verts = []
        for i, (x, z) in enumerate(pts):
            a = pts[max(0, i - 1)]
            b = pts[min(n - 1, i + 1)]
            d = math.hypot(b[0] - a[0], b[1] - a[1])
            w = r * (0.103 + 0.897 * sin(i * pi / (n - 1)) ** 0.544) / max(0.00001, d)
            for k in [-1, 1]:
                verts.append(flat(j, x - (b[1] - a[1]) * w * k, z + (b[0] - a[0]) * w * k))
        paint.part(verts, [(i, i + 2, i + 3, i + 1) for i in range(0, 2 * n - 2, 2)], m)

    def ledge(j, x, y, width, r, m):
        stroke(
            j,
            [(x - width, y), (x - 0.36 * width, y), (x + 0.37 * width, y + 0.0005), (x + width, y)],
            r,
            m,
        )

    def disk(j, x, z, r, m):
        form(j, [(x + r * cos(t), z + r * sin(t)) for t in [i * tau / 80 for i in range(80)]], m)

    disk(0, -0.074, 0.621, 0.0377, vermilion)
    for j in range(5):
        ledge(
            1,
            -0.079 + 0.044 * sin(3.897 * j),
            0.597 + 0.0042 * j,
            0.067 + 0.013 * sin(1.43 * j),
            0.00079,
            cream,
        )
    # Receding ranges separated by thin streaks of unpainted mist.
    for j in range(4):

        def mountain(u):
            return (
                0.497
                - 0.0579 * j
                + 0.072 * abs(u) ** 1.1
                + 0.036 * sin(u * 5 - j * 0.9 + 0.57)
                + 0.021 * sin(u * 13 + j * 3)
                + 0.0063 * sin(u * 48 + 1.8 * j)
                + 0.0041 * cos(u * 117 - j)
                + 0.00131 * sin(u * 375)
            )

        pts = [(0.181 * u, mountain(u)) for u in [i / 162 - 1 for i in range(325)]]
        for a, b in zip(pts, pts[1:]):
            form(3 + 3 * j, [(a[0], 0.223), (b[0], 0.223), b, a], tones[j])
        stroke(4 + 3 * j, pts, 0.000921, tones[j + 1])
        for k in range(16):
            x = rng.uniform(-0.139, 0.144)
            z = 0.449 - 0.054 * j + rng.uniform(-0.005, 0.02)
            ledge(
                5 + 3 * j,
                x,
                z,
                rng.uniform(0.007, 0.038),
                rng.uniform(0.00037, 0.00176),
                cream if k % 5 else tones[j + 1],
            )
    form(17, [(-0.181, 0.167), (0.181, 0.167), (0.181, 0.339), (-0.181, 0.339)], river)
    for i in range(131):
        x = rng.uniform(-0.149, 0.149)
        z = rng.uniform(0.175, 0.336)
        ledge(
            18,
            x,
            z,
            rng.uniform(0.0027, 0.029),
            rng.uniform(0.00029, 0.00087),
            [cream, tones[1], tones[2]][i % 3],
        )
    for side in (-1, 1):
        pts = [
            (x * side, z)
            for x, z in [
                (0.035, 0.265),
                (0.105, 0.312),
                (0.156, 0.365),
                (0.181, 0.371),
                (0.181, 0.213),
                (0.139, 0.217),
                (0.085, 0.238),
            ]
        ]
        form(19, pts, tones[4])
        for k in range(43):
            u = rng.uniform(0.091, 0.176)
            x = u * side
            z = 0.244 + 0.877 * (u - 0.091) + rng.uniform(-0.011, 0.013)
            height = rng.uniform(0.014, 0.043)
            stroke(
                20,
                [(x, z), (x - 0.0003, z + height * 0.59), (x + 0.00063, z + height)],
                0.00091,
                tones[6],
            )
            for level in range(5):
                ledge(
                    21,
                    x,
                    z + height * (0.94 - 0.081 * level),
                    0.004 + 0.00087 * level,
                    0.00184,
                    tones[5 + int(k % 4 == 0)],
                )
    # The same tower and arched span seen from the river.
    for i in range(5):
        z = 0.363 + 0.0215 * i
        x = -0.145
        w = 0.0161 - 0.00138 * i
        form(22, [(x - w, z), (x + w, z), (x + w, z + 0.0215), (x - w, z + 0.0215)], tones[5])
        for k in range(-1, 2):
            ledge(23, x + w * k * 0.57, z + 0.008, 0.0022, 0.0043, tones[2])
        form(
            24,
            [
                (x - w * 1.6, z + 0.018),
                (x - w * 0.6, z + 0.028),
                (x + w * 0.6, z + 0.028),
                (x + w * 1.6, z + 0.018),
            ],
            tones[7],
        )
        stroke(
            25,
            [(x - 1.8 * w, z + 0.0215), (x, z + 0.0167), (x + 1.8 * w, z + 0.0215)],
            0.00176,
            tones[7],
        )
    stroke(26, [(-0.145, 0.477), (-0.145, 0.486), (-0.145, 0.509)], 0.00173, tones[7])
    for dz, width in [(0, 0.00423), (0.012, 0.00145), (-0.0083, 0.00183)]:
        stroke(
            26,
            [(0.128 * t, 0.298 + dz - 0.0584 * t * t) for t in [k / 64 - 1 for k in range(129)]],
            width,
            tones[6],
        )
    for j in range(-10, 11):
        t = j / 11
        z = 0.298 - 0.0584 * t * t
        stroke(
            27, [(0.128 * t, z - 0.009), (0.128 * t, z), (0.128 * t, z + 0.014)], 0.00121, tones[6]
        )
    for x, z, w in [(-0.036, 0.209, 0.038), (0.053, 0.184, 0.0237)]:
        form(
            28,
            [
                (x - w, z + 0.005),
                (x + w, z + 0.004),
                (x + w * 0.76, z - 0.0032),
                (x - w * 0.729, z - 0.003),
            ],
            tones[6],
        )
        stroke(
            29,
            [
                (x - w * 0.61, z + 0.005),
                (x - w * 0.312, z + 0.021),
                (x + w * 0.385, z + 0.018),
                (x + w * 0.612, z + 0.006),
            ],
            0.00374,
            tones[5],
        )
        stroke(
            29,
            [(x + w * 0.92, z - 0.006), (x + w * 0.66, z + 0.012), (x + w * 0.54, z + 0.031)],
            0.00138,
            tones[6],
        )
        ledge(30, x, z - 0.009, w * 1.321, 0.00108, tones[3])
    for x, z, w in [
        (0.001, 0.674, 0.015),
        (0.027, 0.658, 0.01),
        (-0.017, 0.695, 0.0083),
        (-0.124, 0.65, 0.012),
    ]:
        for k in (-1, 1):
            stroke(
                31,
                [(x, z), (x + 0.53 * k * w, z + w * (0.426 + 0.2 * k)), (x + k * w, z + 0.27 * w)],
                0.0013,
                tones[6],
            )
    for i, ch in enumerate("汴水一日"):
        glyph = sign(None, ch, (0.122, 0.5425, 0.689 - 0.047 * i), 0.042)
        glyph.data.materials[0] = tones[7]
        glyph.scale.z = 0.009
        glyph.visible_shadow = False
    form(31, [(0.11, 0.495), (0.134, 0.495), (0.134, 0.519), (0.11, 0.519)], cinnabar)
    for k in (0, 1):
        x = 0.114 + k * 0.01
        stroke(
            32,
            [
                (x, 0.515),
                (x + 0.006, 0.515),
                (x + 0.006, 0.499),
                (x, 0.499),
                (x, 0.51),
                (x + 0.004, 0.51),
            ],
            0.00081,
            cream,
        )
    art = paint.out("River · ink on paper")
    art.visible_shadow = False
