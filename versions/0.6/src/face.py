"""Carved faces and tied headwear. Actors look along local +X."""

from paint import *
from cues import CALLS

SKINS = family("Clay", "dba477 c88859 e2b184 b97549 d39b6e b97753", lambda k, c: mat(k, c, 0.62))
HAIR = mat("Black tea", "302421", 0.57)
BROW = mat("Brown ink", "46302b", 0.67)
LIP = mat("Burnt sienna", "994e39", 0.65)
CHALK = mat("Oyster white", "efdfc4", 0.62)
SILVER = mat("Silver hair", "786859", 0.60)
FELT = texture(mat("Putou cloth", "27272b", 0.86), freq=35, contrast=0.13, bump=0.00052)
SUNHAT = texture(mat("Rice straw", "ba8c50"), stretch=(1, 1, 5), freq=33, bump=0.001)
EYE = mat("Polished eye", "261c18", 0.24)

# z, forward radius, breadth, horizontal offset.
SKULL = [
    (-0.126, 0.029, 0.030, 0.040),
    (-0.119, 0.044, 0.044, 0.034),
    (-0.098, 0.072, 0.067, 0.020),
    (-0.068, 0.091, 0.085, 0.009),
    (-0.037, 0.103, 0.097, 0.003),
    (-0.005, 0.106, 0.101, 0),
    (0.015, 0.106, 0.101, -0.001),
    (0.039, 0.11, 0.102, -0.004),
    (0.070, 0.109, 0.103, -0.008),
    (0.097, 0.102, 0.094, -0.009),
    (0.118, 0.093, 0.083, -0.010),
    (0.137, 0.067, 0.058, -0.011),
    (0.151, 0.035, 0.030, -0.010),
    (0.156, 0.007, 0.005, -0.011),
]


def face_point(y, z, add=0):
    depth, width, shift = curve(SKULL, z)
    return V((shift + depth * sqrt(max(0.02, 1 - (y / width) ** 2)) + add, y, z))


def profile(g, y, z, m, w=0.0025, lift=0.002):
    g.cord([face_point(a, b, lift) for a, b in zip(y, z)], w, m, n=5)


