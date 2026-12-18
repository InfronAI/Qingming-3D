"""Articulated townspeople. Forward +X, feet on local Z=0.
A pose function supplies planted soles and target grips. Bent limbs and cloth
are solved in actor space and baked into the native .blend file.
"""

from face import *
from kinetic import *
from functools import lru_cache

LINEN = texture(mat("Ramie", "ddccab", 0.80), freq=55, contrast=0.12, bump=0.0006)
INDIGO = mat("Deep indigo", "2c4147", 0.75)
LEATHER = mat("Hide sole", "50362b", 0.68)
JADE = mat("Jade bead", "91ac98", 0.46)
SHOES = family("Felt shoe", "372d2b 283132 50382d 4e4540")
TROUSERS = family("Pants", "595048 7b7364 413936 a49479 455152 554a43")
TINT = family("Sash", "765137 663927 5c4940 2f4040 dbc48d 775544")
SHELL = [
    (-0.025, 0.148, 0.189),
    (0.025, 0.155, 0.198),
    (0.115, 0.129, 0.174),
    (0.146, 0.131, 0.165),
    (0.163, 0.146, 0.171),
    (0.185, 0.137, 0.167),
    (0.204, 0.143, 0.173),
    (0.242, 0.143, 0.18),
    (0.261, 0.146, 0.181),
    (0.315, 0.153, 0.192),
    (0.385, 0.148, 0.205),
    (0.442, 0.138, 0.209),
    (0.473, 0.126, 0.19),
    (0.505, 0.102, 0.155),
    (0.53, 0.086, 0.102),
    (0.54, 0.073, 0.075),
]
SOLE_LEVEL = 0.092
GESTURES = {}
STATS = {}


def torso(idx, skin, dye, tie, trim, fine):
    g = Mesh()
    n = 52 if fine else 22

    def point(z, a, offset=0):
        d, w = curve(SHELL, z)
        fold = 0.005 * sin(12 * a - 5 * z + idx) * (0.71 + 0.29 * sin(z * 18.0)) + 0.002 * cos(
            18 * a + z * 7.0
        )
        return V(((d + fold + offset) * cos(a), (w + fold + offset) * sin(a), z))

    def wrap(zs, off, m, close=False):
        g.rings([[point(z, a, off) for a in points(0, tau, n)[:-1]] for z in zs], m, close)

    wrap([0.113] + [p[0] for p in SHELL if p[0] > 0.12], 0, dye, True)
    wrap([0.102, 0.11, 0.124, 0.168, 0.18], 0.007, tie)
    wrap([0.114, 0.121], 0.009, trim)
    # Knotted soft waist sash and crossing lapels.
    g.tube((0, 0, 0.507), (0.008, 0, 0.623), 0.067, skin, 0.059, 20, True)
    g.lathe((0, 0, 0.511), [(0.091, 0), (0.086, 0.025), (0.084, 0.045), (0.075, 0.054)], LINEN, 24)
    for side in (-1, 1):

        def lapel(t, u):
            z = 0.554 - 0.375 * t + 0.015 * u
            y = side * (0.067 - 0.192 * t + 0.028 * u)
            d, w = curve(SHELL, z)
            a = asin(clamp(y / w, -0.96, 0.96))
            lift = 0.011 + (0.005 if side == 1 else 0.0) + 0.0025 * (1 - u * u)
            return V((point(z, a).x + lift, y, z))

        ts = points(0, 1 if side > 0 else 0.356, 23 if fine else 10)
        for a, b, m in (
            (-1, -0.64, LINEN),
            (-0.64, 0.76, trim),
            (0.76, 0.88, LINEN),
            (0.88, 1, trim),
        ):
            g.shell([[lapel(t, u) for u in (a, b)] for t in ts], m, True, side > 0)
        if fine:
            g.cord([lapel(t, 0.99) for t in ts], 0.0025, tie)
    h = V((0.113, -0.102, 0.142))
    g.ball(h, (0.036, 0.032, 0.028), tie, 12, 7)
    g.cord(
        [h, (0.167, -0.103, 0.078), (0.169, -0.121, -0.012), (0.183, -0.147, -0.071)],
        (0.017, 0.019, 0.018, 0.013),
        tie,
    )
    if fine:
        g.cord(
            [h, (0.165, -0.128, 0.084), (0.142, -0.163, 0.01), (0.175, -0.175, -0.048)],
            (0.012, 0.016, 0.012, 0.004),
            tie,
        )
        g.ball((0.175, -0.175, -0.042), (0.014, 0.014, 0.019), JADE, 10, 5)
    return g


