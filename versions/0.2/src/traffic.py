"""Crowd blocking on the arched street. Actors on each lane travel at a
common speed in *arc length*. Contact soles follow the local tangent,
while the upper body stays upright. A loaded yoke and two travelling boxes
use secondary swinging motion that lags behind the gait.
"""

from figure import *
from stride import station, progress, step, rhythm, pair
from fields import Field
from bazaar import basket, chest
from functools import lru_cache

RUN = Random(53701)
TAKE = 16.0
LOAD = {}


@lru_cache(None)
def leveler():
    # Grade correction on the already articulated mesh. Rotate the shoe around
    # the stance point. The correction eases out from shin to hip.
    g = Field("脚底坡度 · Follow the deck", [("Grade", "Float", 0.0)])
    x, y, z = g.xyz
    a = g.mul(g.io["Grade"], g.saturate(g.fit(z, -1.857, 1.225)))
    s = g.op("SINE", a)
    c = g.sub(g.op("COSINE", a), 1.0)
    dx = g.sub(g.mul(c, x), g.mul(s, z))
    dz = g.add(g.mul(s, x), g.mul(c, z))
    g.finish(g.combine(dx, 0, dz))
    return g


def road(p, sign, velocity, t):
    """p is the along-road coordinate at the reference time."""
    d = p + sign * velocity * (t - TAKE)
    x = progress(d)
    return x, deck(x) + 0.004, atan2(slope(x) * sign, 1.0)


def place_path(root, p, y, sign, velocity):
    # Dense keys near the curve, no redundant keys along the flat streets.
    cross = TAKE - p * sign / velocity
    t0 = max(0, cross - 20.1 / velocity)
    t1 = min(LENGTH, cross + 20.1 / velocity)
    frames = sorted(set([0, 1, LAST, LAST + 1] + between(t0, t1, 5))) if t0 < t1 else [0, LAST + 1]

    def pos(t):
        x, z, a = road(p, sign, velocity, t)
        return (x, y, z), None

    animate(root, frames, pos)
    if "footing" in root and t0 < t1:
        lower = bpy.data.objects[root["footing"]]
        g = leveler()
        m = g.bind(lower, "顺坡 · tangent")
        g.keys(m, frames, lambda t: {"Grade": road(p, sign, velocity, t)[2]})
    return root


def yoke_pose(q, side=1):
    h, w, a, b = rhythm(q)
    return V((0.047, side * 0.163 + w, h + 0.517 + 0.006 * b)), Euler(
        (0.022 * b, 0.023 + 0.032 * a, 0.047 * b)
    ).to_matrix()


def baggage(root, k, frames, phase, style=0):
    g = Mesh()

    def curve_yoke(u):
        return V((u, 0, -0.092 * u * u))

    g.cord([curve_yoke(u) for u in points(-1.214, 1.214, 28)], 0.026, BAMBOO, 9)
    for i in (-1, 1):
        g.cord([curve_yoke(i * u) for u in points(0.991, 1.12, 5)], 0.032, LINE, 9)
    g.cord([curve_yoke(u) - V((0, 0, 0.033)) for u in points(-0.142, 0.143, 6)], 0.039, STRAW[2], 8)
    pole = g.out("扁担 · bamboo yoke", parent=root)

    def yoke(t):
        c, m = yoke_pose(phase(t))
        return c, m.to_euler()

    animate(pole, frames, yoke, True)
    for side in (-1, 1):
        g = Mesh()
        for j in (-1, 1):
            for i in (-1, 1):
                g.cord(
                    [(0, 0, 0.034), (0.065 * i, 0.091 * j, -0.181), (0.155 * i, 0.161 * j, -0.493)],
                    0.011,
                    HEMP,
                    5,
                )
        if style == 1:
            chest(g, (0, 0, -0.714), 0.481, 0.459, 0.413, TEAK[k % 5])
            for j in (-1, 1):
                g.box((j * 0.129, 0, -0.301), (0.026, 0.484, 0.039), HEMP)
                for d in (-1, 1):
                    g.tube(
                        (j * 0.129, d * 0.247, -0.301), (j * 0.129, d * 0.247, -0.718), 0.012, HEMP
                    )
        else:
            basket(
                g,
                (0, 0, -0.729),
                0.263,
                0.289,
                kind=(k + side) % 5 if style == 0 else -1,
                fine=root["person"] < 300,
            )
        o = g.out("担头 · hanging load", parent=root)
        o.scale = (0.962, 0.901, 0.645)

        def burden(t):
            q = phase(t)
            c, m = yoke_pose(q)
            shift = sin(tau * (q - 0.201) + side * 0.129)
            return c + m @ curve_yoke(1.062 * side), (
                0.057 * sin(tau * q),
                0.081 * shift + 0.016 * side,
                0.024 * cos(tau * q),
            )

        animate(o, frames, burden, True)


