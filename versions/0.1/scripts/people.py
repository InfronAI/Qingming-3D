"""Local-time crowd animation with floor-aware steps, tailored robes and working hands."""

from palette import *
from forms import cubic, sweep, hoop
from costume import torso, cuffed_arm, skirt_shapes, linen, cord, indigo, wax
from footing import Footing

skin = mat("Ochre skin", "d5956a", 0.57)
hair = mat("Hair", "291b19", 0.48)
hat = grain(mat("Straw hat", "c59150", 0.64), 38, 0.24, (1, 1, 4), 0.0007)
straw = mat("Hat binding", "876039", 0.76)
lips = mat("Painted red", "944531", 0.64)
socks = mat("Socks", "beac8a", 0.74)
skins = [
    skin,
    mat("Blush", "e0a67a", 0.51),
    mat("Umber skin", "b87449", 0.58),
    mat("Coral clay", "d68d65", 0.56),
]
dyed = [
    grain(mat("Weave " + str(i), v, 0.73), 41, 0.135, bump=0.00041)
    for i, v in enumerate(
        (
            "447776",
            "debb7d",
            "b85136",
            "5c826f",
            "954f43",
            "be823c",
            "344c5a",
            "d6c7a3",
            "976543",
            "58808b",
            "673e42",
            "c68e72",
            "4e5f6c",
            "74885c",
            "366869",
            "c7813f",
            "87765e",
            "beb299",
        )
    )
]


