"""Pack animal, its handler and a covered litter. Compare S02/S03, S06.
Four-beat walk with separate hoof contacts, articulated fetlocks, hocks,
weight shift, nodding poll, ear flick, trailing loads and swishing tail.
"""

from traffic import *
from bazaar import basket
from town import GOLD
from junk import lash

FUR = texture(mat("Dun coat", "876954"), (1, 12, 7), 3.6, 0.24, 0.0008, 2, True)
LIGHT = texture(mat("Soft muzzle", "cfb799"), (6, 8, 13), 2.8, 0.21, 0.0006)
DARK = texture(mat("Dark points", "4c3930"), (1, 11, 14), 3.8, 0.28, 0.0007, 2, True)
COAL = mat("Coarse mane", "302522")
HOOF = mat("Horn", "44322b", 0.47)
EYE = mat("Equine iris", "1b1716", 0.17)
JAC = mat("Rein leather", "723723", 0.47)
COLLAR = texture(mat("Indigo saddlecloth", "35575a"), freq=33, contrast=0.106, bump=0.001)
LITTER = mat("Oiled travel cloth", "674432")
P = 32
F = 0.851
PACK_STATION = station(-7.513)
Y = 0.507
TA = TAKE
Z = V((0, 0, 1))
XM = V((1, 0, 0))
YM = V((0, 1, 0))


def body():
    g = Mesh()
    # Horizontal loft through the croup, loins, deep girth, wither and chest.
    sections = [
        (-0.738, 0.946, 0.064, 0.084),
        (-0.678, 0.949, 0.169, 0.196),
        (-0.578, 0.957, 0.224, 0.257),
        (-0.436, 0.969, 0.239, 0.286),
        (-0.301, 0.954, 0.233, 0.278),
        (-0.156, 0.918, 0.241, 0.272),
        (0.043, 0.903, 0.253, 0.286),
        (0.196, 0.917, 0.241, 0.297),
        (0.324, 0.948, 0.226, 0.303),
        (0.437, 0.951, 0.193, 0.293),
        (0.53, 0.936, 0.164, 0.209),
        (0.596, 0.934, 0.089, 0.114),
    ]
    g.rings(
        [
            [(x, dy * cos(t), z + dz * sin(t)) for t in points(0, tau, 22)[:-1]]
            for x, z, dy, dz in sections
        ],
        FUR,
    )
    # Neck offsets taper from the shoulder into the poll.
    g.rings(
        [
            [(x + w * cos(a), d * sin(a), z - 0.029 * cos(a)) for a in points(0, tau, 20)[:-1]]
            for x, z, w, d in (
                (0.349, 1.007, 0.212, 0.154),
                (0.412, 1.145, 0.189, 0.144),
                (0.456, 1.21, 0.165, 0.132),
                (0.54, 1.319, 0.153, 0.113),
                (0.679, 1.406, 0.151, 0.096),
                (0.761, 1.426, 0.116, 0.081),
            )
        ],
        FUR,
    )
    for i in range(28):
        t = i / 27
        base = V(
            (0.236 + 0.394 * t, 0.009 * sin(i * 0.955), 1.192 + 0.313 * t + 0.035 * sin(pi * t))
        )
        g.cord(
            [
                base,
                base + V((-0.026, 0, 0.061)),
                base + V((-0.039, 0.009 * sin(i), 0.112 + 0.016 * cos(i * 2))),
            ],
            [0.025, 0.019, 0.005],
            COAL,
            6,
        )
    # Woven cloth over the spine. The edges hang down and end in short tassels.
    for s in (-1, 1):

        def p(x, u):
            return (
                x,
                s * (0.281 * sin(u * pi * 0.559)),
                1.231 + 0.054 * (x / 0.352) ** 2 - 0.431 * u**1.891,
            )

        for a, b, m in (
            (0, 0.82, COLLAR),
            (0.82, 0.88, GOLD),
            (0.88, 0.966, CARMINE),
            (0.966, 1, COLLAR),
        ):
            g.shell(
                [
                    [p(x, u) for u in points(a, b, 9 if a == 0 else 1)]
                    for x in points(-0.349, 0.318, 14)
                ],
                m,
                True,
                s < 0,
            )
        for x in points(-0.334, 0.303, 14):
            q = V(p(x, 1))
            g.tube(q, q - Z * 0.06, 0.009, HEMP, 0.015, n=6)
        g.cord(
            [
                (0.411, s * 0.187, 1.191),
                (0.503, s * 0.163, 1.069),
                (0.58, s * 0.113, 0.971),
                (0.595, s * 0.045, 0.933),
                (0.593, 0, 0.918),
            ],
            0.024,
            JAC,
        )
        g.ball((0.554, 0.138 * s, 0.993), (0.02, 0.019, 0.021), BRASS, 10, 5)
    for x in (-0.212, 0.198):
        g.cord(
            [(x, 0.26 * cos(a), 0.922 + 0.311 * sin(a)) for a in points(0, tau, 26)[:-1]],
            0.02,
            JAC,
            7,
            closed=True,
        )
        g.cord([(x, y, 1.321 - 0.167 * abs(y)) for y in points(-0.327, 0.327, 8)], 0.028, FLAX[1], 7)
    g.lathe(
        (0.616, 0, 0.793), [(0.065, 0), (0.065, 0.014), (0.038, 0.079), (0.011, 0.103)], BRONZE, 13
    )
    g.ball((0.616, 0, 0.786), (0.021, 0.021, 0.023), BRASS, 9, 5)
    g.tube((0.604, 0, 0.863), (0.596, 0, 0.958), 0.011, HEMP, n=6)
    return g