def walk(
    idx,
    p,
    y,
    sign,
    velocity,
    hat=None,
    dye=None,
    load=None,
    fine=False,
    scale=1.0,
    role="walk",
    period=None,
    hand_prop=False,
    name=None,
):
    seed = Random(28164 + idx)
    hat = hat or seed.choice(("cap", "scarf", "hair", "bun", "straw", "scarf", "hair", "bun", "cap"))
    period = period or seed.randint(26, 33)
    offset = seed.random()
    k = seed.randint(0, 13)
    ct = 1 if load is not None else 0
    shift = seed.uniform(-0.116, 0.116)
    angle = 0 if sign > 0 else pi
    stride = velocity * period / FPS / scale
    frames = samples(1, period + 1, 2 if fine else 3)

    def phase(t):
        return t * FPS / period + offset

    def pose(t):
        q = phase(t)
        h, w, a, b = rhythm(q)
        sway = sin(tau * q * 2)
        lean = (0.039 * b, 0.113 + 0.02 * sway + 0.048 * ct + shift * 0.333, 0.083 * a)
        hands = {
            s: hand((0.087 - 0.244 * a * s, 0.245 * s + w, h - 0.139 + 0.055 * a * a))
            for s in (-1, 1)
        }
        if load is not None:
            u, m = yoke_pose(q)
            hands[1] = hold(u + m @ V((0.388, 0, -0.023)), m @ V((1, 0, -0.121)))
        elif hand_prop:
            for s in (-1, 1):
                hands[s] = hand((0.347, 0.113 * s, h + 0.18 + 0.019 * b))
        return dict(
            hips=(0, w, h),
            lean=lean,
            nod=(0.015 * b, 0.076 + 0.026 * b - 0.021 * a, shift * 3.263 - 0.073 * a),
            hands=hands,
            feet=pair(q, stride),
            elbows={s: (-0.814, 0.292 * s, -0.524) for s in (-1, 1)},
        )

    root = human(
        idx,
        angle=angle,
        name=name or ("挑夫" if load is not None else "行人"),
        role=role,
        hat=hat,
        pose=pose,
        dye=DYE[k if dye is None else dye],
        frames=frames,
        beard=0 if hat in ("bun", "double") else None,
        cycle=True,
        fine=fine,
        scale=scale,
    )
    place_path(root, p, y, sign, velocity)
    if load is not None:
        baggage(root, k, frames, phase, load)
    if hand_prop:
        g = Mesh()
        for i in range(2):
            g.ball((0, 0, 0.083 * i), (0.197, 0.149, 0.086), DYE[(k + i + 4) % 14], 10, 6)
        for s in (-1, 1):
            g.hoop((0, 0.051 * s, 0.043), (0, 1, 0), 0.162, 0.011, HEMP, 14)
        o = g.out("绸包", parent=root)

        def prop(t):
            h, w, a, b = rhythm(phase(t))
            return (0.323, 0, h + 0.253 + 0.019 * b), (0.037 * b, 0, 0.031 * a)

        animate(o, frames, prop, True)
    return root


def facing(x, angle, scale=1.0):
    out = {}
    for side in (-1, 1):
        dx = 0.053 * side
        dy = 0.131 * side
        along = x + scale * (dx * cos(angle) - dy * sin(angle))
        sx = slope(along) * cos(angle)
        sy = -slope(along) * sin(angle)
        out[side] = dx, dy, (deck(along) - deck(x)) / scale, -atan2(sx, 1), atan2(sy, hypot(1, sx))
    return out


def commerce(
    idx,
    x,
    y,
    angle,
    rare=False,
    swap=False,
    scale=1.0,
    name="摊主",
    hat=None,
    dye=None,
    shirt="street",
    floor=None,
):
    offset = idx * 2.762
    period = 103 + idx * 13 % 51
    feet = facing(x, angle, scale) if floor is None else {}
    base = deck(x) + 0.001 if floor is None else floor
    s = 1 if idx % 3 else -1

    def pose(t):
        q = tau * t * FPS / period + offset
        w = sin(q)
        v = 0.5 + 0.5 * cos(q)
        lean = 0.14 + 0.099 * v
        nod = (0.036 * w, 0.108 + 0.242 * v, 0.506 * w + 0.256 * s)
        if idx % 4 == 0:
            hands = {
                1: hand((0.323, 0.136, 1.056 + 0.063 * v)),
                -1: hand((0.338, -0.083, 1.066 + 0.043 * v)),
            }
        elif swap:
            hands = {
                s: hand((0.317 + 0.22 * v, 0.234 * s, 1.092 - 0.18 * v)),
                -s: hand((0.271, -s * 0.164, 1.11)),
            }
        elif idx % 4 == 2:
            hands = {
                s: hand((0.42 + 0.1 * v, s * 0.109, 1.073 + 0.234 * v)),
                -s: hand((0.408, -0.253 * s, 1.161 - 0.192 * v)),
            }
        else:
            hands = {-s: hand((0.339 + 0.196 * v, -0.251 * s, 0.968 + 0.14 * v))}
        return dict(
            hips=(0.018 * v, 0.022 * w, 0.819 - 0.014 * v),
            nod=nod,
            lean=(0.013 * w, lean, 0.145 * w),
            hands=hands,
            feet=feet,
        )

    t = hat or ("bun", "cap", "hair", "scarf", "straw", "cap", "double")[idx % 7]
    return human(
        idx,
        (x, y, base),
        angle,
        name=name,
        scale=scale,
        dye=DYE[(idx * 5 + 6) % 14 if dye is None else dye],
        hat=t,
        role=shirt,
        pose=pose,
        frames=samples(1, period + 1, 6 if rare else 12),
        cycle=True,
        fine=rare,
    )