def head(g, p, style, detail=True, complexion=skin):
    x, y, z = p
    g.eyelids = []
    if S.name == "market":
        from market_detail import comb

        comb(g, style, p)
    g.ball((x, y, z), (0.12, 0.104, 0.147), complexion, 22, 16)
    g.ball((x - 0.044, y, z + 0.048), (0.115, 0.108, 0.131), hair, 20, 14)
    # A shaped hairline wraps the temples and lowers slightly at the centre part.
    if style % 4 in (2, 3):

        def coiffure(t, u):
            arch = 0.29 + 0.19 * abs(sin(2 * t)) + 0.078 * cos(5 * t + 0.47 * style)
            line = arch * max(0, cos(t)) ** 0.61 - 0.33 * (1 - cos(t)) ** 1.35
            a = mix(line, 1.56, u)
            return (
                x + 0.126 * cos(a) * cos(t) - u * 0.011,
                y + 0.11 * cos(a) * sin(t),
                z + 0.161 * sin(a),
            )

        g.rings(
            [[coiffure(j * tau / 36, i / 12) for j in range(36)] for i in range(13)], hair, False
        )
        for side in (-1, 1):
            for t in (0.54, 0.811, 1.14):
                sweep(
                    g,
                    [
                        V(coiffure(t * side + side * 0.291 * i / 9, i / 9)) + V((0, 0, 0.0006))
                        for i in range(10)
                    ],
                    0.0022,
                    ink,
                    5,
                )
    g.ball((x + 0.115, y, z - 0.013), (0.015, 0.014, 0.022), complexion, 12, 10)
    for s in [-1, 1]:
        g.ball((x - 0.009, y + s * 0.101, z - 0.009), (0.017, 0.013, 0.031), complexion, 10, 7)
        if detail:
            first_eye = len(g.verts)
            g.ball(
                (x + 0.11, y + s * 0.043, z + 0.011),
                (0.007, 0.013, 0.007),
                ink,
                12,
                8,
                r=(0, 0, s * 0.4),
            )
            g.ball((x + 0.117, y + s * 0.043, z + 0.013), (0.0018,) * 3, linen, 7, 5)
            g.eyelids.append((first_eye, len(g.verts)))
            sweep(
                g,
                cubic(
                    (x + 0.119, y + s * 0.023, z + 0.028),
                    (x + 0.113, y + s * 0.035, z + 0.035),
                    (x + 0.109, y + s * 0.047, z + 0.036),
                    (x + 0.092, y + s * 0.07, z + 0.028),
                    6,
                ),
                (0.0012, 0.0037, 0.004, 0.004, 0.0031, 0.0019, 0.0007),
                hair,
                6,
            )
    sweep(
        g,
        cubic(
            (x + 0.109, y - 0.021, z - 0.051),
            (x + 0.115, y - 0.008, z - 0.056),
            (x + 0.115, y + 0.009, z - 0.056),
            (x + 0.109, y + 0.021, z - 0.051),
            6,
        ),
        0.0036,
        lips,
        6,
    )
    if style % 7 in (0, 1, 5):
        for s in (-1, 1):
            g.ball(
                (x + 0.112, y + s * 0.021, z - 0.038),
                (0.005, 0.024, 0.005),
                hair,
                12,
                8,
                r=(-s * 0.25, 0, s * 0.18),
            )
        if style % 2:
            g.ball((x + 0.084, y, z - 0.111), (0.025, 0.053, 0.061), hair, 16, 10, (0, 0.29, 0))
    if style % 4 == 0:
        g.lathe(
            p,
            [
                (0.309, 0.089),
                (0.314, 0.098),
                (0.239, 0.123),
                (0.134, 0.175),
                (0.031, 0.247),
                (0.014, 0.248),
            ],
            hat,
            36,
        )
        for r, height in ((0.311, 0.096), (0.233, 0.127), (0.137, 0.174)):
            hoop(g, (x, y, z + height), r, 0.0042, straw, 36, 4)
        for i in range(14):
            a = i * tau / 14
            sweep(
                g,
                [
                    (x + r * cos(a), y + r * sin(a), z + dz)
                    for r, dz in [(0.314, 0.099), (0.235, 0.127), (0.134, 0.179), (0.024, 0.249)]
                ],
                0.0026,
                straw,
                5,
            )
        for s in (-1, 1):
            sweep(
                g,
                [
                    (x + 0.042, y + 0.17 * s, z + 0.123),
                    (x + 0.04, y + s * 0.106, z - 0.036),
                    (x + 0.072, y + 0.036 * s, z - 0.143),
                    (x + 0.079, y, z - 0.158),
                ],
                0.0034,
                straw,
                6,
            )
    elif style % 4 == 1:
        g.lathe(
            p,
            [(0.127, 0.071), (0.132, 0.099), (0.119, 0.16), (0.093, 0.207), (0.061, 0.213)],
            ink,
            24,
        )
        hoop(g, (x, y, z + 0.084), 0.129, 0.009, indigo, 24)
        for s in (-1, 1):
            g.beam((x - 0.1, y, z + 0.123), (x - 0.184, y + 0.24 * s, z + 0.107), 0.019, ink, 0.041)
    else:
        g.ball((x - 0.07, y, z + 0.181), (0.069, 0.078, 0.079), hair, 18, 11)
        hoop(g, (x - 0.062, y, z + 0.135), 0.077, 0.008, cloths[4], 20, 5)
        g.tube((x - 0.081, y - 0.105, z + 0.175), (x - 0.081, y + 0.106, z + 0.193), 0.0055, gilt)
        if style % 4 == 3:
            for k in range(5):
                g.ball(
                    (
                        x - 0.068 + 0.022 * cos(k * tau / 5),
                        y - 0.081,
                        z + 0.172 + 0.022 * sin(k * tau / 5),
                    ),
                    (0.015,) * 3,
                    cloths[2],
                    8,
                    5,
                )
            g.ball((x - 0.068, y - 0.092, z + 0.172), (0.012,) * 3, gilt, 8, 6)


