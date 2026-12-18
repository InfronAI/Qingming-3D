"""Early growth at the river margin. S01/S08 inform broken outlines, heavy
pollard cuts, fine ascending twigs and short newly green trailing branches.
The outer twigs use pairs of relative keys so that gusts travel through them.
"""

from paint import *
from functools import lru_cache

r = Random(23011)
U = r.uniform
VZ = V((0, 0, 1))
RIND = family(
    "Scree & bark",
    "46382e 514235 67533a",
    lambda k, c: texture(mat(k, c), (0.81, 3.7, 1.8), 6, 0.49, 0.009, 3),
)
WILLOW = family("Willow leaf", "727937 748039 929544 879644 a1a54e 868a41 9ca556 666930 77813b")
BLOSSOM = family("Pear blossom", "efdfc1 e9dbbd f1dbbf e7bb9d")
WOODLAND = family("Spring green", "3c4c2e 6a713a 535d2e 737e49 4f6239 827844 54623d 7c824b")
REED = family("River rush", "64703a 9e9849 767638 899144 b49c54 677032")
MOTTLE = family("Distant leaves", "53623d 414d33 72794b 767145 526945")
BRUSH = mat("Understorey", "5f643b")
LIMB = texture(mat("Wood in shadow", "58422e"), stretch=(3, 3, 1), freq=5, contrast=0.48, bump=0.013)
TWIG = mat("Reddish twig", "765234")


def unit(a):
    return V((cos(a), sin(a), 0))


def patch(g, p, a, spread, count, wide, tones, offset=None):
    # A spray of folded, double-sided leaves.
    for j in range(count):
        t = a + j * 2.381
        f = unit(t)
        q = unit(t + pi / 2)
        base = p + spread * (f * U(0.022, 0.87) + VZ * U(-0.21, 0.41))
        d = (f * U(0.48, 1.09) + VZ * U(-0.51, 0.97)) * spread
        b = q * spread * wide
        g.shard(base, base + d * 0.412 + b, base + d, base + d * 0.381 - b, r.choice(tones))


def leaf(g, p, a, span):
    direction = unit(a)
    width = unit(a + pi / 2) * span * 0.144
    down = VZ * span
    v = direction * span
    middle = p + v * 0.311 - down * 0.388
    tip = p + v * 0.477 - down * 0.947
    g.part(
        [p, middle + width, middle + v * 0.072, tip, middle - width],
        [(0, 1, 2), (1, 3, 2), (2, 3, 4), (2, 4, 0)],
        r.choice(WILLOW),
        True,
    )


def gust(o, phase, period, fall=3):
    m = o.data
    total = len(m.vertices)
    a = np.zeros((total, 3), np.float32)
    m.vertices.foreach_get("co", a.ravel())
    x, y, z = a.T
    weight = np.clip((np.hypot(x, y) - 0.64) * 0.37 + (4.0 - z) * 0.04, 0, 1)
    if fall < 1:
        weight = np.clip(z, 0, 1)
    o.shape_key_add(name="Still")
    trans = phase + 0.431 * x - 0.286 * y - 0.764 * z
    for k in (0, 1):
        sk = o.shape_key_add(name=f"Wind {'AB'[k]}", from_mix=False)
        sk.slider_min = -1
        sk.slider_max = 1
        pose = a.copy()
        wave = trans + k * pi * 0.5
        pose[:, 0] += (np.cos(wave) * 0.047 + np.sin(wave * 2) * 0.014) * weight
        pose[:, 1] += (np.cos(wave) * 0.099 + np.sin(wave * 2) * 0.017) * weight
        pose[:, 2] += np.sin(wave) * weight * 0.018
        sk.data.foreach_set("co", pose.ravel())
        for f in samples(1, 1 + period, 5):
            key(sk, f, value=cos((f - 1) * tau / period + k * pi * 0.5))
    linear(m.shape_keys, True)


def spur(g, p, a, h, n=5):
    # Cut stubs near each fork.
    ax = unit(a)
    q = p + ax * h + VZ * (0.52 * h)
    g.tube(p, q, h * 0.416, LIMB, h * 0.274, n=n)
    g.tube(q, q + ax * 0.015, h * 0.217, FLAX[0], n=n)


