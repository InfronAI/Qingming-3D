"""Shared tailored robes, bound hems and collars for crowd and featured actors."""

from palette import *
from forms import sweep, cubic
from bisect import bisect

linen = grain(mat("Linen facing", "f1dfb9", 0.69), 67, 0.1, bump=0.00038)
cord = mat("Silk cord", "b48645", 0.43)
indigo = grain(mat("Indigo braid", "2a3941", 0.72), 64, 0.1, bump=0.0004)
wax = mat("Carved jade", "8fbb9d", 0.31)


def silhouette(hem, walk):
    return [
        (hem, 0.268 if walk else 0.215, 0.288),
        (hem + 0.043, 0.269 if walk else 0.213, 0.286),
        (max(0.769, hem + 0.075), 0.207 if walk else 0.177, 0.244),
        (0.862, 0.177, 0.228),
        (0.942, 0.161, 0.207),
        (1.006, 0.142, 0.183),
        (1.066, 0.144, 0.186),
        (1.108, 0.157, 0.203),
        (1.207, 0.163, 0.218),
        (1.297, 0.169, 0.233),
        (1.352, 0.155, 0.238),
        (1.389, 0.137, 0.219),
        (1.417, 0.112, 0.161),
        (1.435, 0.083, 0.094),
    ]


def size_at(z, profile):
    k = max(1, min(len(profile) - 1, bisect([p[0] for p in profile], z)))
    a, b = profile[k - 1 : k + 1]
    s = min(1, max(0, (z - a[0]) / (b[0] - a[0])))
    return mix(a[1], b[1], s), mix(a[2], b[2], s)


def torso(g, dye, accent, skin, hem=0.61, walk=False, detail=False, idx=0):
    """Local X faces forward. The collar is a folded strip following the actual chest."""
    profile = silhouette(hem, walk)
    if walk and hem < 0.4:
        # A long skirt needs its own bend at the knee. Without it, the line
        # from the shin to the waist cuts across the higher trouser leg.
        profile.insert(2, (0.481, 0.262, 0.288))
    n = 72 if detail else 36

    def point(z, a, lift=0):
        d, w = size_at(z, profile)
        t = ease((1.025 - z) / 0.35)
        fold = 1 + (0.013 + 0.032 * t) * sin(13 * a - 0.87 * z) + 0.007 * cos(19 * a + 2.1 * z)
        return (
            (d * fold + lift) * cos(a),
            (w * fold + lift) * sin(a),
            z + 0.008 * t * sin(a * 6 + idx),
        )

    def layer(levels, offset, m, closed=False):
        g.rings(
            [[point(z, tau * k / n, offset) for k in range(n)] for z in levels], m, closed, True
        )

    layer([p[0] for p in profile], 0, dye, True)
    layer([hem + 0.001, hem + 0.028], 0.0027, accent)
    layer([hem + 0.033, hem + 0.04], 0.0022, cord)
    g.tube((0, 0, 1.395), (0.014, 0, 1.535), 0.068, skin, 0.063, 32, True)
    g.lathe((0, 0, 1.422), [(0.084, 0), (0.087, 0.017), (0.086, 0.031), (0.074, 0.035)], linen, 36)
    for sign in (-1, 1):

        def seam(t, edge):
            if detail and sign < 0:
                t *= (0.38861 + 0.07426 * edge) / 0.395
            z = 1.449 - (0.411 if detail else 0.371) * t + 0.012 * edge
            y = sign * (0.075 - 0.193 * t) + 0.023 * edge * sign
            d, w = size_at(z, profile)
            # Roll the collar from the back of the neck across the opposite lapel.
            x = d * sqrt(max(0.028, 1 - (y / w) ** 2))
            x += 0.007 + (0.007 if sign > 0 else 0) + 0.003 * sin(pi * edge)
            if detail:
                if sign > 0:
                    x -= 0.013 * ease((t - 0.868) / 0.12)
                x += 0.0016 * sin(pi * (edge + 1) * 0.5)
            return V((x, y, z))

        panels = 29 if detail else 15
        limit = 1 if sign > 0 else 0.395
        edge_pts = [-1, -0.79, 0.65, 0.82, 1]
        if detail:
            for i in range(47):
                a = limit * (i + 0.13) / 47
                b = limit * (i + 0.673) / 47
                sweep(
                    g,
                    [seam(t, -0.6) + V((0.00056, 0, 0)) for t in [a, (a + b) / 2, b]],
                    0.00067,
                    cord,
                    5,
                )
        for j, (l, r) in enumerate(zip(edge_pts, edge_pts[1:])):
            vs = []
            for i in range(panels + 1):
                t = limit * i / panels
                vs.extend([seam(t, l), seam(t, r)])
            quads = [
                (i, i + 1, i + 3, i + 2) if sign < 0 else (i + 2, i + 3, i + 1, i)
                for i in range(0, panels * 2, 2)
            ]
            g.part(vs, quads, [accent, linen, cord, accent][j], True)
        for k in (-1, 1):
            sweep(
                g,
                [seam(limit * i / panels, k) for i in range(panels + 1)],
                0.0028 if detail else 0.0038,
                accent,
                6,
            )
    # A straight waist band with two fine rows of couching.
    if (S.name == "market" and idx <= 26) or detail:
        from market_detail import brocade

        brocade(g, point, idx)
    levels = [0.982, 1.002, 1.048, 1.066]
    layer(levels, 0.012, accent)
    for z in (0.989, 1.054):
        layer([z, z + 0.0055], 0.014, cord)
    g.ball((0.148, -0.052, 1.025), (0.022, 0.039, 0.027), cord, 14, 9)
    g.ball((0.166, -0.054, 1.026), (0.009, 0.026, 0.018), wax, 12, 8)
    for side in (-1, 1):
        knots = cubic(
            (0.165, -0.054, 1.015),
            (0.169, -0.068, 0.956),
            (0.204, -0.08 + side * 0.024, 0.909),
            (0.207, -0.089 + side * 0.02, 0.864 + side * 0.025),
            7,
        )
        sweep(g, knots, 0.0065, accent, 7)
        g.ball(knots[-1], (0.009, 0.009, 0.014), cord, 8, 6)
    if idx % 4 == 0:
        g.ball((0.041, 0.204, 0.931), (0.069, 0.059, 0.09), cloths[8], 14, 9)
        g.lathe((0.042, 0.2, 0.977), [(0.042, 0), (0.035, 0.02), (0.043, 0.035)], cord, 12)