def trouser(root, idx):
    parts = []
    color = [indigo, cloths[6], dyed[12], dyed[16]][idx % 4]
    for limb in range(2):
        g = Mesh()
        profile = (
            [(0.075, -0.02), (0.083, 0.18), (0.079, 0.53), (0.075, 0.864), (0.068, 1.08)]
            if not limb
            else [
                (0.068, -0.09),
                (0.076, 0.059),
                (0.077, 0.19),
                (0.07, 0.414),
                (0.061, 0.56),
                (0.069, 0.647),
                (0.067, 0.697),
                (0.053, 0.73),
            ]
        )
        g.lathe((0, 0, 0), profile, color, 14)
        if limb:
            g.lathe(
                (0, 0, 0),
                [(0.054, 0.689), (0.055, 0.757), (0.043, 0.98), (0.046, 1.034)],
                socks,
                14,
            )
            for j in range(3):
                g.lathe(
                    (0, 0, 0),
                    [
                        (0.056 - 0.003 * j, 0.772 + 0.088 * j),
                        (0.056 - 0.003 * j, 0.805 + 0.088 * j),
                    ],
                    cloths[8],
                    12,
                    closed=False,
                )
        parts.append(g.out("Leg", parent=root))
    g = Mesh()
    for height, sx, sy, m in [(0.05, 0.136, 0.06, ink), (0.015, 0.138, 0.062, socks)]:
        g.ball((0.048, 0, height), (sx, sy, 0.052 if m == ink else 0.014), m, 16, 9)
    g.ball((0.149, 0, 0.057), (0.038, 0.05, 0.036), ink, 12, 7)
    parts.append(g.out("Shoe", parent=root))
    return parts


def provisions(parent, idx):
    g = Mesh()
    if idx % 3:
        g.ball((-0.199, 0, 1.222), (0.151, 0.196, 0.14), dyed[(idx + 6) % 18], 20, 10)
        for offset in (-0.071, 0.071):
            sweep(
                g,
                [
                    (-0.226, offset, 1.358),
                    (-0.306, offset, 1.308),
                    (-0.343, offset, 1.229),
                    (-0.322, offset, 1.159),
                    (-0.228, offset, 1.104),
                ],
                0.014,
                cord,
                8,
            )
        for s in (-1, 1):
            sweep(
                g,
                cubic(
                    (-0.19, s * 0.073, 1.28),
                    (-0.132, s * 0.163, 1.628),
                    (0.156, s * 0.116, 1.561),
                    (0.171, s * 0.016, 1.146),
                    13,
                ),
                0.018,
                dyed[(idx + 6) % 18],
                8,
            )
            g.ball((-0.199 + 0.036 * s, 0, 1.351), (0.046, 0.056, 0.04), dyed[(idx + 6) % 18])
    else:
        # Light wicker pack with a staggered over-under weave.
        for j in range(11):
            r = 0.116 + 0.0045 * j
            dz = 1.032 + 0.031 * j
            g.lathe(
                (-0.24, 0, dz),
                [(r, 0), (r + 0.009, 0.008), (r + 0.009, 0.025), (r, 0.031)],
                hat if j % 2 else oak,
                22,
                closed=False,
            )
        for j in range(12):
            a = j * tau / 12
            g.tube(
                (-0.24 + 0.119 * cos(a), 0.119 * sin(a), 1.032),
                (-0.24 + 0.175 * cos(a), 0.175 * sin(a), 1.378),
                0.007,
                straw,
                n=5,
            )
        for s in (-1, 1):
            sweep(
                g,
                cubic(
                    (-0.238, 0.126 * s, 1.32),
                    (-0.076, s * 0.18, 1.594),
                    (0.207, s * 0.116, 1.514),
                    (0.095, s * 0.148, 1.049),
                    12,
                ),
                0.011,
                straw,
                6,
            )
        hoop(g, (-0.24, 0, 1.371), 0.171, 0.015, straw, 22)
        for i in range(7):
            g.ball(
                (-0.24 + 0.092 * cos(i * 2.41), 0.086 * sin(i * 2.41), 1.374 + i * 0.007),
                (0.069, 0.062, 0.073),
                [dyed[15], greens[2], red][i % 3],
                10,
                6,
            )
    g.out("Travelling bundle", parent=parent)