def willow(variant=0, leaves=1.0):
    g = Mesh()
    stem = [
        V(v)
        for v in (
            (0, 0, -0.21),
            (0.031, 0.011, 0.12),
            (0.071, -0.044, 0.44),
            (0.074, -0.113, 0.932),
            (-0.197, -0.067, 1.61),
            (-0.33, 0.061, 2.017),
            (-0.224, 0.035, 2.439),
        )
    ]
    widths = [0.517, 0.479, 0.343, 0.305, 0.278, 0.309, 0.335]
    for i, v in enumerate(stem):
        v.x += sin(i * 0.461 + variant) * (i * 0.043)
        v.y += sin(i * 0.733 + variant * 0.42) * (i * 0.047)
    g.cord(stem, widths, BARK, 12)
    for i in range(11):
        a = tau * i / 11
        direction = unit(a)
        g.cord(
            [
                stem[3] + direction * 0.185,
                stem[2] + direction * 0.266,
                stem[1] + direction * U(0.431, 0.524),
                direction * U(0.69, 0.966) - VZ * 0.097,
            ],
            [0.103, 0.126, 0.129, 0.052],
            r.choice(RIND),
            7,
        )
    for i in range(4):
        a = U(0, tau)
        spur(g, stem[r.randint(3, 6)], a, U(0.256, 0.467), 8)
    foliage = Mesh()
    for i in range(6 + variant % 2):
        a = i * 2.38 + 0.831 * variant + U(-0.22, 0.22)
        direction = unit(a)
        cross = unit(a + pi / 2)
        base = stem[r.choice((4, 5, 6, 6))]
        width = U(1.09, 2.385)
        rise = U(1.283, 2.64) + 1.215 * (i == 2)
        if i == 2:
            width = 0.742
        arm = [
            base,
            base + direction * 0.437 + VZ * 0.41,
            base + direction * 0.62 + VZ * 0.832 + cross * 0.163,
            base + direction * width * 0.63 + VZ * rise * 0.732 + cross * 0.233,
            base + direction * width + VZ * rise,
        ]
        g.cord(arm, [0.213, 0.174, 0.141, 0.115, 0.073], r.choice([LIMB, BARK]), 9)
        spur(g, arm[1], a - 0.75, 0.232)
        for j in range(4):
            az = a + U(-1.171, 1.12)
            f = unit(az)
            q = arm[4 if j < 2 else 3]
            b = q + f * U(0.282, 0.617) + VZ * U(0.28, 0.67)
            c = b + f * U(0.168, 0.71) + VZ * U(0.251, 0.742)
            g.cord([q, b, c], [0.071, 0.046, 0.021], r.choice(RIND), 6)
            for k in range(5):
                v = c if k < 3 else b
                an = az + U(-1.196, 1.173)
                outward = unit(an)
                upwards = r.random() < 0.276
                span = U(0.372, 1.07)
                tip = v + outward * span
                if upwards:
                    h = U(0.577, 1.116)
                    track = [
                        v,
                        v + outward * 0.17 + VZ * h * 0.329,
                        tip * 0.58 + v * 0.42 + VZ * h * 0.763,
                        tip + VZ * h,
                    ]
                    foliage.cord(track, [0.019, 0.014, 0.009, 0.003], TWIG, 5)
                    for edge in (-1, 1):
                        w = track[2] + unit(an + edge * 1.11) * 0.34 + VZ * U(0.11, 0.45)
                        foliage.cord([track[2], w], [0.009, 0.003], TWIG, 4)
                        patch(foliage, w, an, 0.091, 6, 0.134, WILLOW)
                    continue
                fall = U(0.781, 2.674) if leaves > 0 else U(0.04, 0.548)
                rise_tip = U(0.231, 0.584)
                drift = unit(an + 0.74) * U(-0.39, 0.31)

                def shoot(fraction):
                    return (
                        v
                        + outward * span * (1 - (1 - fraction) ** 2.64)
                        + VZ * (rise_tip * sin(fraction * pi) - fall * fraction**1.88)
                        + drift * fraction**3
                    )

                foliage.cord(
                    [shoot(u) for u in points(0, 1, 12)],
                    [mix(0.021, 0.003, u) for u in points(0, 1, 12)],
                    TWIG,
                    4,
                )
                count = int((fall + span) * U(7.1, 11.8) * leaves)
                if count < 2:
                    continue
                for m, u in enumerate(points(0.121, 1, count)):
                    base_leaf = shoot(u)
                    leaf(
                        foliage,
                        base_leaf,
                        an + (m % 2 - 0.5) * 2.861 + U(-0.72, 0.72),
                        U(0.113, 0.252),
                    )
                    if m == count // 2 and r.random() < 0.662:
                        side = unit(an + 1.141) * U(0.21, 0.67)
                        off = [
                            base_leaf + side * (1 - (1 - v) ** 2) - VZ * v * v * 0.78
                            for v in points(0, 1, 7)
                        ]
                        foliage.cord(off, [mix(0.011, 0.003, k) for k in points(0, 1, 7)], TWIG, 4)
                        for x in off[1:]:
                            leaf(foliage, x, an + U(-1.152, 1.563), U(0.11, 0.217))
    return g, foliage


TREE = {}


