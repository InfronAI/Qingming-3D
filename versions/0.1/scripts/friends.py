"""Two seated friends. The face, brows and hairline share a sculpted local profile."""

from hands import flesh, spline
from palette import *
from forms import hoop, cubic, sweep
from people import hair
from costume import wax, cord
from bisect import bisect

rose = mat("Lip · rosewood", "983e32", 0.52)
peach = mat("Lip · peach", "ba5542", 0.501)
flush = mat("Ear · rose clay", "c2805c", 0.622)
white = mat("Eye · shell", "ffe8c3", 0.376)
brown = mat("Eye · warm umber", "492c22", 0.303)
pupil = mat("Eye · lacquer", "1d1412", 0.167)
shine = mat("Eye · glint", "fff8ed", 0.146)
shine.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1, 0.92, 0.72, 1)
shine.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.86
jet = grain(mat("Hair · mulberry", "382320", 0.476), 273, 0.073, bump=0.00013)
satin = grain(mat("Hair · combed", "482c25", 0.529), 196, 0.081, bump=0.000105)
silhouette = mat("Hair · soot", "25191a", 0.506)
coral = mat("Coral · peach blossom", "c3523f", 0.308)
pearl = mat("Pearl", "f9e4bf", 0.245)
cap_cloth = grain(mat("Cap · black gauze", "26222a", 0.684), 570, 0.102, bump=0.000155)
cap_edge = mat("Cap · band", "3a3030", 0.459)
mark = mat("Lips · inner shadow", "632c28", 0.664)


def brush(g, path, width, m, taper=0.13, n=9):
    sweep(
        g,
        path,
        [
            width * (taper + (1 - taper) * sin(pi * k / (len(path) - 1)) ** 0.623)
            for k in range(len(path))
        ],
        m,
        n,
    )


def cap(g):
    # Folded cap with a bound band, two slender tails and a small jade plaque.
    profile = [
        (0.086, 0.074),
        (0.124, 0.073),
        (0.13, 0.077),
        (0.131, 0.092),
        (0.129, 0.105),
        (0.119, 0.144),
        (0.107, 0.171),
        (0.094, 0.185),
        (0.076, 0.191),
        (0.043, 0.194),
        (0.004, 0.193),
    ]

    def on(r, z, a):
        t = ease((z - 0.104) / 0.084)
        return V(
            (
                -0.013 + r * cos(a) - 0.012 * t,
                0.951 * r * sin(a),
                z + 0.008 * t * cos(a) - 0.004 * t * cos(2 * a),
            )
        )

    for rows, m in (
        (spline(profile, 4), cap_cloth),
        ([(0.129, 0.078), (0.132, 0.079), (0.1322, 0.097), (0.131, 0.099)], cap_edge),
    ):
        g.rings([[on(r, z, k * tau / 96) for k in range(96)] for r, z in rows], m, False)
    for z in (0.08, 0.097):
        sweep(g, [on(0.1321, z, k * tau / 96) for k in range(97)], 0.00113, ink, 8)
    for s in (-1, 1):
        for a in (0.36, 1.88):
            sweep(
                g,
                [on(r + 0.00078, z, s * a) for r, z in spline(profile[4:-1], 4)],
                0.00119,
                cap_edge,
                8,
            )
        pts = cubic(
            (-0.108, 0.039 * s, 0.113),
            (-0.14, 0.109 * s, 0.111),
            (-0.173, 0.212 * s, 0.119),
            (-0.193, 0.272 * s, 0.143),
            25,
        )
        rows = []
        for i, p in enumerate(pts):
            t = i / (len(pts) - 1)
            w = 0.0155 + 0.0023 * sin(4 * t) - 0.00168 * t
            rows.append(
                [p + V((0.0036 * cos(a), 0, w * sin(a))) for a in (j * tau / 20 for j in range(20))]
            )
        g.rings(rows if s < 0 else rows[::-1], cap_cloth)
        for k in (-1, 1):
            sweep(g, [row[5 if k > 0 else 15] for row in rows], 0.00121, cap_edge, 6)
        g.ball(pts[-1], (0.0045, 0.0063, 0.0128), cap_edge, 16, 10)
    g.ball((0.12, 0, 0.09), (0.004, 0.0165, 0.0116), cord, 24, 14)
    g.ball((0.123, 0, 0.09), (0.0039, 0.0123, 0.0087), wax, 24, 14)