def rower_rig(root, idx, complexion, m, accent):
    from costume import bent_sleeve

    def motion(f):
        a = 0.084 * f + 2.33 * idx
        # Lead with the outboard hand. Keeping the grip apart in Y clears the brim,
        # while the lower hand pushes the foot of the quant beyond the gunwale.
        low = V((0.575 + 0.009 * cos(a), -0.146 + 0.126 * sin(a), 1.037 + 0.064 * cos(a)))
        high = V((0.345 + 0.012 * cos(a), 0.268 - 0.049 * sin(a), 1.463 + 0.057 * cos(a)))
        return low, high

    g = Mesh()
    g.lathe((0, 0, 0), [(0.021, -2.55), (0.024, -2.21), (0.019, 0.79), (0.014, 1.22)], wood, 12)
    for i in range(9):
        hoop(g, (0, 0, -0.112 + i * 0.017), 0.023, 0.009, cord, 10, 5)
    bar = g.out("Quant", parent=root)
    holders = []
    for i, s in enumerate((-1, 1)):

        def sleeve(f):
            pt = motion(f)[i]
            shoulder = V((0, s * 0.204, 1.311))
            wrist = pt + V((-0.108, 0, -0.024))
            distance = (shoulder - wrist).length
            elbow = 0.5 * (shoulder + wrist) + V((-0.044, s * 0.093, -0.63)) * sqrt(
                max(0, 0.305**2 - 0.25 * distance * distance)
            )
            return shoulder, elbow, wrist, pt

        bent_sleeve(root, "Quant sleeve", sleeve, m, accent, 6, False)
        g = Mesh()
        g.ball((-0.062, 0, 0), (0.079, 0.046, 0.05), complexion)
        for j in range(4):
            g.ball((0.012, -0.026 + 0.017 * j, -0.012), (0.029, 0.012, 0.042), complexion, 9, 6)
        g.ball((-0.008, s * 0.028, 0.02), (0.039, 0.019, 0.021), complexion)
        holders.append(g.out("Quant hand", parent=root))
    for f in range(0, S.frame_end + 2):
        low, high = motion(f)
        key(bar, f, location=low, rotation_euler=(high - low).to_track_quat("Z", "Y").to_euler())
        for hand, point in zip(holders, (low, high)):
            key(hand, f, location=point)