def skirt(g, body, knees, steps, h, length, dye, trim, idx, walk, fine=False):
    # A rounded envelope of both moving thighs, transitioning continuously
    # into the jacket at its tilted sash. Below the knees the cloth follows
    # the shin, with a short overlap at the edge.
    n = 34 if fine else 18
    angles = points(0, tau, n)[:-1]

    def row(z, extra=0):
        centers = []
        for side in (-1, 1):
            hip = h + V((0, 0.093 * side, 0))
            a, b = (hip, knees[side]) if h.z + z >= knees[side].z else (knees[side], steps[side])
            u = clamp((a.z - h.z - z) / max(a.z - b.z, 0.06))
            q = mix(a, b, u)
            centers.append(V((q.x, q.y, h.z + z)))
        right, left = centers
        side_axis = (left - right).normalized()
        fore = V((side_axis.y, -side_axis.x, 0))
        half = (right - left).length * 0.5
        mid = (left + right) * 0.5
        v = clamp((0.1 - z) / length)
        join = smooth(z, -0.038, 0.113)
        vals = []
        for a in angles:
            w = sin(a)
            fold = (0.004 + 0.006 * v) * cos(11 * a + idx * 0.84 - 1.4 * z) + extra
            edge = w / sqrt(0.11 + 0.89 * w * w)
            flare = 0.022 * smooth(length, 0.21, 0.412) * smooth(v, 0.05, 0.67)
            point = (
                mid
                + side_axis * (half * edge + (0.119 + 0.02 * v + flare + fold) * w)
                + fore * ((0.147 + 0.028 * v + flare + fold) * cos(a))
            )
            point.z += 0.006 * v * cos(5 * a + idx * 0.83)
            belt = h + body @ V((0.126 * cos(a), 0.165 * w, z))
            vals.append(mix(point, belt, join))
        return vals

    heights = (
        [
            -length,
            -length + 0.024,
            -length * 0.861,
            -length * 0.742,
            -length * 0.67,
            -length * 0.602,
            -length * 0.484,
            -length * 0.331,
            -length * 0.17,
        ]
        if length > 0.317
        else [-length, -length + 0.024, -length * 0.674, -length * 0.426, -length * 0.22]
    )
    g.rings([row(z) for z in heights + [0.0, 0.046, 0.091, 0.13]], dye, False)
    g.rings([row(z, 0.003) for z in (-length + 0.002, -length + 0.026)], trim, False)


def pole_joint(a, c, pole, r1, r2):
    ac = c - a
    distance = max(0.00001, ac.length)
    axis = ac / distance
    bend = V(pole)
    bend -= axis * bend.dot(axis)
    if bend.length < 1e-7:
        bend = axis.orthogonal()
    bend.normalize()
    along = clamp(
        (r1 * r1 - r2 * r2 + distance * distance) / (2 * distance), 0.18 * distance, 0.82 * distance
    )
    off = sqrt(max(0.0003, r1 * r1 - along * along))
    return a + axis * along + bend * off


def outward(axis):
    return axis.to_track_quat("Z", "Y")


def fabric(g, path, radii, cloth, n=12, fold=0.055, phase=0, drape=0, finish="closed"):
    rows = []
    for k, ((pt, axis), r) in enumerate(zip(path, radii)):
        if k == 0:
            hint = V((0, 1, 0)) if abs(axis.y) < 0.93 else V((1, 0, 0))
        hint = (hint - axis * hint.dot(axis)).normalized()
        if hint.length < 0.05:
            hint = axis.orthogonal().normalized()
        q = axes(hint, axis.cross(hint), axis)
        row = []
        for theta in points(0, tau, n)[:-1]:
            radius = r * (
                1 + fold * sin(6 * theta + phase + 0.16 * k) + 0.014 * cos(9 * theta - k * 0.33)
            )
            u = pt + q @ V((cos(theta) * radius, sin(theta) * radius, 0))
            u.z -= drape * max(0, pt.z - u.z)
            row.append(u)
        rows.append(row)
    g.rings(rows, cloth, finish == "closed")
    if finish == "sleeve":
        # Round the upper sleeve over the shoulder.
        pos, axis = path[0]
        cap = [
            [pos + (p - pos) * u - axis * dz for p in rows[0]]
            for u, dz in ((0.061, 0.033), (0.52, 0.026), (0.876, 0.011))
        ]
        g.rings(cap + [rows[0]], cloth, False)
        # Return the rim around the wrist instead of capping the cuff with a disk.
        pos, axis = path[-1]
        collar = [pos + (u - pos) * 0.931 for u in rows[-1]]
        inset = [pos + (u - pos) * 0.498 - axis * 0.09 for u in rows[-1]]
        g.rings([rows[-1], collar], LINEN, False)
        g.rings([collar, inset], TINT[2], False)
    return rows