def poll(root):
    g = Mesh()
    # Local muzzle slopes forward and down. The cheekbones are wider than the bridge.
    profile = [
        (-0.116, -0.021, 0.039, 0.073),
        (-0.063, -0.029, 0.091, 0.127),
        (0.019, -0.053, 0.122, 0.148),
        (0.084, -0.087, 0.119, 0.134),
        (0.151, -0.128, 0.106, 0.115),
        (0.234, -0.173, 0.093, 0.098),
        (0.284, -0.214, 0.091, 0.081),
        (0.321, -0.236, 0.079, 0.055),
    ]
    for pts, m in (
        (profile, FUR),
        (
            [
                (0.199, -0.153, 0.098, 0.102),
                (0.245, -0.184, 0.099, 0.104),
                (0.312, -0.223, 0.095, 0.087),
                (0.349, -0.237, 0.074, 0.061),
                (0.366, -0.227, 0.039, 0.035),
            ],
            LIGHT,
        ),
    ):
        g.rings(
            [
                [
                    (x + 0.036 * sin(a), width * cos(a), z + height * sin(a))
                    for a in points(0, tau, 18)[:-1]
                ]
                for x, z, width, height in pts
            ],
            m,
            True,
        )
    g.ball((0.205, 0, -0.264), (0.127, 0.083, 0.055), LIGHT, 14, 8, r=(0, 0.257, 0))
    for s in (-1, 1):
        # Eye socket, iris and upper lid.
        g.ball((0.092, s * 0.112, -0.039), (0.039, 0.014, 0.026), DARK, 16, 7, r=(0, -0.131, 0))
        g.ball((0.096, s * 0.122, -0.039), (0.021, 0.011, 0.016), EYE, 14, 7)
        g.ball((0.103, s * 0.132, -0.033), (0.004, 0.002, 0.004), PAPER, 7, 4)
        g.cord(
            [(0.072, s * 0.119, -0.034), (0.093, s * 0.13, -0.02), (0.123, s * 0.112, -0.028)],
            [0.006, 0.008, 0.003],
            COAL,
            6,
        )
        g.ball((0.332, s * 0.077, -0.214), (0.027, 0.013, 0.016), HOOF, 12, 7, (0, 0.361, -0.48 * s))
        g.cord(
            [(0.348, s * 0.065, -0.273), (0.291, s * 0.092, -0.267), (0.244, s * 0.092, -0.25)],
            [0.004, 0.006, 0.002],
            DARK,
        )
        g.cord(
            [
                (-0.058, 0.073 * s, 0.044),
                (-0.013, 0.131 * s, -0.044),
                (0.111, 0.122 * s, -0.139),
                (0.232, 0.098 * s, -0.194),
            ],
            0.012,
            JAC,
        )
        g.hoop((0.212, 0.103 * s, -0.185), (0, 1, 0), 0.036, 0.007, BRASS, 14)
        g.cord(
            [(0.225, s * 0.107, -0.19), (0.241, s * 0.072, -0.113), (0.253, 0, -0.082)], 0.013, JAC
        )
        g.cord(
            [(0.225, s * 0.107, -0.19), (0.179, s * 0.076, -0.282), (0.169, 0, -0.301)], 0.012, JAC
        )
        g.cord(
            [(0.013, s * 0.118, -0.051), (0.056, s * 0.094, 0.061), (0.077, 0, 0.087)],
            0.014,
            CARMINE,
        )
        for k in range(3):
            g.ball((0.071, s * 0.033 * k, 0.091 - k * 0.007), (0.013, 0.009, 0.01), BRASS, 8, 5)
    for i in range(10):
        a = 0.037 * sin(i * 2.381)
        g.cord(
            [(-0.013, a, 0.087), (0.057, a, 0.118), (0.112, a * 0.874, 0.047 + 0.009 * sin(i))],
            [0.022, 0.014, 0.004],
            COAL,
            6,
        )
    o = g.out("驴首 · poll", parent=root)
    for s in (-1, 1):
        g = Mesh()
        g.rings(
            [
                [
                    (-z * 0.146 + r * cos(a), s * z * 0.239 + w * sin(a), z)
                    for a in points(0, tau, 14)[:-1]
                ]
                for z, r, w in (
                    (0, 0.037, 0.026),
                    (0.04, 0.043, 0.034),
                    (0.116, 0.042, 0.044),
                    (0.188, 0.033, 0.043),
                    (0.24, 0.026, 0.032),
                    (0.274, 0.018, 0.022),
                    (0.303, 0.003, 0.004),
                )
            ],
            DARK,
        )
        g.ball(
            (0.014, s * 0.039, 0.146), (0.018, 0.033, 0.109), LIGHT, 12, 7, (-s * 0.258, -0.208, 0)
        )
        ear = g.out("驴耳", (-0.028, s * 0.056, 0.023), o)

        def twitch(t):
            return None, (
                s * (-0.152 - 0.176 * ramp(t, 0.38, 1.12, 1.3, 1.74)),
                0.228 * sin(t * pi + 0.41 * s),
                s * 0.073,
            )

        animate(ear, between(0, 2.0, 3), twitch, True)
    return o