def traders(stalls):
    section("44  交易   •   Traders")
    for i, (x, y, s) in enumerate(stalls):
        dx = 0.101 * sin(5.31 * i) if i != 1 else -0.211
        rare = i in (0, 1, 2, 5, 6, 7)
        commerce(
            201 + i,
            x + dx,
            y + s * 0.726,
            -s * pi / 2,
            rare,
            i % 3 == 0,
            (0.935, 1.006, 0.894, 1.036, 0.959, 0.973)[i % 6],
        )
        if i in (1, 3, 6, 7, 9, 10, 12, 14, 15, 18):
            a = 0.294 * (1 if i % 2 else -1)
            y1 = y - 0.661 * s
            # Stay clear of the four passing lanes and the dolly along the west lip.
            if not (s > 0 and -26 < x < -14):
                commerce(
                    238 + i,
                    x - 0.379,
                    y1,
                    s * pi / 2 + a,
                    rare,
                    True,
                    0.947,
                    name="顾客",
                    hat="bun" if i % 3 else "cap",
                    shirt="robe",
                )
                if i == 7:
                    commerce(
                        268,
                        x + 0.338,
                        y1 - 0.062 * s,
                        s * pi / 2 + 0.07,
                        False,
                        True,
                        0.698,
                        name="随行",
                        hat="double",
                        shirt="street",
                        dye=5,
                    )


def bridge(heroes_only=False):
    section("45  两股行人   •   Bridge traffic")
    # Lane station is measured at t=16. Secondary actors enter from beyond
    # the occupied parts of the two streets. Equal speed preserves the blocking.
    lanes = (
        (-1.51, 1, 0.814, 3.088, -12.542),
        (-0.533, 1, 0.899, 4.722, -14.682),
        (0.533, -1, 0.851, 4.312, -7.328),
        (1.51, -1, 0.938, 3.069, -9.391),
    )
    for lane, (y, sign, speed, spacing, at) in enumerate(lanes):
        p0 = station(at)
        for j in range(-22, 26):
            if lane == 3 and -5 <= j < 0:
                continue
            if lane == 2 and j in (-1, 0, 1, 3, 4):
                continue
            p = p0 + spacing * j + (0.284 * sin(j * 2.33 + lane) if j else 0.0)
            ds = (p - sign * speed * TAKE, p + sign * speed * (LENGTH - TAKE))
            if min(ds) > 28.7 or max(ds) < -28.3:
                continue
            hero = (-1 <= j <= 3) or (-17 < progress(p + sign * speed * 16) < -2)
            if heroes_only and not hero:
                continue
            load = None
            fine = -1 <= j <= 2
            tag = 300 + 60 * lane + 22 + j
            param = {}
            if lane == 1 and j == 0:
                tag = 279
                param.update(hat="hair", dye=6, period=28, role="walk")
                load = 0
            elif lane == 1 and j % 3 == 0:
                load = (j + lane) % 2
            elif lane == 2 and j % 4 == 3:
                load = 2
            elif lane in (0, 3) and j % 8 == 4:
                load = 1
            if lane == 3 and j == 0:
                param.update(hat="double", dye=2, hand_prop=True, role="robe")
            if lane == 0 and j == 0:
                param.update(hat="cap", dye=5, role="robe")
            if load is None and tag % 7 == 1:
                param.update(hand_prop=True)
            if tag % 7 == 6:
                param.update(role="robe")
            scale = 1 if load is not None else 0.897 + 0.131 * RUN.random()
            root = walk(tag, p, y, sign, speed, load=load, scale=scale, fine=fine, **param)
            root["lane"] = lane
            root["station16"] = p
            root["speed"] = speed * sign
            if load is not None:
                root["porter"] = True
            LOAD[root.name] = [p, sign, speed, y, load]