def grow(x, y, radius, v, tilt=0.0, leaves=1.0):
    p = (x, y, H - 0.043)
    if v not in TREE:
        stem, spines = willow(v, leaves)
        a = stem.out("老柳 · pollard", p)
        b = spines.out("柳丝 · trailing tips", parent=a)
        gust(b, v * 0.738, r.choice((103, 111, 126, 134, 148)))
        TREE[v] = a, b
    else:
        t, o = TREE[v]
        a = duplicate(t, p=p)
        duplicate(o, parent=a)
    a.scale = (radius,) * 3
    a.rotation_euler = (0, r.uniform(-0.053, 0.056), tilt)


def copse(kind=0, petals=False):
    g = Mesh()
    skew = unit(kind * 0.893) * U(0.29, 0.727)
    track = [
        -VZ * 0.133,
        VZ * 1.1 + skew * 0.143,
        VZ * 2 + skew * 0.721,
        VZ * 3.4 + skew,
        VZ * 4.12 + skew * 0.78,
    ]
    g.cord(track, [0.327, 0.235, 0.207, 0.168, 0.113], BARK, 8)
    for i in range(9):
        d = unit(i * 2.412)
        a = track[2 + i % 3]
        b = a + d * U(0.69, 1.42) + VZ * U(0.36, 0.965)
        c = b + d * U(0.326, 0.82) + VZ * U(0.284, 0.721)
        g.cord([a, b, c], [0.128, 0.068, 0.031], BARK, 7)
        for j in range(5):
            e = unit(i * 2.416 + j * 2.38)
            p = c if j < 3 else b
            q = p + e * U(0.18, 0.58) + VZ * U(0.094, 0.447)
            t = q + e * U(0.217, 0.56) + VZ * U(0.166, 0.607)
            g.cord([p, q, t], [0.038, 0.023, 0.008], BARK, 5)
            for k in range(4):
                w = unit(k * 2.4 + j * 1.81)
                c1 = t if k % 3 else q
                v = c1 + w * U(0.11, 0.467) + VZ * U(0.071, 0.315)
                g.tube(c1, v, 0.013, TWIG, 0.004, n=4)
                if petals:
                    patch(g, v, i * 0.681, 0.156, 5, 0.225, WOODLAND)
                    for n in range(7):
                        a1 = mix(c1, v, U(0.124, 1)) + unit(n * 2.31) * U(0.004, 0.104)
                        g.ball(a1, (0.05, 0.045, 0.047), r.choice(BLOSSOM), 5, 3)
                else:
                    shade = r.choice(WOODLAND)
                    patch(g, v, i * 0.673, U(0.194, 0.359), 12, 0.266, [shade, r.choice(WOODLAND)])
                    if k % 3 == 0:
                        patch(g, c1, j * 1.912, 0.223, 11, 0.229, WOODLAND)
    return g


def distant():
    # Soft, broken skyline of orchards beyond the roofs. No mountain backdrop on
    # the plain. Instanced groups allow dense silhouettes without opaque image cards.
    shapes = []
    for i in range(165):
        a = 2.401 * i
        d = U(77, 121)
        x = d * cos(a)
        y = d * sin(a)
        if abs(x) < 29:
            x += 31 if x >= 0 else -31
        if abs(x + 29) < 12 and abs(y - 74) < 12:
            continue
        if i < 4:
            g = Mesh()
            g.cord(
                [
                    (0, 0, -0.44),
                    (-0.18, 0.07, 1.03),
                    (0.35, 0.14, 2.64),
                    (0.211, -0.17, 4.237),
                    (0.41, 0.158, 5.568),
                ],
                [0.388, 0.315, 0.244, 0.165, 0.131],
                LIMB,
                7,
            )
            for k in range(27):
                phase = k * 2.391
                p = unit(phase) * U(0.419, 2.566) + VZ * U(4.08, 6.43)
                g.tube((0, 0, 3.4), p, 0.133, LIMB, 0.079, 5)
                m = r.choice(MOTTLE)
                g.ball(p, (0.796, 0.746, 0.762), m, 7, 4)
                patch(g, p, phase, 0.876, 32, 0.255, [m, r.choice(MOTTLE)])
            o = g.out("林带 · grove")
            shapes.append(o)
        else:
            o = duplicate(r.choice(shapes))
        o.location = (x, y, H - 0.123)
        o.scale = (U(0.85, 1.445), U(0.89, 1.367), U(0.672, 1.361))
        o.rotation_euler.z = a * 0.94
    g = Mesh()
    for i in range(320):
        a = tau * i / 320
        p = unit(a) * U(117, 123)
        g.ball(p, (U(5.4, 12), U(6, 13), U(4.8, 9)), r.choice(MOTTLE), 11, 7, (0, 0, a))
    g.out("远林 · river plain")