def coiffure(g, male):
    def lock(a, t, inset=0):
        # Front hairline, tapered temples and a lower back at the nape.
        border = 0.002 + 0.094 * cos(a) - 0.014 * exp(-((sin(a) * 4.1) ** 2)) * max(0, cos(a))
        border -= 0.043 * exp(-(((abs(math.remainder(a, tau)) - 1.14) / 0.155) ** 2))
        phi0 = math.asin((border - 0.018) / 0.165)
        phi = mix(phi0, pi / 2 - 0.0031, t)
        turn = a + sin(a) * 0.386 * sin(t * pi)
        w = cos(phi) * (1 - inset)
        return V(
            (
                -0.019 + 0.142 * w * cos(turn) - 0.005 * t,
                0.116 * w * sin(turn),
                0.018 + 0.165 * sin(phi),
            )
        )

    rows = [
        [lock(i * tau / 124, t, h) for i in range(124)]
        for t, h in [(0.026, 0.26), (-0.008, 0.045), (0, 0.014)]
    ]
    rows.extend([[lock(i * tau / 124, t / 37) for i in range(124)] for t in range(38)])
    g.rings(rows, hair)
    for j in range(103):
        a = tau * j / 103 + 0.007 * sin(j * 7.22)
        pts = [lock(a, 0.005 + 0.945 * k / 32, -0.00179) for k in range(33)]
        brush(
            g,
            pts,
            0.00146 if j % 3 else 0.00101,
            [jet, silhouette, silhouette, jet, satin][j % 5],
            0.079,
            6,
        )
    if male:
        cap(g)
        return
    # Wrapped chignon. Grooves return into the bun instead of ending in free space.
    center = V((-0.068, 0, 0.157))
    g.ball(center, (0.077, 0.082, 0.073), hair, 48, 32)
    for j in range(50):
        pts = []
        for i in range(32):
            t = i / 31
            a = j * tau / 50 + t * 1.26
            b = -1.11 + 2.615 * t
            pts.append(
                center + V((0.077 * cos(a) * cos(b), 0.082 * sin(a) * cos(b), 0.073 * sin(b)))
            )
        brush(g, pts, 0.00247, [silhouette, jet, jet, satin][j % 4], n=7)
    shaft = [(-0.102, -0.112, 0.145), (-0.064, 0.116, 0.198)]
    sweep(g, shaft, [0.00187, 0.0033], gilt, 12)
    g.ball(shaft[-1], (0.006, 0.008, 0.006), gilt, 16, 9)
    for i, (x, y, z, r) in enumerate(
        [
            (-0.064, 0.083, 0.177, 0.021),
            (-0.103, 0.075, 0.146, 0.0122),
            (-0.026, 0.074, 0.191, 0.0092),
        ]
    ):
        for k in range(6):
            a = tau * k / 6 + i
            g.ball(
                (x + r * cos(a), y, z + r * sin(a)),
                (0.863 * r, 0.41 * r, 0.574 * r),
                pearl if i else coral,
                23,
                12,
                (0, -a, 0),
            )
            if not i:
                g.ball(
                    (x + r * 0.97 * cos(a), y + 0.007, z + r * 0.97 * sin(a)),
                    (0.31 * r, 0.00177, 0.087 * r),
                    peach,
                    10,
                    7,
                    (0, -a, 0),
                )
        g.ball((x, y + r * 0.35, z), (r * 0.597, 0.0072, r * 0.59), gilt, 20, 13)
        g.ball(
            (x, y + r * 0.58, z), (r * 0.385, 0.0057, r * 0.38), pearl if not i else coral, 20, 13
        )