def path_through(a, b, c, samples):
    t = (b - a).normalized()
    u = (c - b).normalized()
    return [
        (mix(a, b, f) if f < 1 else mix(b, c, f - 1), mix(t, u, smooth(f, 0.58, 1.33)).normalized())
        for f in samples
    ]


def leg(g, hip, ank, side, knee, pants, idx, skin, role, fine):
    n = 12 if fine else 7
    short = role == "deck"
    steps = (0, 0.23, 0.62, 0.80, 1, 1.17, 1.30, 1.35, 1.4) if fine else (0, 0.6, 0.98, 1.29, 1.4)
    widths = (
        (0.052, 0.077, 0.086, 0.089, 0.091, 0.086, 0.08, 0.087, 0.066)
        if fine
        else (0.049, 0.087, 0.091, 0.087, 0.061)
    )
    fabric(g, path_through(hip, knee, ank, steps), widths, pants, n, phase=idx + 2.65 * side)
    a = mix(knee, ank, 0.34)
    m = skin if short else LINEN
    fabric(
        g,
        [(mix(a, ank, k), (ank - a).normalized()) for k in (0, 0.27, 0.84, 1.07)],
        (0.061, 0.057, 0.043, 0.044),
        m,
        n,
        fold=0.01,
    )
    if fine:
        g.tube(a, mix(a, ank, 0.14), 0.066, pants, 0.058, n=n, smooth=True)
        if not short:
            for j in range(1, 4):
                x = 0.19 * j
                g.tube(mix(a, ank, x), mix(a, ank, x + 0.035), 0.063 - x * 0.023, TINT[5], n=n)
        else:
            g.tube(mix(a, ank, 0.71), mix(a, ank, 0.92), 0.044, HEMP, n=n)


def boot(g, idx, pitch, at, role, fine, roll=0, yaw=0):
    q = Euler((roll, pitch, yaw)).to_matrix()
    c = SHOES[idx % len(SHOES)]
    n = 14 if fine else 8

    def row(z, width, front, back):
        return [
            at
            + q
            @ V(
                (
                    ((front - back) * 0.5 + cos(t) * (front + back) * 0.5),
                    width * sin(t) * (0.91 + 0.09 * cos(t)),
                    z + 0.018 * max(cos(t), 0) ** 5,
                )
            )
            for t in points(0, tau, n)[:-1]
        ]

    g.rings([row(z, 0.058, 0.184, 0.077) for z in (0.002, 0.021)], LEATHER, True, False)
    g.rings(
        [
            row(0.021, 0.058, 0.182, 0.077),
            row(0.058, 0.056, 0.168, 0.074),
            row(0.081, 0.049, 0.095, 0.063),
            row(0.097, 0.044, 0.055, 0.052),
        ],
        c,
        True,
    )
    if fine:
        g.rings([row(z, 0.059, 0.183, 0.077) for z in (0.016, 0.024)], HEMP, False)
        if role == "deck":
            for x in (0.078, 0.106):
                g.cord(
                    [
                        at + q @ V((x, y, 0.048 + 0.033 * cos(25 * y)))
                        for y in points(-0.05, 0.05, 6)
                    ],
                    0.007,
                    HEMP,
                )