def head_geometry(idx, hat, skin, scarf, fine=True, beard=0, emotion=0):
    g = Mesh()
    eyes = Mesh()
    brows = []
    mouth = None
    n = 32 if fine else 16
    g.rings(
        [[(x + cos(a) * d, sin(a) * w, z) for a in points(0, tau, n)[:-1]] for z, d, w, x in SKULL],
        skin,
    )
    gray = beard == 3
    hair = SILVER if gray else HAIR

    # Close-fitting cap of swept hair, drawn above the ear.
    def hairline(a, u):
        front = max(0, cos(a))
        bottom = (
            0.084 * front
            - 0.077 * (1 - front)
            + 0.021 * sin(2 * a + 0.41 * idx) ** 2
            - 0.04 * abs(sin(a * 2)) ** 16 * (1 - front)
        )
        z = mix(bottom, 0.156, u)
        d, w, x = curve(SKULL, z)
        return V((x + (d + 0.008) * cos(a) - 0.009 * u, (w + 0.005) * sin(a), z + 0.011 * u))

    g.rings([[hairline(tau * j / n, u) for j in range(n)] for u in points(0, 1, 8)], hair, False)
    if fine:
        for k in range(24):
            g.cord(
                [
                    hairline(tau * k / 24 + 0.22 * u, u) + V((0, 0, 0.0012))
                    for u in points(0.035, 0.95, 9)
                ],
                0.00145,
                INK,
                n=5,
            )
    # The bridge and tip of the nose share one loft.
    g.rings(
        [
            [(cx + cos(a) * dx, sin(a) * dy, z) for a in points(0, tau, 12)[:-1]]
            for z, cx, dx, dy in (
                (-0.036, 0.103, 0.006, 0.009),
                (-0.028, 0.109, 0.015, 0.015),
                (-0.019, 0.113, 0.016, 0.013),
                (-0.006, 0.108, 0.011, 0.010),
                (0.020, 0.10, 0.008, 0.011),
                (0.031, 0.097, 0.006, 0.012),
            )
        ],
        skin,
    )
    for side in (-1, 1):
        g.ball(
            (-0.007, side * 0.099, -0.018),
            (0.019, 0.0145, 0.029),
            skin,
            10,
            7,
            r=(side * 0.13, -0.2, 0),
        )
        if fine:
            g.ball((-0.006, side * 0.111, -0.017), (0.0125, 0.0034, 0.018), LIP, 9, 6)
            g.ball((-0.002, side * 0.113, -0.021), (0.009, 0.0027, 0.0125), skin, 10, 5)
            g.ball((0.118, side * 0.009, -0.0295), (0.0035, 0.0028, 0.0021), LIP, 7, 4)
        w = side * 0.0435
        # Eye group lives at z .004 so the lids can close on their own origin.
        if fine:
            eyes.ball(
                face_point(w, 0.004, 0.0003),
                (0.0039, 0.0146, 0.0068),
                CHALK,
                16,
                7,
                (0, 0, side * 0.49),
            )
        eyes.ball(
            face_point(w, 0.004, 0.0034), (0.0037, 0.0074, 0.0071), EYE, 12, 7, (0, 0, side * 0.49)
        )
        if fine:
            eyes.ball(face_point(w - 0.0025, 0.0066, 0.007), (0.0016, 0.0018, 0.0018), CHALK, 7, 5)
        us = points(0, 1, 8)
        y = [side * (0.028 + 0.032 * u) for u in us]
        profile(
            eyes,
            y,
            [0.003 + 0.0072 * sin(pi * u) + 0.0033 * u for u in us],
            HAIR,
            [0.0009 + 0.00135 * sin(pi * u) for u in us],
            0.0034,
        )
        brow_y = [side * (0.018 + 0.053 * u) for u in us]
        first = len(g.verts)
        profile(
            g,
            brow_y,
            [
                0.025
                + 0.008 * sin(pi * u)
                + (0.005 + 0.003 * emotion) * u
                + 0.004 * emotion * sin(pi * u)
                for u in us
            ],
            hair,
            [0.0014 + 0.0024 * sin((u * 0.85 + 0.14) * pi) for u in us],
            0.0023,
        )
        brows.extend(range(first, len(g.verts)))
        if beard:
            g.cord(
                [
                    face_point(side * (0.005 + 0.038 * t), -0.043 - 0.012 * t - 0.007 * t * t, 0.003)
                    for t in us
                ],
                [0.0012 + 0.006 * (1 - t * t) for t in us],
                hair,
            )
        if hat not in ("hair", "bun"):
            g.cord(
                [
                    (-0.006, side * 0.10, 0.059),
                    (0.011, side * 0.100, 0.022),
                    (0.019, side * 0.096, -0.008),
                    (0.018, side * 0.094, -0.034),
                ],
                [0.014, 0.010, 0.008, 0.0025],
                hair,
                6,
            )
    if beard in (2, 3):
        g.rings(
            [
                [(x + dx * cos(a), dy * sin(a), z) for a in points(0, tau, 18)[:-1]]
                for z, x, dx, dy in (
                    (-0.189, 0.067, 0.008, 0.008),
                    (-0.164, 0.061, 0.019, 0.028),
                    (-0.129, 0.056, 0.028, 0.043),
                    (-0.11, 0.059, 0.033, 0.053),
                    (-0.094, 0.068, 0.025, 0.044),
                    (-0.085, 0.083, 0.014, 0.021),
                )
            ],
            hair,
        )
        if fine:
            for j in range(5):
                g.cord(
                    [
                        (0.095, 0.009 * (j - 2), -0.093),
                        (0.089, 0.013 * (j - 2), -0.118),
                        (0.078, 0.011 * (j - 2), -0.157),
                        (0.067, 0.002 * (j - 2), -0.189),
                    ],
                    0.0013,
                    INK,
                )
    m = points(-1, 1, 10)
    profile(
        g,
        [u * 0.020 for u in m],
        [-0.060 + 0.002 * abs(u) + 0.003 * (1 - emotion) * u * u for u in m],
        LIP,
        [0.001 + 0.0024 * (1 - u * u) for u in m],
        0.002,
    )
    if idx in CALLS:
        start = len(g.verts)
        g.ball(face_point(0, -0.061, 0.003), (0.0037, 0.015, 0.0015), BROW, 16, 7)
        mouth = (start, len(g.verts))
    elif emotion == 2:
        g.ball(face_point(0, -0.062, 0.002), (0.004, 0.0145, 0.0062), BROW, 12, 5)
    hat_geometry(g, idx, hat, scarf, hair, fine)
    # Small differences in chin, cheek width, and facial length. Keep hats,
    # ears and eye lines in the same coordinate system as the skin surface.
    shape = Random(48293 + idx)
    breadth = shape.uniform(0.904, 1.112)
    scale = shape.uniform(0.953, 1.063)
    chin = shape.uniform(-0.007, 0.007)

    def features(p):
        x, y, z = p
        return (
            x + chin * (1 - smooth(z, -0.117, -0.034)),
            y * mix(breadth, 1.0, smooth(z, -0.054, 0.059)),
            z * scale,
        )

    for m in (g, eyes):
        m.verts = [features(p) for p in m.verts]
    return g, eyes, mouth, brows, scale