def cuffed_arm(g, dye, accent, skin, idle, idx):
    """One continuous cloth surface across the elbow. Palm opens slightly in idle poses."""
    if idle:
        pts = cubic((0, 0, 0), (0.002, 0, -0.205), (-0.091, 0.008, -0.448), (0.149, 0, -0.478), 10)
        pts += cubic(pts[-1], (0.225, 0, -0.493), (0.296, 0, -0.435), (0.356, 0, -0.42), 8)[1:]
    else:
        pts = cubic((0, 0, 0), (-0.014, 0, -0.27), (-0.021, 0, -0.397), (0.123, 0, -0.605), 18)
    from forms import frame_path

    path = frame_path(pts, (0, 1, 0))

    def row(i, amt=0):
        p, u, v = path[i]
        t = i / (len(path) - 1)
        r = 0.086 + 0.022 * (1 - t) ** 6 + 0.027 * t * t + 0.004 * sin(i * 1.69)
        return [
            p
            + (u * cos(a) + v * (1 + 0.15 * t) * sin(a))
            * (amt + r * (1 + 0.042 * sin(8 * a + 2.36 * t) + 0.023 * cos(5 * a - 5 * t)))
            - V((0, 0, 0.024 * t * t))
            for a in [tau * j / 22 for j in range(22)]
        ]

    # Rounded shoulder cap, then a continuous cuff with a recessed lining.
    start, u, v = path[0]
    rows = [
        [
            start + V((0, 0, h)) + r * (u * cos(j * tau / 22) + v * sin(j * tau / 22))
            for j in range(22)
        ]
        for h, r in [(0.098, 0.012), (0.082, 0.058), (0.049, 0.092)]
    ]
    g.rings(rows + [row(i) for i in range(19)], dye, True)
    g.rings([row(16, 0.001), row(17, 0.003), row(18, 0.003), row(18, -0.018)], accent, False)
    a, b = row(16, 0.003), row(17, 0.005)
    g.rings([a, [u.lerp(v, 0.267) for u, v in zip(a, b)]], cord, False)
    tip = pts[-1]
    tangent = (tip - pts[-2]).normalized()
    g.tube(
        tip - V((0, 0, 0.012)) - tangent * 0.028,
        tip + tangent * 0.019,
        0.086,
        linen,
        0.08,
        18,
        True,
    )
    # Rounded palm with separately tapered fingertips.
    rot = atan2(tangent.x, tangent.z)
    center = tip + tangent * 0.059
    g.ball(center, (0.032, 0.042, 0.066), skin, 14, 10, r=(0, rot, 0))
    for j in range(4):
        v = (1.5 - j) * 0.018
        p = center + tangent * 0.033 + V((0, v, 0))
        q = p + tangent * (0.061 - 0.011 * abs(1 - j)) + V((0.006, 0, -0.005))
        g.tube(p, q, 0.011, skin, 0.0083, 8, True)
        g.ball(q, (0.0085,) * 3, skin, 8, 5)
    g.ball(
        center + V((0.023, 0.037, 0.005)), (0.024, 0.016, 0.039), skin, 10, 6, r=(0, rot + 0.4, 0)
    )