def sleeve(g, shoulder, elbow, hand, skin, dye, trim, role, idx, fine):
    u = (hand - elbow).normalized()
    wrist = hand - u * 0.074
    n = 14 if fine else 8
    short = role in ("deck", "tow")
    g.tube(mix(elbow, wrist, 0.14), hand - u * 0.037, 0.051, skin, 0.031, n, smooth=True)
    if fine:
        g.ball(wrist, (0.032, 0.033, 0.033), skin, 9, 5)
    end = 1.46 if short else 1.941
    ts = (
        [-0.076, 0.08, 0.26, 0.68, 0.84, 1, 1.12, mix(1, end, 0.59), end - 0.11, end - 0.034, end]
        if fine
        else [-0.09, 0.34, 0.78, 1.13, end - 0.065, end]
    )
    ws = (
        [0.077, 0.103, 0.102, 0.089, 0.095, 0.097, 0.095, 0.087, 0.081, 0.08, 0.072]
        if fine
        else [0.088, 0.102, 0.091, 0.097, 0.083, 0.071]
    )
    if not short:
        amount = 0.028 if role != "robe" else 0.056
        ws = [w + smooth(u, 0.86, 1.8) * amount for u, w in zip(ts, ws)]
    else:
        ws = [w * 0.897 for w in ws]
    track = path_through(shoulder, elbow, wrist, ts)
    fabric(g, track, ws, dye, n, 0.058, idx, 0.17 if short else 0.47, "sleeve")
    q = path_through(shoulder, elbow, wrist, [end - 0.1, end - 0.01])
    fabric(
        g, q, [ws[-3] + 0.0065, ws[-1] + 0.007], trim, n, 0.02, idx, 0.18 if short else 0.48, "band"
    )
    if fine:
        q = path_through(shoulder, elbow, wrist, [end - 0.017, end + 0.004])
        ends = fabric(
            g,
            q,
            [ws[-1] + 0.009, ws[-1] + 0.008],
            LINEN,
            n,
            0.012,
            idx,
            0.18 if short else 0.48,
            "band",
        )
        g.rings([ends[-1], [q[-1][0] + (p - q[-1][0]) * 0.879 for p in ends[-1]]], LINEN, False)


def fingers(g, hand, elbow, sign, skin, kind, axis, fine):
    toward = (hand - elbow).normalized()
    if kind == "grip":
        # Local Z follows the pole. Palm and four bent fingers surround its axis.
        z = V(axis).normalized()
        x = toward - z * toward.dot(z)
        if x.length < 0.00001:
            x = V((1, 0, 0))
        x.normalize()
        y = z.cross(x).normalized()
        q = axes(x, y, z)
        g.ball(hand - x * 0.036, (0.033, 0.038, 0.054), skin, 10, 6, r=q)
        for j in range(4 if fine else 2):
            h = (j - 1.5) * 0.022 if fine else (j - 0.5) * 0.044
            g.cord(
                [
                    hand + z * h + x * (cos(t) * 0.036) + y * (sin(t) * 0.036 * sign)
                    for t in points(-2.669, 1.10, 7 if fine else 4)
                ],
                0.012 if fine else 0.022,
                skin,
                7,
            )
        g.cord(
            [
                hand - x * 0.045 + z * 0.035,
                hand - x * 0.024 + y * sign * 0.038 + z * 0.035,
                hand + x * 0.015 + y * sign * 0.034 + z * 0.023,
            ],
            0.016,
            skin,
        )
        return
    x = V(axis).normalized() if axis is not None else toward
    q = x.to_track_quat("X", "Z").to_matrix()
    g.ball(hand - x * 0.012, (0.055, 0.041, 0.025), skin, 10, 6, r=q)
    if fine or kind == "point":
        for i in range(4):
            length = (
                (0.087 if i == 0 else 0.042) if kind == "point" else (0.070, 0.077, 0.072, 0.066)[i]
            )
            y = sign * (i - 1.5) * 0.018
            g.cord(
                [
                    hand + q @ V((0.012, y, 0)),
                    hand + q @ V((0.041, y, 0.001)),
                    hand + q @ V((length, y, -0.004 if length > 0.056 else -0.025)),
                ],
                (0.011, 0.011, 0.009),
                skin,
                6,
            )
        g.cord(
            [
                hand + q @ V((-0.031, -sign * 0.029, 0)),
                hand + q @ V((-0.01, -sign * 0.045, -0.01)),
                hand + q @ V((0.018, -sign * 0.049, -0.02)),
            ],
            0.013,
            skin,
        )
    else:
        g.ball(hand + x * 0.03, (0.038, 0.038, 0.022), skin, 8, 5, r=q)


def hold(at, axis):
    return (V(at), "grip", V(axis))


def point(at, axis):
    return (V(at), "point", V(axis))


def hand(at):
    return (V(at), "loose", None)