def trunk_shift(t):
    q = t * FPS / P
    return V((0.009 * cos(tau * q), 0.019 * sin(tau * q), 0.022 * cos(2 * tau * q + 0.81)))


def nod(t):
    a = t * FPS / P * tau
    return V((0.711 + 0.018 * sin(2 * a), 0.033 * cos(a), 1.428 + 0.037 * cos(2 * a + 0.43))), Euler(
        (0.042 * sin(a), 0.119 + 0.087 * sin(2 * a + 0.414), 0.073 * cos(a))
    )


def legset(t):
    g = Mesh()
    q = t * FPS / P

    def section(p, r, d):
        return [(p.x + r * cos(a), p.y + d * sin(a), p.z) for a in points(0, tau, 12)[:-1]]

    for s in (-1, 1):
        for fore in (-1, 1):
            phase = (q + 0.5 * (s == 1) + 0.252 * (fore > 0)) % 1.0
            dx, dy, dz, tilt = step(phase, F * P / FPS, 1)
            air = sin(pi * clamp((phase - 0.577) / 0.423))
            foot = V(
                (dx + (0.431 if fore == 1 else -0.483), s * (0.146 + 0.013 * air), dz + 0.015 * air)
            )
            angle = Euler((0, tilt, 0)).to_matrix()
            fet = foot + angle @ V((-0.025, 0, 0.138))
            st = V((0.348 if fore == 1 else -0.456, s * 0.127, 0.927)) + trunk_shift(t)
            if fore > 0:
                k = pole_joint(st, fet, (1, 0.044 * s, 0), 0.426, 0.417)
                k.x -= 0.084 - 0.047 * air
                a = mix(k, st, 0.639) - V((0.046, 0, 0))
                leg = [
                    (fet, 0.043, 0.038),
                    (mix(fet, k, 0.109), 0.032, 0.032),
                    (mix(fet, k, 0.787), 0.032, 0.031),
                    (k, 0.048, 0.042),
                    (mix(k, a, 0.331), 0.065, 0.059),
                    (a, 0.096, 0.081),
                    (mix(a, st, 0.481), 0.126, 0.095),
                    (st, 0.139, 0.098),
                    (st + V((0.057, 0, 0.145)), 0.089, 0.073),
                ]
            else:
                k = pole_joint(st, fet, (-1, 0.061 * s, 0), 0.489, 0.374)
                a = mix(k, st, 0.57) + V((0.122 + 0.074 * air, 0, -0.007))
                leg = [
                    (fet, 0.044, 0.039),
                    (mix(fet, k, 0.182), 0.031, 0.03),
                    (mix(fet, k, 0.822), 0.041, 0.038),
                    (k, 0.062, 0.049),
                    (mix(k, a, 0.421), 0.084, 0.063),
                    (a, 0.139, 0.088),
                    (mix(a, st, 0.632), 0.16, 0.113),
                    (st, 0.16, 0.106),
                    (st + V((0.044, 0, 0.117)), 0.125, 0.091),
                ]
            rows = [section(*v) for v in leg]
            g.rings(rows[:3], DARK, False)
            g.rings(rows[2:], FUR, False)
            g.ball(fet, (0.047, 0.046, 0.058), DARK, 11, 6)
            g.tube(foot + angle @ V((0, 0, 0.062)), fet, 0.044, DARK, 0.032, n=9, smooth=True)
            # Slightly flared oval hoof, with the sole following the tangent.
            g.rings(
                [
                    [
                        foot + angle @ V((cx + rx * cos(a), ry * sin(a), z))
                        for a in points(0, tau, 13)[:-1]
                    ]
                    for z, cx, rx, ry in (
                        (0.002, 0.013, 0.074, 0.057),
                        (0.016, 0.013, 0.074, 0.056),
                        (0.067, 0.001, 0.06, 0.05),
                        (0.086, -0.003, 0.048, 0.044),
                    )
                ],
                HOOF,
            )
    return g