def person(idx, start, angle=0, speed=0, ground=lambda x, y: 1.65, parent=None):
    rng = random.Random(35716 + idx)
    crew = parent is not None
    root = obj(f"pedestrian_{idx:02}", parent=parent, r=(0, 0, angle))
    stature = 1 if crew else rng.uniform(0.912, 1.072)
    root.scale = (stature,) * 3
    duration = rng.uniform(0.952, 1.103) if speed > 0.7 else rng.uniform(1.167, 1.41)
    # Shorter steps on the steep haunch of an arch keep the two feet within
    # leg reach. Channel timing stays continuous between the gate and street.
    if speed and idx < 100:
        diffs = [
            abs(
                ground(start[0] + cos(angle) * k + 0.2, start[1])
                - ground(start[0] + cos(angle) * k - 0.2, start[1])
            )
            / 0.4
            for k in (0, speed * 4, speed * 8)
        ]
        steep = ease(max(diffs) / 0.62)
        duration *= 1 - 0.196 * steep
        speed *= 1 - 0.25 * steep
    phase = rng.random()
    root["mps"] = speed
    root["period"] = duration
    root["phase"] = phase
    style = 0 if crew else idx
    m = dyed[(idx * 7 + 3) % 18]
    accent = rng.choice([indigo, dyed[10], dyed[6], dyed[16], dyed[2]])
    complexion = skins[idx % 4]
    if idx == 24:
        # Reintroduce the orange-robed seller at the bridge stall.
        m = cloths[2]
    g = Mesh()
    hem = 0.611 + rng.uniform(-0.028, 0.042) if speed or crew else rng.choice([0.231, 0.204, 0.528])
    # A cross-slope moves the supporting knees to different heights. Cut
    # extra fabric around the bent knee on long robes only.
    x, y = start
    dx, dy = -sin(angle) * 0.1, cos(angle) * 0.1
    inclined = hem < 0.4 and abs(ground(x + dx, y + dy) - ground(x - dx, y - dy)) > 0.003
    torso(g, m, accent, complexion, hem, walk=bool(speed or crew or inclined), idx=idx)
    body = g.out("Robe", parent=root)
    # A stationary trader on the arch also bends the uphill knee.
    pleats = skirt_shapes(body)
    g = Mesh()
    head(g, (0, 0, 0), style, True, complexion)
    face = g.out("Gaze", (0.012, 0, 1.572), body)
    close = S.name == "market" and not crew and idx <= 26
    flex = []
    if close:
        from market_detail import blink, forearm

        blink(face, g.eyelids, idx)
    if speed and not crew and idx % 5 in (0, 1):
        provisions(body, idx)
    legs, arms = [], []
    for side in (-1, 1):
        legs.append(trouser(root, idx))
        if not crew:
            g = Mesh()
            idle = not speed and (side == 1 or (idx % 7 == 0 and idx != 7))
            cuffed_arm(g, m, accent, complexion, idle, idx)
            arm = g.out("Sleeve", (0, side * (0.197 if close else 0.219), 1.306), body)
            if close and speed:
                flex.append(forearm(arm))
            arm["present"] = idle
            arms.append(arm)
            if not speed and side == 1 and idx % 3 == 0 and idx not in (7, 9, 24, 26):
                fan = Mesh()
                handle = V((0.434, 0, -0.419))
                axis = V((-0.26, 0, 0.966))
                fan.tube(handle - axis * 0.108, handle + axis * 0.192, 0.0094, wood, n=9)
                for j in range(18):
                    a = -0.978 + j * 1.956 / 18
                    b = a + 1.956 / 18

                    def edge(t, r):
                        return (
                            handle
                            + axis * (0.038 + r * cos(t))
                            + V((sin(t) * 0.035, r * sin(t), 0))
                        )

                    fan.part(
                        [edge(a, 0.099), edge(a, 0.297), edge(b, 0.297), edge(b, 0.099)],
                        [(0, 1, 2, 3)],
                        linen,
                    )
                    fan.tube(handle + axis * 0.031, edge(a, 0.297), 0.0034, straw, n=5)
                fan.out("Paper fan", parent=arm)
            if idx == 24 and side == 1:
                from props import pear

                display = Mesh()
                pear(display, (0.425, 0, -0.381), 0.059, 1, 5)
                display.out("Fruit sample", parent=arm)
    if crew:
        rower_rig(root, idx, complexion, m, accent)
    else:
        floor = Footing(legs[0][2], angle, stature, ground)

    def pos(t):
        x = start[0] + speed * t * cos(angle)
        y = start[1] + speed * t * sin(angle)
        return V((x, y, ground(x, y)))

    def terrain(p):
        tangent = V((cos(angle) * 0.011, sin(angle) * 0.011, 0))
        a, b = p + tangent, p - tangent
        return atan2(ground(a.x, a.y) - ground(b.x, b.y), 0.022)

    # Feet are anchored during stance in world coordinates, including slopes.
    # A smoother double-support transition lets the hips follow the planted ankle.
    # Common sample grid and handles across the gate cut, including subframes.
    offset, sequence_length = street_clock()
    if speed:
        frames = [k * 0.5 for k in range(-2, sequence_length * 2 + 6)]
        # An exact key at every transfer keeps either supporting foot fixed
        # even inside the shutter interval. Avoid merging very close keys.
        half_period = duration * fps / 2
        for k in range(-1, int(sequence_length / half_period) + 5):
            contact = 1 + (k - 2 * phase) * half_period
            if -1 < contact < sequence_length + 2 and abs(contact - round(2 * contact) / 2) > 0.005:
                frames.append(contact)
        frames.sort()
    else:
        first = -13 if S.name in ("gate", "street") else 1
        frames = range(first, sequence_length + 21, 7)
    for frame in frames:
        f = frame - offset
        t = (frame - 1) / fps
        c = t / duration + phase
        loc = pos(t)
        ankle = []
        for i, s in enumerate((-1, 1)):
            u = (c + 0.5 * i) % 1
            step_time = t + duration * (0.25 - u + (ease(2 * u - 1) if u > 0.5 else 0))
            spot = pos(step_time)
            foot = (spot - loc) / stature
            x = foot.x * cos(angle) + foot.y * sin(angle)
            a = terrain(spot)
            height = (
                (0.096 if speed > 0.67 else 0.067) * (1 - 0.54 * abs(a)) * sin((u - 0.5) * tau) ** 2
                if speed and u > 0.5
                else 0
            )
            lift = (
                0.21 * sin((u - 0.5) * tau * 2) * sqrt(height / 0.104)
                if speed and height > 0
                else 0
            )
            sole = V((x, s * 0.101, foot.z + height))
            roll = 0
            if crew:
                sole.x += s * 0.071
                sole.y = s * 0.147
                px, py = loc.x + sole.x, loc.y + sole.y
                roll = atan2(ground(px, py + 0.02) - ground(px, py - 0.02), 0.04)
                sole.z = ground(px, py) - loc.z + 0.00208 / cos(roll)
            else:
                roll, floor_z = floor.pose(spot, sole.y, a, lift, height)
                sole.z = (floor_z - loc.z) / stature
            # Rotate about the shoe origin so a supporting sole lies tangent to the deck.
            key(legs[i][2], f, location=sole, rotation_euler=(roll, -a + lift, 0))
            b = sole + V(
                (-0.067 * sin(a) * cos(roll), -0.079 * sin(roll), 0.079 * cos(a) * cos(roll))
            )
            ankle.append(b)
        if speed:
            # Use both targets for the reach constraint. The extra 9 mm of bend
            # prevents an abrupt knee reversal at the end of a long stride.
            slope = terrain(loc)
            hips = 0.863 + 0.025 * sin(tau * c) ** 2 - 0.093 * abs(slope)
            # On a ramp, the back leg straightens at toe-off while the uphill
            # knee flexes. Use a smooth soft limit instead of snapping the pelvis.
            reach = min(b.z + sqrt(max(0.22, 0.853**2 - b.x**2)) for b in ankle)
            distance = hips - reach
            hips -= 0.5 * (distance + sqrt(distance * distance + 0.000196))
            bounce = hips - 0.891
            yaw = 0.054 * sin(tau * c)
            lean = 0.025 - 0.047 * terrain(loc)
            shift = 0.017 * sin(tau * c)
        else:
            hips = 0.872 if crew else 0.891
            bounce = hips - 0.891 + 0.0041 * sin(c * 2)
            yaw = 0.043 * sin(1.34 * c + idx)
            lean = 0.054 + 0.021 * cos(0.084 * f + 2.33 * idx) if crew else 0.011 * sin(c * 2 + idx)
            shift = 0
        key(root, f, location=loc)
        key(body, f, location=(-0.89 * lean, shift, bounce), rotation_euler=(0, lean, yaw))
        head_yaw = 0.134 * sin(t * 1.57 + idx) + 0.097 * cos(t * 0.79 + idx * 6)
        if not speed:
            head_yaw += 0.152 * sin(t * 0.87 + idx)
        key(
            face,
            f,
            rotation_euler=(
                0.021 * cos(t * 1.86 + idx),
                0.048 + 0.054 * sin(t * 1.33 + idx),
                head_yaw,
            ),
        )
        for i, s in enumerate((-1, 1)):
            u = (c + 0.5 * i) % 1
            a = V((0, s * 0.101 + shift, hips))
            b = ankle[i]
            v = b - a
            pole = V((-v.z, 0, v.x)).normalized()
            knee = (a + b) / 2 + pole * sqrt(max(0.0004, 0.414**2 - 0.25 * v.length_squared))
            for part, l, r in zip(legs[i][:2], (a, knee), (knee, b)):
                direction = r - l
                theta = atan2(direction.x, direction.z) % tau
                tilt = -atan2(direction.y, sqrt(direction.z**2 + direction.x**2))
                key(
                    part,
                    f,
                    location=l,
                    rotation_euler=(tilt, theta, 0),
                    scale=(1, 1, direction.length),
                )
            if pleats:
                # A bent knee lifts the hem, including the uphill leg on a boat.
                key(pleats[i], f, value=min(1, max(0, (knee.x - 0.097) / 0.24)))
            if not crew:
                swing = (
                    0.362 * cos(u * tau) - 0.016
                    if speed
                    else (
                        -0.218 + 0.135 * sin(c * 2.08 + s + idx)
                        if arms[i]["present"]
                        else 0.04 * cos(c)
                    )
                )
                if close and speed:
                    key(flex[i], f, value=0.51 - 0.419 * cos(u * tau - 0.56))
                if idx == 24 and s == 1:
                    swing = -0.728 - 0.151 * sin(t * 1.618 + idx)
                elif idx in (7, 9, 26) and s == 1:
                    swing = -0.417 + 0.128 * sin(t * 1.779 + idx)
                elif not speed and idx % 3 == 0 and idx not in (7, 9, 24, 26) and s == 1:
                    swing = -0.081 + 0.159 * sin(3.7 * t + idx)
                key(
                    arms[i],
                    f,
                    rotation_euler=(
                        s * (0.048 + 0.012 * cos(c)),
                        swing,
                        -s * (0.31 + 0.21 * sin(c * 1.13 + s)) if not speed else 0,
                    ),
                )
    if speed:
        # Interpolating the same way in both coordinate spaces cancels the
        # parent's translation exactly throughout each contact interval.
        for target in (root, legs[0][2], legs[1][2]):
            for curve in target.animation_data.action.fcurves:
                for k in curve.keyframe_points:
                    k.interpolation = "LINEAR"
    return root