def hat_geometry(g, idx, hat, scarf, hair, fine):
    if hat == "straw":
        g.lathe(
            (-0.017, 0, 0.057),
            [
                (0.083, 0.006),
                (0.274, 0.006),
                (0.296, 0.011),
                (0.296, 0.019),
                (0.211, 0.043),
                (0.11, 0.088),
                (0.051, 0.137),
                (0.009, 0.157),
            ],
            SUNHAT,
            36,
        )
        g.hoop((-0.017, 0, 0.072), (0, 0, 1), 0.294, 0.008, LINE, 40)
        g.hoop((-0.017, 0, 0.151), (0, 0, 1), 0.101, 0.01, LINE, 26)
        if fine:
            for a in points(0, tau, 28)[:-1]:
                g.cord(
                    [
                        (-0.017 + r * cos(a), r * sin(a), 0.057 + z)
                        for r, z in ((0.012, 0.153), (0.117, 0.089), (0.21, 0.048), (0.286, 0.023))
                    ],
                    0.0025,
                    STRAW[1],
                )
        for s in (-1, 1):
            g.cord(
                [
                    (0.005, 0.139 * s, 0.072),
                    (0.024, 0.104 * s, -0.052),
                    (0.042, 0.048 * s, -0.135),
                    (0.045, 0.002 * s, -0.14),
                ],
                0.0041,
                LINE,
            )
    elif hat in ("hair", "bun", "double"):
        for s in [-1, 1] if hat == "double" else [0]:
            g.ball((-0.076, 0.082 * s, 0.117), (0.067, 0.054, 0.078), hair, 16, 10)
            g.ball((-0.085, 0.081 * s, 0.162), (0.055, 0.048, 0.042), hair, 14, 8)
            g.hoop((-0.071, 0.082 * s, 0.139), (0, -0.09, 0.99), 0.055, 0.006, scarf)
        if hat != "hair":
            g.tube((-0.066, -0.109, 0.149), (-0.079, 0.112, 0.185), 0.0045, BRASS, n=7)
            for k in range(5):
                g.ball(
                    (-0.08 + 0.013 * cos(tau * k / 5), 0.102, 0.181 + 0.013 * sin(tau * k / 5)),
                    (0.009, 0.009, 0.01),
                    scarf,
                    8,
                    5,
                )
            g.ball((-0.075, 0.108, 0.18), (0.008, 0.009, 0.008), BRASS, 8, 6)
    elif hat in ("cap", "official"):
        g.lathe(
            (-0.014, 0, 0.03),
            [
                (0.109, 0.006),
                (0.121, 0.039),
                (0.122, 0.082),
                (0.113, 0.118),
                (0.095, 0.139),
                (0.064, 0.155),
                (0.012, 0.161),
            ],
            FELT,
            24,
        )
        g.ball((-0.081, 0, 0.148), (0.067, 0.098, 0.081), FELT, 14, 9, (0, 0.21, 0))
        for s in (-1, 1):
            g.ball((-0.122, 0.046 * s, 0.091), (0.032, 0.041, 0.04), HAIR, 10, 6)
            if hat == "official":
                g.box(
                    (-0.112, 0.244 * s, 0.096),
                    (0.012, 0.344, 0.032),
                    FELT,
                    (s * 0.037, 0, s * 0.069),
                )
                g.ball((-0.119, s * 0.41, 0.104), (0.011, 0.027, 0.021), FELT, 9, 6)
            else:
                g.cord(
                    [
                        (-0.109, s * 0.071, 0.079),
                        (-0.156, s * 0.075, 0.041),
                        (-0.204, s * 0.094, 0.019),
                        (-0.252, s * 0.092, 0.036),
                    ],
                    [0.015, 0.021, 0.018, 0.005],
                    FELT,
                )
        g.hoop((-0.015, 0, 0.08), (0, 0, 1), 0.12, 0.005, INK, 24)
    else:
        g.ball((-0.036, 0, 0.096), (0.105, 0.104, 0.084), hair, 20, 12)
        g.ball((-0.083, 0, 0.146), (0.057, 0.067, 0.063), hair, 14, 10)
        # Folded forecloth, tightening toward the binding at the back.
        for j in range(2):
            rows = []
            for k in range(4):
                rows.append(
                    [
                        (
                            -0.009 + (0.119 - 0.006 * j) * cos(a),
                            (0.112 + 0.002 * j) * sin(a),
                            0.05
                            + 0.023 * k
                            + 0.015 * j
                            + 0.013 * sin(a * 0.0 + idx)
                            + 0.009 * cos(a + idx) * (-1 if j else 1)
                            + 0.019 * cos(a),
                        )
                        for a in points(0, tau, 24)[:-1]
                    ]
                )
            g.rings(rows, scarf, False)
        g.ball((-0.12, -0.05, 0.065), (0.04, 0.044, 0.034), scarf, 10, 6)
        for j in (0, 1):
            g.cord(
                [
                    (-0.127, -0.045, 0.065),
                    (-0.167, -0.055 + 0.044 * j, 0.032),
                    (-0.191, -0.04 + j * 0.066, 0.006 - j * 0.026),
                    (-0.189, -0.033 + 0.085 * j, -0.066 - j * 0.065),
                ],
                [0.013, 0.023, 0.018, 0.011],
                scarf,
                7,
            )
        g.hoop((-0.084, 0, 0.144), (0, 0.14, 1), 0.064, 0.0062, scarf, 22)