def skirt_shapes(garment):
    """Deflect the near hem with each forward thigh. Keep belt and collar rigid."""
    garment.shape_key_add(name="Neutral")
    keys = []
    for side in (-1, 1):
        sk = garment.shape_key_add(
            name="Pleat " + ("left" if side > 0 else "right"), from_mix=False
        )
        for v in sk.data:
            x, y, z = v.co
            if z > 0.98:
                continue
            amount = (
                ease((1.004 - z) / 0.371)
                * ease((side * y + 0.1) / 0.142)
                * ease((x + 0.107) / 0.228)
            )
            v.co.x += 0.224 * amount
            v.co.z += 0.069 * amount
        keys.append(sk)
    return keys


def deforming_mesh(name, parent, model, frames):
    """Bake a sliding pair of weights per frame. Works at arbitrary subframes with no script handler."""
    import numpy as np

    obj = model(frames[0]).out(name, parent=parent)
    obj.shape_key_add(name="Rest")
    for i, t in enumerate(frames[1:], 1):
        g = model(t)
        assert len(g.verts) == len(obj.data.vertices)
        sk = obj.shape_key_add(name="Pose " + str(t), from_mix=False)
        sk.data.foreach_set("co", np.asarray(g.verts, dtype=np.float32).ravel())
        key(sk, frames[i - 1], value=0)
        key(sk, t, value=1)
        if i + 1 < len(frames):
            key(sk, frames[i + 1], value=0)
    for fc in obj.data.shape_keys.animation_data.action.fcurves:
        for point in fc.keyframe_points:
            point.interpolation = "LINEAR"
    return obj