def tail(t):
    g = Mesh()
    a = tau * t / 2.67
    path = [
        (
            -0.653 - 0.17 * u - 0.059 * sin(3.31 * u),
            0.046 * sin(a - 5 * u) + 0.151 * u * sin(a - 3 * u),
            1.079 - 0.814 * u,
        )
        for u in points(0, 1, 17)
    ]
    g.cord(path, [mix(0.052, 0.018, u) for u in points(0, 1, 17)], DARK, 7)
    for j in range(10):
        g.cord(
            [
                V(p) + unit(j * 2.31) * 0.034 * (0.242 + 0.821 * i / 6)
                for i, p in enumerate(path[-7:])
            ],
            [0.016, 0.014, 0.013, 0.014, 0.011, 0.009, 0.003],
            COAL,
            5,
        )
    return g


def unit(a):
    return V((cos(a), sin(a), 0))


def donkey_pose(t, station0=PACK_STATION):
    x, z, a = road(station0, -1, F, t)
    return V((x, Y, z + 0.004)), Euler((0, -a, pi))


def pack_animal():
    root = obj("驮驴 · donkey")
    frames = samples(0, LAST + 1, 4)
    animate(root, frames, donkey_pose)
    base = body().out("驴身与鞍", parent=root)
    gait = samples(1, P + 1, 2)
    animate(base, gait, lambda t: (trunk_shift(t), None), True)
    head = poll(base)
    animate(head, gait, nod, True)
    feet = shape_sequence("驴蹄 · four-beat gait", root, gait, legset, True)
    # Quadratic correction for widely spaced hooves on the vertical curve.
    # A flat tangent is accurate at the girth, less so at full stride.
    ground = Field("四蹄踏坡 · crown correction", [("Bend", "Float", 0.0)])
    xfield, _, height = ground.xyz
    a = ground.saturate(ground.fit(height, -2.734, 1.47))
    shift = ground.mul(ground.mul(a, ground.sq(xfield)), ground.io["Bend"])
    ground.finish(ground.combine(0, 0, shift))
    modifier = ground.bind(feet, "曲率 · curvature")

    def bending(t):
        x = donkey_pose(t)[0].x
        d2 = (slope(x + 0.173) - slope(x - 0.173)) / 0.346
        return {"Bend": d2 * 0.5 / hypot(1, slope(x)) ** 3}

    ground.keys(modifier, frames, bending)
    shape_sequence("鬃尾", base, between(0, 2.667, 3), tail, True)
    for s in (-1, 1):
        g = Mesh()
        for j in (-1, 1):
            g.cord(
                [
                    (0.196 * j, 0.218 * s, 1.274),
                    (0.212 * j, 0.345 * s, 1.117),
                    (0.206 * j, 0.37 * s, 0.894),
                ],
                0.014,
                HEMP,
            )
        # Tight cloth hampers fit between the neighbouring streams of traffic.
        for a in (0, 1):
            g.ball((0, s * 0.315, 0.97 + 0.164 * a), (0.283, 0.121, 0.116), STRAW[2 + a], 14, 8)
            for k in (-1, 1):
                g.cord(
                    [
                        (0.15 * k, s * (0.317 + 0.112 * cos(t)), 0.97 + 0.164 * a + 0.107 * sin(t))
                        for t in points(0, tau, 18)[:-1]
                    ],
                    0.012,
                    HEART,
                    5,
                    closed=True,
                )
        g.out("驮包 · hampers", parent=base)
    # The handler walks ahead. The lead shares exactly the coordinates of the
    # hand and cheek ring, with a variable catenary approximation in between.
    p0 = PACK_STATION - 2.91
    lead_y = Y + 0.124
    period = 27

    def action(t):
        q = t * FPS / period
        h, w, a, b = rhythm(q)
        return dict(
            hips=(0, w, h),
            feet=pair(q, F * period / FPS),
            lean=(0.046 * b, 0.131, -0.14 + 0.061 * a),
            hands={
                -1: hold((0.041, -0.311, h - 0.081 + 0.032 * b), (-1, 0, 0)),
                1: hand((0.129 - 0.231 * a, 0.232, h - 0.138 + 0.061 * a * a)),
            },
            elbows={s: (-0.833, 0.258 * s, -0.491) for s in (-1, 1)},
            nod=(0.018 * w, 0.069, -0.253 + 0.053 * a),
        )

    lead = human(
        282,
        angle=pi,
        name="牵驴",
        dye=DYE[10],
        hat="scarf",
        role="walk",
        pose=action,
        beard=2,
        frames=samples(1, 1 + period, 2),
        cycle=True,
    )
    place_path(lead, p0, lead_y, -1, F)

    def line(t):
        c, angle = donkey_pose(t)
        j, r = nod(t)
        start = c + angle.to_matrix() @ (
            trunk_shift(t) + j + r.to_matrix() @ V((0.213, -0.103, -0.185))
        )
        x, z, b = road(p0, -1, F, t)
        end = V((x, lead_y, z)) + Matrix.Rotation(pi, 3, "Z") @ action(t)["hands"][-1][0]
        return sag(start, end, 0.236 + 0.038 * sin(t * 3.7), 16) + [
            end + V((-0.173, 0, -0.061)),
            end + V((-0.26, -0.011, -0.384)),
        ]

    moving_cord("牵驴缰 · lead", None, samples(1, LAST, 3), line, 0.013, JAC)
    return root