def human(
    idx,
    p=(0, 0, 0),
    angle=0,
    parent=None,
    *,
    name="行人",
    dye=None,
    hat=None,
    trim=None,
    skin=None,
    beard=None,
    scale=1.0,
    role="street",
    fine=True,
    pose=None,
    frames=None,
    cycle=False,
    emotion=0,
):
    """The pose dict is in local coordinates, before the root scale and yaw.

    hips, lean, nod, feet and hands are independent. Keys -1 and +1 mean the
    actor's right and left. Local feet include their individual sole pitch.
    """
    root = obj(f"{name}  ·  {idx:03d}", None, p, parent, (0, 0, angle))
    root.scale = (scale,) * 3
    root["person"] = idx
    root["role"] = role
    rng = Random(idx + 9272)
    hat = hat or rng.choice(("cap", "scarf", "straw", "bun", "hair", "cap"))
    dye = dye or DYE[(idx * 7 + 1) % len(DYE)]
    tie = TINT[idx % 6]
    trim = trim or (INDIGO if idx % 3 else TINT[1])
    skin = skin or SKINS[idx % len(SKINS)]
    pants = TROUSERS[(idx // 2) % 6]
    if beard is None:
        beard = 0 if hat in ("bun", "double") else rng.choice((0, 0, 1, 2, 0))
    jacket = torso(idx, skin, dye, tie, trim, fine).out("交领与系带 · jacket", parent=root)
    scarf = LINEN if idx % 5 else (INDIGO if idx % 2 else DYE[8])
    head = face(root, idx, hat, skin, scarf, fine, beard, emotion)
    frames = frames or [1]
    hem = {"robe": 0.591, "walk": 0.412, "deck": 0.184, "tow": 0.217, "street": 0.304}.get(
        role, 0.262
    )
    legs = {}
    arms = {}

    @lru_cache(None)
    def values(t):
        d = pose(t) if pose else {}
        h = V(d.get("hips", (0, 0, 0.853)))
        r = Euler(d.get("lean", (0, 0, 0)))
        neck = V((0.015, 0, 0.672))
        head_rotation = Euler(d.get("nod", (0, r.y * 0.4, 0)))
        m = r.to_matrix()
        return (
            d,
            h,
            r,
            m,
            h + m @ V((0.014, 0, 0.545)) + head_rotation.to_matrix() @ (neck - V((0.014, 0, 0.545))),
            head_rotation,
        )

    if len(frames) > 1:
        animate(jacket, frames, lambda t: (values(t)[1], values(t)[2]), cycle)
        animate(head, frames, lambda t: (values(t)[4], values(t)[5]), cycle)
    else:
        _, jacket.location, jacket.rotation_euler, _, head.location, head.rotation_euler = values(
            seconds(frames[0])
        )

    def lower(t):
        d, h, r, m, *_ = values(t)
        g = Mesh()
        steps = {}
        knees = {}
        for side in (-1, 1):
            hip = h + V((0, 0.093 * side, 0))
            feet = d.get("feet", {})
            x, y, z, grade, *bank = feet.get(side, (0.044 * side, 0.129 * side, 0, 0))
            roll = bank[0] if bank else 0.0
            yaw = bank[1] if len(bank) > 1 else 0.0
            foot = V((x, y, z))
            ank = foot + Euler((roll, grade, yaw)).to_matrix() @ V((0, 0, SOLE_LEVEL))
            k = pole_joint(hip, ank, (1, 0.174 * side, 0), 0.396, 0.39)
            steps[side] = ank
            knees[side] = k
            leg(g, hip, ank, side, k, pants, idx, skin, role, fine)
            boot(g, idx, grade, foot, role, fine, roll, yaw)
            legs[t, side] = (hip - ank).length
        skirt(g, m, knees, steps, h, hem, dye, trim, idx, role in ("walk", "tow", "robe"), fine)
        return g

    def upper(t):
        d, h, r, m, *_ = values(t)
        g = Mesh()
        for side in (-1, 1):
            shoulder = h + m @ V((0.004, 0.183 * side, 0.428))
            target = d.get("hands", {}).get(side)
            if target is None:
                grip, kind, axis = hand(h + m @ V((0.108, 0.23 * side, -0.111)))
            else:
                grip, kind, axis = target
            elbow = pole_joint(
                shoulder, grip, d.get("elbows", {}).get(side, (-0.51, side * 0.61, -1)), 0.296, 0.341
            )
            sleeve(g, shoulder, elbow, grip, skin, dye, trim, role, idx, fine)
            fingers(g, grip, elbow, side, skin, kind, axis, fine)
            arms[t, side] = (shoulder - grip).length
        return g

    lower_ob = shape_sequence("步与衣摆 · footing", root, frames, lower, cycle)
    upper_ob = shape_sequence("臂与手 · work", root, frames, upper, cycle)
    for tag in ("footing", "work"):
        root[tag] = lower_ob.name if tag == "footing" else upper_ob.name
    if fine:
        a = max(arms, key=arms.get)
        l = max(legs, key=legs.get)
        STATS[root.name] = [round(v, 4) for v in (arms[a], a[0], legs[l], l[0])]
    return root