def bent_sleeve(
    parent, name, pose, dye, trim, step=3, close=True, fitted=False, frames=None, tailored=False
):
    """Drape cloth from a shoulder through the elbow to a cuff. Pose specifies the cuff tangent."""
    from forms import frame_path

    n = 72 if fitted else (40 if close else 16)
    ring = [k * tau / n for k in range(n)]

    def model(f):
        g = Mesh()
        shoulder, joint, wrist, tip = map(V, pose(f))
        upper = (joint - shoulder).normalized()
        lower = (wrist - joint).normalized()
        # A smooth turn around the elbow avoids the old intersecting cylinder caps.
        m = (joint - shoulder).length
        length = (wrist - joint).length
        points = cubic(
            shoulder,
            shoulder + upper * (m * 0.51),
            joint - upper * (0.19 * m),
            joint - upper * (0.116 * m) + lower * length * 0.085,
            9,
        )
        end = (tip - wrist).normalized()
        points.extend(
            cubic(
                points[-1],
                joint + lower * (length * 0.33),
                wrist - end * (0.32 * length),
                wrist,
                12,
            )[1:]
        )
        if tailored:
            # Use a true circular elbow fillet. A tightly bent sleeve compresses
            # along its inside edge and expands over the point of the elbow.
            turn = upper.angle(lower)
            axis = upper.cross(lower).normalized()
            ratio = math.tan(0.5 * turn)
            radius = min(0.112, 0.627 * m / ratio, 0.65 * length / ratio)
            distance = radius * ratio
            start = joint - upper * distance
            center = start + axis.cross(upper) * radius
            points = [shoulder.lerp(start, i / 6) for i in range(6)]
            points.extend(
                center + Matrix.Rotation(turn * i / 8, 3, axis) @ (start - center) for i in range(9)
            )
            tail = (wrist - points[-1]).length
            points.extend(
                cubic(
                    points[-1],
                    points[-1] + lower * (tail * 0.33),
                    wrist - end * (tail * 0.24),
                    wrist,
                    7,
                )[1:]
            )
        path = frame_path(points, (0, 1, 0))

        def ring_at(i, extra=0):
            p, u, v = path[i]
            t = i / (len(path) - 1)
            r = 0.083 + 0.014 * cos(2 * pi * t) + 0.016 * sin(pi * t)
            if fitted:
                r = mix(0.095 - 0.015 * sin(t * pi), 0.0481, ease((t - 0.58) / 0.43))
            if tailored:
                r -= 0.0046 * ease((t - 0.902) / 0.098)
            amp = exp(-(((t - 0.481) / 0.192) ** 2))
            s = 1 if close else 0.866
            row = []
            for a in ring:
                d = cos(a) * u + sin(a) * v
                width = (
                    s
                    * r
                    * (
                        1
                        + 0.036 * sin(9 * a + t * 5)
                        + 0.023 * cos(6 * a - t * 6)
                        + 0.058 * amp * cos(56 * t + 2 * sin(a))
                    )
                    + extra
                )
                hang = (0.021 + 0.026 * t) * (1 - 0.65 * d.z) * sin(t * pi * 0.928)
                if fitted:
                    hang *= 0.656 * (1 - ease((t - 0.68) / 0.32))
                    width += (
                        0.00243 * cos(10 * a + 1.61 * sin(18 * t)) * (1 - ease((t - 0.775) / 0.225))
                    )
                if tailored:
                    curve = ease((i - 3) / 3) * ease((17 - i) / 3)
                    inward = axis.cross(u.cross(v)).normalized()
                    push = max(0, d.dot(inward))
                    # A broad fold replaces the sharp pinch inside the elbow.
                    d = d - inward * (push * curve * max(0, 1 - 0.827 * radius / 0.092))
                    hang *= 0.8
                row.append(p + width * d - V((0, 0, hang)))
            return row

        start, u, v = path[0]
        cap = [
            [start - upper * z + r * (u * cos(a) + v * sin(a)) for a in ring]
            for z, r in ((0.092, 0.006), (0.088, 0.039), (0.069, 0.063), (0.04, 0.083))
        ]
        rows = [ring_at(i) for i in range(22)]
        g.rings(cap + rows, dye, True)
        if tailored:
            # A raised binding at the set-in seam, then two fine rows of thread.
            a, b = ring_at(2, 0.00211), ring_at(3, 0.00211)

            def band(v, extra):
                return [
                    p.lerp(q, v)
                    + extra * (p.lerp(q, v) - path[2][0].lerp(path[3][0], v)).normalized()
                    for p, q in zip(a, b)
                ]

            g.rings(
                [band(0.22, -0.002), band(0.251, 0), band(0.723, 0), band(0.766, -0.002)],
                trim,
                False,
            )
            for t in (0.333, 0.63):
                g.rings([band(t, 0.00071), band(t + 0.043, 0.00071)], cord, False)
        if fitted:
            return g
        g.rings(
            [
                ring_at(18, 0.001),
                ring_at(19, 0.003),
                ring_at(20, 0.004),
                ring_at(21, 0.004),
                ring_at(21, -0.024),
            ],
            trim,
            False,
        )
        for j in (18, 20):
            a, b = ring_at(j, 0.005), ring_at(j + 1, 0.005)
            g.rings([a, [u.lerp(v, 0.21) for u, v in zip(a, b)]], cord, False)
        g.rings([ring_at(21, -0.023), [p + 0.014 * end for p in ring_at(21, -0.031)]], linen, True)
        return g

    obj = deforming_mesh(
        name,
        parent,
        model,
        frames if frames is not None else list(range(1, S.frame_end, step)) + [S.frame_end],
    )

    if fitted:
        sub = obj.modifiers.new("Soften drapery", "SUBSURF")
        sub.levels = 1
        sub.render_levels = 2
    return obj


def elbow_position(shoulder, wrist, pole, upper=0.302, lower=0.219):
    shoulder, wrist, pole = map(V, (shoulder, wrist, pole))
    vector = wrist - shoulder
    d = vector.length
    axis = vector / d
    bend = (pole - pole.dot(axis) * axis).normalized()
    a = (upper * upper - lower * lower + d * d) / (2 * d)
    height = sqrt(max(0.00094, upper * upper - a * a))
    return shoulder + a * axis + bend * height