def chair():
    # An arched reed lid and hanging side curtains, like the tiny box in S03.
    g = Mesh()
    for z, w, d, h, m in (
        (-0.689, 1.014, 0.713, 0.111, HEART),
        (-0.608, 0.932, 0.661, 0.071, FLAX[1]),
        (-0.511, 0.887, 0.632, 0.19, LITTER),
        (-0.389, 0.941, 0.659, 0.059, HEART),
        (0.647, 1.015, 0.705, 0.09, HEART),
        (0.702, 1.058, 0.742, 0.037, PINE),
    ):
        g.box((0, 0, z), (w, d, h), m)
    for s in (-1, 1):
        y = 0.322 * s
        g.box((0, y, 0.122), (0.916, 0.045, 1.069), DYE[4])
        g.box((0, y, 0.223), (0.522, 0.056, 0.451), SHADOW)
        for j in range(11):
            x = 0.414 * (j / 5 - 1)
            g.box((x, y + s * 0.042, 0.26), (0.030, 0.034, 0.416), TEAK[4])
        for h in (0.042, 0.487, 0.513):
            g.box((0, y + s * 0.039, h), (0.897, 0.041, 0.049), FLAX[1])
        for j in (-1, 1):
            x = j * 0.444
            g.box((x, y, 0.043), (0.064, 0.081, 1.316), HEART)
            for z in (-0.401, -0.289, 0.454, 0.519):
                g.box((x, y, z), (0.085, 0.097, 0.027), BRONZE)
            for z in (-0.217, -0.166, 0.597):
                g.box((0, y + s * 0.038, z), (0.862, 0.017, 0.014), DYE[5])
        x = s * 0.435
        g.box((x, 0, 0.116), (0.044, 0.588, 1.059), DYE[4])
        # Rolled blind and the fine divisions of a reed screen.
        g.tube((x + s * 0.029, -0.327, 0.502), (x + s * 0.029, 0.327, 0.502), 0.074, STRAW[0], n=13)
        for h in points(-0.288, 0.451, 25):
            g.box((x + s * 0.048, 0, h), (0.027, 0.501, 0.026), STRAW[2])
        for a in (-1, 1):
            b = a * 0.202
            g.tube((x + s * 0.067, b, -0.289), (x + s * 0.067, b, 0.441), 0.008, LINE)
            g.hoop((x + s * 0.029, b, 0.502), (0, 1, 0), 0.078, 0.011, LINE, 12)
            g.tube((x + s * 0.083, b, 0.288), (x + s * 0.083, b, 0.457), 0.011, LINE)
            g.tube((x + s * 0.083, b, 0.239), (x + s * 0.083, b, 0.334), 0.032, CARMINE, 0.019)
    roof = [
        (x, y, 0.724 + 0.128 * (1 - (x / 0.576) ** 2))
        for y in (-0.418, 0.418)
        for x in points(-0.576, 0.576, 18)
    ]
    g.shell([roof[:19], roof[19:]], COLLAR, True)
    for y in (-0.418, 0.418):
        g.cord(
            [(x, y, 0.724 + 0.128 * (1 - (x / 0.576) ** 2)) for x in points(-0.576, 0.576, 19)],
            0.029,
            HEART,
            7,
        )
    for j in range(15):
        x = (j - 7) * 0.0795
        z = 0.724 + 0.128 * (1 - (x / 0.576) ** 2)
        g.tube((x, -0.429, z), (x, 0.429, z), 0.017, TEAK[4], n=7)
    return g