def face(parent, idx, hat, skin, dye, fine, beard, emotion):
    g, eyes, mouth, brows, jaw = head_geometry(idx, hat, skin, dye, fine, beard, emotion)
    h = g.out("面 · " + hat, parent=parent)
    if mouth:
        h.shape_key_add(name="安静")
        call = h.shape_key_add(name="呼声 · call", from_mix=False)
        for j in range(*mouth):
            pt = call.data[j].co
            z0 = (pt.z / jaw + 0.061) / 0.0015
            pt.x += 0.004 * z0
            pt.y *= 1.09
            pt.z += 0.0091 * z0 - 0.0037
        for j in brows:
            pt = call.data[j].co
            pt.z += 0.005 + 0.003 * (0.07 - abs(pt.y)) / 0.07
        for at, length, effort in CALLS[idx]:
            for dt, intensity in (
                (-0.046, 0),
                (0.193, 0.97),
                (0.387, 0.813),
                (0.64, 1.0),
                (0.848, 0.52),
                (1, 0),
            ):
                key(call, round(FPS * (at + length * dt)) + 1, value=effort * intensity)
        linear(h.data.shape_keys)
    eye = eyes.out("眨眼 · lids", parent=h)
    if fine:
        delta = 85 + (idx * 17) % 81
        v = 29 + (idx * 43) % 78
        for f in range(v, LAST + delta, delta):
            for d, q in ((-2, 1), (0, 0.12), (1, 0.10), (4, 1)):
                key(eye, f + d, scale=(1, 1, q), location=(0, 0, 0.003 * (1 - q)))
        linear(eye)
    return h
