"""The littoral fringe and the pair of dabbling ducks in the opening shot."""

from palette import *
from forms import sweep


def reed_patch(g, x, y, rng):
    # Taper and fold each blade around a pale central ridge.
    for _ in range(rng.randint(5, 10)):
        a = rng.uniform(-pi, pi)
        foot = V((x + rng.uniform(-0.18, 0.18), y + rng.uniform(-0.27, 0.27), -0.09))
        h = rng.uniform(0.44, 1.22)
        lean = rng.uniform(0.16, 0.79)
        width = rng.uniform(0.017, 0.045)
        direction = V((cos(a), sin(a), 0))
        edge = V((-sin(a), cos(a), 0))
        verts = []
        for j in range(7):
            t = j / 6
            c = (
                foot
                + direction * (lean * t**1.63)
                + V((0, 0, h * (1.41 * t - 0.45 * t * t - 0.41 * lean * t**4)))
            )
            v = width * (1 - t**2.6) + 0.0002
            side = (edge + direction * 0.4 * t) * v
            verts.extend((c - side, c + direction * 0.41 * v, c + side))
        g.part(
            verts,
            [(i, i + 1, i + 4, i + 3) for i in range(18) if i % 3 < 2],
            rng.choice(greens),
            True,
        )
    if rng.random() < 0.23:
        lean = rng.uniform(-0.24, 0.24)
        top = V((x + lean, y + lean * 0.5, rng.uniform(0.7, 1.1)))
        end = top + V((lean * 0.25, lean * 0.12, 0.174))
        g.tube((x, y, -0.03), end, 0.009, greens[0], 0.004, 6)
        sweep(
            g,
            [top.lerp(end, t) for t in (0, 0.04, 0.13, 0.78, 0.96, 1)],
            [0.01, 0.019, 0.022, 0.021, 0.016, 0.005],
            mat("Reed mace", "7e4a2b"),
            8,
        )


def wake(root, water):
    """Project the narrow cusps onto the deformed river, including at troughs."""
    g = Mesh()
    pale = mat("Ripple · pearl", "acc5a5", 0.155)
    deep = mat("Ripple · trough", "396962", 0.14)
    for k in range(3):
        for s in [-1, 1]:
            pts = []
            for j in range(32):
                u = j / 31
                a = u * 1.85
                pos = V(
                    (
                        0.247 - 0.112 * k - 0.455 * (1 - cos(a)) - u**3 * 0.91,
                        s * ((0.124 + 0.023 * k) * sin(a) + 0.341 * u**2.42),
                        0.002,
                    )
                )
                w = V(
                    (
                        0.0021 * cos(a),
                        s * 0.0047 * sin(a) * (0.81 + 0.19 * cos(a * 24)) * (1 - u**2),
                        0,
                    )
                )
                pts.extend([pos - w, pos + w])
            g.part(
                pts,
                [(i, i + 1, i + 3, i + 2) for i in range(0, len(pts) - 2, 2)],
                pale if k != 1 else deep,
            )
    o = g.out("Mallard · wake", parent=root)
    mod = o.modifiers.new("Follow the wave crest", "SHRINKWRAP")
    mod.wrap_method = "PROJECT"
    mod.use_project_z = True
    mod.use_negative_direction = True
    mod.use_positive_direction = True
    mod.target = water
    mod.offset = 0.003