def litter():
    p0 = station(-7.328) + 3.41 * 4.312
    y = 0.533
    half = 1.436
    period = 28
    carry = {}

    def actor(s, t):
        q = t * FPS / period + (0.082 if s < 0 else 0)
        h, w, a, b = rhythm(q)
        grips = {i: hold((0.313, i * 0.225, h + 0.507), (-1, 0, 0)) for i in (-1, 1)}
        return dict(
            hips=(0, w * 0.68, h),
            lean=(0.043 * b, 0.169 - 0.023 * a, 0.02 * a),
            feet=pair(q, F * period / FPS),
            nod=(0.017 * a, 0.139 + 0.035 * a, 0.136 * b),
            hands=grips,
        )

    def bearing(s, t):
        x, z, a = road(p0 - half * s, -1, F, t)
        return V((x - 0.037, y, z + actor(s, t)["hips"][2] + 0.507))

    for s in (-1, 1):
        o = human(
            285 + (s > 0),
            angle=pi,
            name="舁夫",
            dye=DYE[13 if s < 0 else 8],
            hat="scarf",
            role="street",
            pose=lambda t: actor(s, t),
            frames=samples(1, period + 1, 2),
            cycle=True,
            fine=False,
        )
        place_path(o, p0 - half * s, y, -1, F)
    frames = samples(0, LAST + 1, 3)
    for d in (-1, 1):

        def paths(t):
            delta = YM * (d * 0.225)
            a, b = bearing(1, t) + delta, bearing(-1, t) + delta
            return [
                mix(a, b, u)
                + V((0, d * 0.148 * ramp(u, 0.099, 0.27, 0.73, 0.901), -0.051 * sin(u * pi)))
                for u in points(-0.2, 1.2, 32)
            ]

        moving_cord("轿杠 · shaft", None, frames, paths, 0.038, FLAX[1], n=8)
        for u in (0.342, 0.658):

            def join(t):
                a, b = bearing(1, t), bearing(-1, t)
                diff = YM * d * 0.373
                return [
                    mix(a, b, u) + diff - Z * 0.039,
                    anchor(a, b) + V((2.62 * (u - 0.5), d * 0.348, -0.323)),
                ]

            moving_cord("轿绊 · brace", None, frames, join, 0.037, HEART, 7)
    o = chair().out("小轿 · curtained litter")

    def sway(t):
        p = anchor(bearing(-1, t), bearing(1, t))
        p.z -= 0.132
        return p, (0.019 * cos(t * tau * FPS / period), 0.027 * sin(t * tau * FPS / period), 0)

    animate(o, frames, sway)
    return o


def passage():
    section("46  舆马   •   Caravan")
    pack_animal()
    litter()