def pendants(head, offset):
    for k in (-1, 1):
        g = Mesh()
        hoop(g, (0, 0, -0.0101), 0.0101, 0.00172, gilt, 27, 8, "Y")
        g.ball((0, 0, -0.021), (0.0041,) * 3, gilt, 16, 9)
        g.lathe(
            (0, 0, -0.0417),
            [(0.001, 0), (0.004, 0.002), (0.00574, 0.0072), (0.0048, 0.012), (0.0023, 0.019)],
            wax,
            24,
        )
        drop = g.out("Jade earring", (-0.014, 0.115 * k, -0.034), head)
        for f in range(-4, 150, 2):
            key(
                drop,
                f - offset,
                rotation_euler=(
                    k * 0.075,
                    -0.102 - 0.047 * sin(f * 0.167 + 0.7 * k) - 0.048 * cos(f * 0.085),
                    0.178 * k,
                ),
            )
    g = Mesh()
    for k in range(3):
        x = 0.0071 * (k - 1)
        length = 0.124 - 0.022 * k
        top = (x, 0, 0)
        bottom = (x, 0, -length)
        g.tube(top, bottom, 0.000647, gilt, n=9, smooth=True)
        for i in range(1, 10):
            g.ball((x, 0, -length * i / 10), (0.00171,) * 3, gilt if i % 3 else pearl, 10, 6)
        g.ball(bottom, (0.00342, 0.00327, 0.00637), coral if k == 1 else wax, 16, 10)
    strand = g.out("Blossom · pendants", (-0.064, 0.116, 0.198), head)
    for f in range(-4, 150, 2):
        key(
            strand,
            f - offset,
            rotation_euler=(
                0.031 + 0.071 * sin(f * 0.157),
                -0.126 - 0.087 * cos(f * 0.177) - 0.04 * sin(f * 0.088),
                0.12,
            ),
        )


def portrait(parent, side, offset):
    male = side < 0
    g = Mesh()
    # (height, anterior extent, posterior extent, half breadth). The nose, chin,
    # eye sockets and cheeks are deformations of this same closed surface.
    profile = list(
        spline(
            [
                (-0.126, 0.051, -0.046, 0.009),
                (-0.123, 0.076, -0.027, 0.027),
                (-0.114, 0.089, 0.014, 0.05),
                (-0.091, 0.097, 0.067, 0.075),
                (-0.067, 0.102, 0.093, 0.09),
                (-0.042, 0.108, 0.108, 0.099),
                (-0.018, 0.111, 0.118, 0.104),
                (0.007, 0.111, 0.122, 0.105),
                (0.039, 0.112, 0.124, 0.104),
                (0.078, 0.099, 0.11, 0.095),
                (0.12, 0.068, 0.09, 0.062),
                (0.146, 0.008, 0.041, 0.021),
                (0.15, -0.009, 0.024, 0.008),
            ],
            8,
        )
    )
    levels = [p[0] for p in profile]

    def relief(y, z):
        def curve(h, depth, w, span):
            return depth * exp(-(((h - z) / span) ** 2) - (y / w) ** 2)

        bridge = curve(-0.003, 0.0117, 0.0132, 0.035)
        tip = curve(-0.021, 0.0121 if male else 0.0096, 0.012, 0.0105)
        pad = 0.00336 * exp(-(((abs(y) - 0.055) / 0.026) ** 2) - ((z + 0.029) / 0.023) ** 2)
        socket = 0.0034 * exp(-(((abs(y) - 0.043) / 0.023) ** 2) - ((z - 0.004) / 0.015) ** 2)
        return bridge + tip + pad - socket + curve(-0.056, 0.0045, 0.032, 0.019)

    def surface(y, z, above=0):
        k = min(len(levels) - 1, max(1, bisect(levels, z)))
        a, b = profile[k - 1], profile[k]
        t = (z - a[0]) / (b[0] - a[0])
        front, back, w = [mix(j, l, t) for j, l in zip(a[1:], b[1:])]
        d = sqrt(max(0, 1 - (y / w) ** 2))
        return V(((front - back) * 0.5 + (front + back) * 0.5 * d + relief(y, z) * d + above, y, z))

    def form(sec, a):
        z, fr, bk, w = sec
        y = w * sin(a)
        return ((fr - bk) * 0.5 + (fr + bk) * cos(a) * 0.5 + relief(y, z) * max(0, cos(a)), y, z)

    g.rings([[form(section, tau * j / 164) for j in range(164)] for section in profile], flesh)
    for k in (-1, 1):
        g.ball((-0.02, k * 0.102, -0.009), (0.0191, 0.0153, 0.0311), flesh, 32, 19)
        g.ball((-0.0182, k * 0.112, -0.007), (0.0092, 0.0067, 0.0176), flush, 22, 14)
        brush(
            g,
            cubic(
                (-0.011, 0.117 * k, 0.005),
                (-0.023, 0.121 * k, 0.016),
                (-0.029, 0.121 * k, 0.003),
                (-0.021, 0.119 * k, -0.016),
                14,
            ),
            0.00286,
            flesh,
        )
        if not male:
            g.ball((-0.014, 0.114 * k, -0.032), (0.00471,) * 3, gilt, 16, 11)
        g.ball(
            surface(0.0085 * k, -0.027, 0.00035),
            (0.00118, 0.00377, 0.00126),
            flush,
            14,
            8,
            (0, 0, 0.714 * k),
        )
    coiffure(g, male)
    if male:
        # Two brushed moustache halves and a tapered beard under the chin.
        for k in (-1, 1):
            for j in range(7):
                pts = []
                for i in range(15):
                    t = i / 14
                    y = k * (0.0013 + 0.038 * t)
                    z = -0.0388 - 0.00136 * j - 0.006 * sin(pi * t) + 0.002 * t
                    pts.append(surface(y, z, 0.0028 + 0.003 * sin(t * pi)))
                brush(g, pts, 0.00283, [hair, jet, silhouette][j % 3])
        for j in range(-15, 16):
            t = j / 15
            start = surface(0.037 * t, -0.091 + 0.0059 * t * t)
            pts = cubic(
                start,
                (0.096, 0.032 * t, -0.111),
                (0.101, 0.026 * t, -0.132),
                (0.117 - 0.009 * t * t, 0.019 * t, -0.176 + 0.042 * t * t),
                19,
            )
            brush(g, pts, 0.00475, [hair, jet, silhouette][j % 3], 0.18)
    head = g.out(
        "Gaze · scholar" if male else "Gaze · hostess", (0.022, 0, 1.574 if male else 1.561), parent
    )
    if not male:
        pendants(head, offset)
    features(head, male, offset, surface)
    return head