def crowd(boats):
    number = 0
    for side in (-1, 1):
        for i in range(5):
            number += 1
            person(
                number,
                ((-11.9 + 3.37 * i) * side, side * 0.62),
                0 if side == 1 else pi,
                0.99,
                lambda x, y: h(x),
            )
        for i, x in enumerate((-9.5, -6, -1.3, 5, 9)):
            number += 1
            vendor = (side, x) in ((-1, -6), (-1, 5), (1, -1.3), (1, 9))
            person(
                number,
                (x, (2.518 if vendor else 2.21) * side),
                -side * pi / 2 + 0.175 * sin(x),
                ground=lambda x, y: h(x),
            )
        for i, y in enumerate((-24, -17, -7, 8, 15, 23)):
            number += 1
            moving = i in (1, 4)
            # Swinging the left arm needs extra room at the large east willow.
            lane = 15.19 if side == 1 and y == 15 else 14.97
            person(
                number,
                (side * (lane if moving else 15.37), y),
                side * pi / 2 if moving else (0 if side > 0 else pi) + 0.193 * sin(y),
                0.56 if moving else 0,
            )
    for b in boats:
        number += 1
        crew(number, b)


def crew(idx, boat):
    from sampan import plank_height

    person(idx, (0.666, 3.54), 0, ground=lambda x, y: plank_height(y), parent=boat)