def duck(water, i):
    drake = i == 0
    base = obj("Mallard · drake" if drake else "Mallard · hen")
    bird = obj("Mallard · hull", parent=base)
    head = obj("Mallard · neck", None, (0.116, 0, 0.086), bird)
    size = 1.11 if drake else 0.96
    bird.scale = (size,) * 3
    coat = mat("Drake · mantle", "a4a49a") if drake else mat("Hen · mantle", "aa7845")
    collar = mat("Mallard · collar", "eee3c6")
    emerald = mat("Mallard · emerald", "1c5145", 0.37)
    bill = mat("Drake · bill" if drake else "Hen · bill", "efb836" if drake else "cf7831", 0.35)
    blue = mat("Mallard · speculum", "284d75", 0.41)
    breast = mat("Mallard · chest", "763e2d") if drake else coat
    head_color = emerald if drake else mat("Hen · face", "c09963")
    g = Mesh()
    g.rings(
        [
            [(x, ry * cos(t * tau / 24), z + rz * sin(t * tau / 24)) for t in range(24)]
            for x, z, ry, rz in [
                (-0.269, 0.091, 0.004, 0.006),
                (-0.203, 0.057, 0.057, 0.035),
                (-0.156, 0.049, 0.09, 0.069),
                (-0.084, 0.04, 0.105, 0.088),
                (0.013, 0.039, 0.109, 0.092),
                (0.102, 0.039, 0.09, 0.078),
                (0.154, 0.045, 0.05, 0.061),
                (0.179, 0.05, 0.013, 0.017),
            ]
        ],
        coat,
    )
    g.ball((0.126, 0, 0.062), (0.096, 0.093, 0.103), breast, 24, 14)
    for s in (-1, 1):
        g.ball((-0.173, 0.024 * s, 0.09), (0.102, 0.046, 0.022), ink, 16, 8, (0, 0.192, 0))
        g.ball(
            (-0.064, 0.055 * s, 0.087), (0.157, 0.056, 0.052), coat, 24, 12, (0, 0.051, 0.22 * s)
        )
        for j in range(6):
            g.ball(
                (-0.138 + j * 0.003, (0.077 + j * 0.0012) * s, 0.059 + j * 0.012),
                (0.077, 0.015, 0.009),
                [ink, collar, blue, blue, collar, coat][j],
                14,
                8,
                (0, 0.18, s * 0.27),
            )
        for j in range(4):
            g.ball(
                (-0.047 + 0.024 * j, 0.106 * s, 0.062 + j * 0.009),
                (0.044, 0.008, 0.013),
                [bark, coat][(j + int(drake)) % 2],
                12,
                8,
                (0, 0.18, -0.07 * s),
            )
    g.out("Mallard · plumage", parent=bird)
    g = Mesh()
    # A single fair contour runs from breast to nape to crown. Paint the collar
    # and the hen's eye stripe on the surface, including the hidden side.
    profile = [
        (-0.031, 0.003, 0.041, 0.043),
        (0.009, 0.003, 0.061, 0.058),
        (0.043, 0.007, 0.063, 0.055),
        (0.069, 0.013, 0.0525, 0.047),
        (0.078, 0.015, 0.050, 0.045),
        (0.088, 0.017, 0.0505, 0.046),
        (0.099, 0.022, 0.055, 0.051),
        (0.111, 0.031, 0.063, 0.057),
        (0.129, 0.041, 0.073, 0.062),
        (0.145, 0.045, 0.078, 0.064),
        (0.161, 0.045, 0.079, 0.065),
        (0.178, 0.044, 0.075, 0.063),
        (0.194, 0.044, 0.066, 0.057),
        (0.210, 0.044, 0.051, 0.045),
        (0.221, 0.045, 0.032, 0.0295),
        (0.226, 0.046, 0.014, 0.012),
        (0.227, 0.046, 0.002, 0.002),
    ]

    def section(z):
        for i, (a, b) in enumerate(zip(profile, profile[1:])):
            if z <= b[0]:
                prev, nxt = profile[max(0, i - 1)], profile[min(len(profile) - 1, i + 2)]
                t = (z - a[0]) / (b[0] - a[0])
                # Shared tangents prevent a horizontal highlight at each station.
                return tuple(
                    mix(a[k], b[k], ease(t))
                    + (b[0] - a[0])
                    * t
                    * (1 - t)
                    * (
                        (1 - t) * (b[k] - prev[k]) / (b[0] - prev[0])
                        - t * (nxt[k] - a[k]) / (nxt[0] - a[0])
                    )
                    for k in (1, 2, 3)
                )
        return profile[-1][1:]

    heights = sorted({p[0] for p in profile} | {0.018 + 0.002 * k for k in range(104)})
    sections = []
    n = 88
    for z in heights:
        x, rx, ry = section(z)
        sections.append([(x + rx * cos(tau * j / n), ry * sin(tau * j / n), z) for j in range(n)])
    g.rings(sections, head_color)
    cheek = mat("Hen · sandy eyebrow", "ddbe8d")
    umber = mat("Hen · umber", "674333")
    for row, (lo, hi) in enumerate(zip(heights, heights[1:])):
        z = (lo + hi) * 0.5
        for j in range(n):
            material = head_color
            if drake and z < 0.088:
                material = breast if z < 0.078 else collar
            elif not drake:
                # The stripe tapers off before it reaches the back of the head.
                u = cos(tau * (j + 0.5) / n)
                a = (u + 0.976) / 1.69
                stripe = 0.17 - 0.008 * a - 0.011 * sin(a * pi) ** 2
                if 0 < a < 1:
                    w = 0.008 * min(1, 6 * a, 8 * (1 - a))
                    if abs(z - stripe) < w:
                        material = umber
                    elif 0 < z - stripe - w < w * 0.77:
                        material = cheek
                if z > 0.208 + 0.009 * u:
                    material = umber
            if material not in g.mats:
                g.mats.append(material)
            g.ids[row * n + j] = g.mats.index(material)
    # A broad, flattened bill with a darker nail and a fine line at the mandible.
    start_bill = len(g.verts)
    upper = [
        (0.087, 0.138, 0.033, 0.015),
        (0.112, 0.135, 0.036, 0.017),
        (0.128, 0.132, 0.032, 0.014),
        (0.146, 0.128, 0.027, 0.011),
        (0.169, 0.125, 0.026, 0.0093),
        (0.193, 0.122, 0.029, 0.009),
        (0.206, 0.122, 0.023, 0.0072),
        (0.213, 0.122, 0.013, 0.0057),
        (0.215, 0.122, 0.003, 0.0035),
    ]
    g.rings(
        [
            [(x, ry * cos(tau * t / 28), z + rz * sin(tau * t / 28)) for t in range(28)]
            for x, z, ry, rz in upper
        ],
        bill,
    )
    g.ball((0.211, 0, 0.122), (0.0051, 0.010, 0.0043), bark, 14, 8)
    end_bill = len(g.verts)
    for side in (-1, 1):
        sweep(
            g,
            [(x, side * 0.983 * ry, z - 0.0016) for x, z, ry, rz in upper[1:-1]],
            0.00088,
            bark,
            6,
        )
        g.ball((0.083, side * 0.0547, 0.163), (0.0116, 0.010, 0.0116), ink, 18, 12)
        g.ball((0.085, side * 0.0634, 0.167), (0.0028,) * 3, collar, 10, 6)
        g.ball((0.141, side * 0.013, 0.138), (0.005, 0.002, 0.0017), bark, 10, 7, (0, 0.128, 0))
    crown = g.out("Mallard · crown", parent=head)
    crown["bill_span"] = [start_bill, end_bill]
    for f in range(-3, S.frame_end + 5, 3):
        t = f / fps
        x = 2.47 + i * 0.918 - 0.542 * t + 0.027 * sin(t * 4 + i)
        y = -5.32 - i * 0.54 + 0.207 * t + 0.084 * cos(2.18 * t + i)
        angle = pi - 0.364 + 0.13 * sin(2.18 * t + i)
        key(base, f, location=(x, y, 0), rotation_euler=(0, 0, angle))
        # Average surface elevation under the breast and tail damps the shortest waves.
        z = sum(level(x + u * cos(angle), y + u * sin(angle), t) for u in (-0.154, 0, 0.154)) / 3
        key(
            bird,
            f,
            location=(0, 0, z - 0.006),
            rotation_euler=(
                0.033 * sin(6 * t + i),
                0.036 * sin(t * 7.9 + 2 * i),
                0.027 * sin(t * 4.7),
            ),
        )
        nod = exp(-(((t - 1.646 - 1.174 * i) / 0.255) ** 2))
        turn = exp(-(((t - 2.51 + 1.52 * i) / 0.46) ** 2))
        key(
            head,
            f,
            rotation_euler=(
                0.082 * sin(2 * t + i),
                1.027 * nod + (1 - nod) * 0.069 * sin(t * 4.7 + 2 * i),
                0.69 * turn + 0.091 * sin(t * 4.1 + i),
            ),
        )
    wake(base, water)


def level(x, y, t):
    from water import HARMONICS

    z = 0.0017 * sin(4.81 * x - 5.92 * y + cos(1.98 * y))
    for i, (kx, ky, amp, rate) in enumerate(HARMONICS):
        phi = (
            kx * x
            + ky * y
            + 1.21 * sin(0.47 * x + 0.604 * y + i * 2.04)
            + 0.52 * sin(1.48 * y - 0.49 * x)
        )
        z += amp * (0.8 + 0.2 * sin(0.92 * x - 0.53 * y + i)) * sin(phi + rate * t)
    return z