def rushes():
    g = Mesh()
    short = Mesh()
    for side in (-1, 1):
        for j in range(360):
            y = U(-55, 65)
            if abs(y) < 7:
                continue
            p = V((bank(y, side) + side * U(0.512, 0.826), y, H - 0.105))
            for k in range(r.randint(7, 11)):
                a = U(0, tau)
                u = unit(a)
                cross = unit(a + pi / 2) * 0.012
                length = U(0.098, 0.292)
                root = p + u * U(0.01, 0.148)
                root.z = elevation(root.x, root.y, side) - 0.037
                top = root + u * length * 0.863 + VZ * length * 0.674
                q = root + u * length * 0.218 + VZ * length * 0.552
                short.part(
                    [root - cross, root + cross, q + cross * 0.62, q - cross * 0.62, top],
                    [(0, 1, 2, 3), (3, 2, 4)],
                    r.choice(REED),
                    True,
                )
        for a, b in (
            (-53, -50),
            (-35.3, -31.9),
            (-30.41, -28.66),
            (-12, -9.2),
            (9.41, 11.19),
            (14.91, 16.72),
            (26.63, 29.816),
            (39.95, 44.06),
            (52.72, 54.8),
        ):
            if side < 0 and a == 26.63:
                continue
            for k in range(round((b - a) * 14)):
                y = U(a, b)
                depth = U(0.89, 1.576)
                p = V((bank(y, side) - side * depth, y, -0.121))
                for j in range(12):
                    az = j * 2.31 + k
                    d = unit(az)
                    cross = unit(az + pi / 2) * U(0.014, 0.037)
                    h = U(0.317, 1.37) * (1.11 - depth * 0.216)
                    start = p + d * U(0.011, 0.089)
                    c = start + VZ * h * 0.53 + d * 0.073
                    end = start + VZ * h * 0.853 + d * U(0.224, 0.593)
                    g.part(
                        [start - cross, start + cross, c + cross, c - cross, end],
                        [(0, 1, 2, 3), (3, 2, 4)],
                        r.choice(REED),
                        True,
                    )
                    if j == 0 and k % 2:
                        tip = start + VZ * h * 1.115
                        g.tube(start, tip, 0.0074, BRUSH, 0.004, n=4)
                        g.tube(tip - VZ * 0.128, tip, 0.027, FLAX[1], 0.019, n=6)
    o = g.out("芦荻 · river reeds")
    gust(o, 0.42, 117, 0)
    short.out("岸草 · hummocks")


def build():
    section("53  新柳   •   Budding trees")
    for x, y, f, i, a in (
        (21.263, -32.57, 1.237, 0, -1.21),
        (22.347, -26.38, 1.072, 1, 2.22),
        (20.89, -21.97, 0.852, 2, 2.086),
        (18.571, -13.984, 0.884, 3, 1.63),
        (13.011, -8.41, 1.188, 1, 2.53),
        (13.932, 9.932, 1.086, 0, 1.731),
        (19.641, 19.17, 1.086, 3, -0.638),
        (18.541, 27.363, 1.33, 1, -0.627),
        (15.393, 38.502, 0.822, 2, 0),
        (-12.273, 8.947, 0.953, 2, -0.612),
        (-19.02, 17.471, 1.33, 0, 0.49),
        (-21.323, 26.47, 1.026, 1, 2.18),
        (-20.944, 37.144, 0.892, 3, 0.164),
        (-16.011, -14.28, 0.593, 2, -0.631),
        (-21.84, -33.689, 0.912, 3, 0.671),
        (-20.921, -42.879, 1.054, 1, -0.669),
        (-15.287, 65.18, 1.23, 0, 0.263),
        (19.22, -50.31, 1.27, 2, -0.6),
    ):
        grow(x, y, f, i, a, 1 if i != 2 else 0.68)
    section("54  疏林   •   Orchards")
    small = []
    for j, (x, y, scale) in enumerate(
        (
            (18.976, -39.477, 0.791),
            (22.821, -54.27, 1.233),
            (-18.976, -25.613, 0.791),
            (17.75, 31, 0.887),
            (-15.283, 12.57, 0.76),
            (16.91, 44.2, 0.823),
            (-14.216, -11.263, 0.491),
            (-19.223, 41.763, 1.137),
            (31.39, -13.74, 1.11),
            (23.294, -66.29, 1.31),
            (-24.23, -13.76, 0.847),
            (20.13, 49.382, 1.13),
        )
    ):
        if j < 4:
            o = copse(j, j in (0, 3)).out("梨花 · pear" if j in (0, 3) else "疏林 · orchard")
            small.append(o)
        else:
            o = duplicate(small[j % 4])
        o.location = (x, y, H - 0.09)
        o.scale = (scale,) * 3
        o.rotation_euler.z = 0.84 * j
    distant()
    rushes()