def features(head, male, offset, surface):
    g = Mesh()
    line = hair if male else silhouette
    eyelids = []
    brows = []
    eyes = []
    for s in (-1, 1):
        y0 = 0.0425 if male else 0.0412
        z0 = 0.0055
        width = 0.01814 if male else 0.01881
        height = 0.00712 if male else 0.00778

        def edge(t, u):
            arc = max(0, 1 - t * t) ** 0.805
            return surface(
                (y0 + width * t) * s,
                z0 + 0.0027 * t + height * arc * (0.192 + u),
                0.00091 + 0.0036 * arc * (1 - u * u),
            )

        a0 = len(g.verts)
        for j in range(32):
            pts = [edge(t, u / 6) for t in [j / 16 - 1, (j + 1) / 16 - 1] for u in range(-6, 7)]
            quads = [(i, i + 13, i + 14, i + 1) for i in range(12)]
            g.part(pts, quads if s > 0 else [tuple(reversed(q)) for q in quads], white, True)
        eyelids.append((a0, len(g.verts)))
        a0 = len(g.verts)
        cy = s * (y0 - 0.0042)
        point = surface(cy, z0 + 0.00077, 0.0043)
        g.ball(point, (0.00286, 0.00812, height * 1.026), brown, 31, 20, (0, 0, 0.382 * s))
        g.ball(
            point + V((0.0021, 0.0004 * s, 0)),
            (0.00142, 0.00591, height * 0.852),
            pupil,
            25,
            16,
            (0, 0, 0.382 * s),
        )
        g.ball(point + V((0.00334, 0, 0.00249)), (0.00126,) * 3, shine, 13, 9)
        eyes.append((a0, len(g.verts)))
        a0 = len(g.verts)
        brush(
            g,
            [edge(i / 20 - 1, 0.95) for i in range(41)],
            0.00216 if male else 0.00252,
            line,
            0.188,
        )
        brush(g, [edge(i / 20 - 1, -0.968) for i in range(41)], 0.00081, flush, 0.077)
        if not male:
            brush(
                g,
                cubic(
                    edge(0.6, 0.95),
                    edge(0.83, 1),
                    surface(0.0615 * s, 0.0098, 0.00089),
                    surface(0.065 * s, 0.013, 0.00091),
                    9,
                ),
                0.00132,
                line,
            )
        eyelids.append((a0, len(g.verts)))
        a0 = len(g.verts)
        brow = [
            surface(
                s * (0.0186 + 0.048 * t),
                0.028 + 0.00622 * sin(t * pi) + t * (0.0034 if male else -0.0026),
                0.00152,
            )
            for t in [i / 29 for i in range(30)]
        ]
        brush(g, brow, 0.0036 if male else 0.00274, line, 0.105)
        brows.append((a0, len(g.verts)))
    mouth = len(g.verts)
    w = 0.0265 if male else 0.025

    def lip(t, dz, lift):
        z = (
            -0.0611
            + 0.0042 * t * t
            + (0.0013 * sin(1.6 * abs(t) * pi) if dz > 0 else 0)
            + dz * (1 - t * t)
        )
        return surface(w * t, z, lift)

    for dz, r, material, lift in [
        (0.00225, 0.00279, rose, 0.0015),
        (-0.00268, 0.0032, peach, 0.00132),
        (0, 0.00111, mark, 0.00404),
    ]:
        brush(
            g,
            [lip(i / 22 - 1, dz, lift) for i in range(45)],
            r if not male else 0.85 * r,
            material,
            0.047,
        )
    o = g.out("Expression", parent=head)
    o.shape_key_add(name="Attentive")
    blink = o.shape_key_add(name="Blink", from_mix=False)
    for a, b in eyelids + eyes:
        for i in range(a, b):
            v = blink.data[i]
            y = abs(v.co.y)
            t = (y - y0) / width
            dz = v.co.z - z0
            v.co.z = z0 - 0.0023 + 0.0036 * t * t + 0.0017 * t + dz * 0.119
            v.co.x -= 0.00246 if (a, b) in eyes else 0.0
    for center in [28, 93, 136] if male else [14, 59, 121]:
        for delta, value in [
            (-4, 0),
            (-2, 0.28),
            (-1, 0.86),
            (0, 1),
            (1, 0.839),
            (3, 0.176),
            (5, 0),
        ]:
            key(blink, center + delta - offset, value=value)
    smile = o.shape_key_add(name="Smile", from_mix=False)
    for i in range(mouth, len(g.verts)):
        v = smile.data[i]
        t = abs(v.co.y) / w
        v.co.z += 0.00724 * t**1.81 - 0.00105
        v.co.y *= 1.13
        v.co.x -= 0.00049 * t
    for start, end in brows:
        for i in range(start, end):
            v = smile.data[i]
            v.co.z += 0.0034 * ease((0.059 - abs(v.co.y)) / 0.038)
    for start, end in eyelids + eyes:
        for i in range(start, end):
            v = smile.data[i]
            v.co.z = 0.0068 + (v.co.z - 0.0059) * 0.858
    for beat, value in [
        (0, 0.08),
        (16, 0.06),
        (42, 0.973),
        (64, 0.814),
        (98, 0.953),
        (114, 1),
        (146, 0.641),
    ]:
        key(smile, beat + (2 if male else -2) - offset, value=value)
    gaze = o.shape_key_add(name="Follow tea", from_mix=False)
    for a, b in eyes:
        for i in range(a, b):
            v = gaze.data[i]
            v.co.z -= 0.00184
            v.co.y *= 0.962
            v.co.x += 0.0004
    for beat, value in [
        (0, 1),
        (17, 0.75),
        (31, 0.036),
        (57, 0),
        (79, 0.87),
        (108, 1),
        (119, 0.077),
        (146, 0.462),
    ]:
        key(gaze, beat + (2 if male else -2) - offset, value=value)
