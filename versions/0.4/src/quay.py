"""Retaining courses, post fences, loading stages and stairs on four bends.
A stair projects out from land down to each boarding platform. Local +X is landward.
"""

from paint import *
from bazaar import chest, basket
from junk import coil, lash
from town import crock, VATS

rnd = Random(61317)
PITCH = 0.182
LANDINGS = [
    # side, centre y, distance of outside edge from channel axis, frontage, stair end
    (1, -17.33, 11.971, 5.04, 1),
    (1, -43.17, 13.934, 5.43, -1),
    (-1, -21.15, 12.513, 7.39, -1),
    (-1, -51.32, 12.84, 6.25, 1),
    (1, 23.17, 12.81, 7.33, -1),
    (-1, 29.61, 15.34, 7.89, 1),
    (-1, 46.72, 12.47, 5.32, -1),
    (1, 56.89, 13.37, 6.29, 1),
]
CRUST = texture(mat("Mud at tide mark", "64513d"), freq=3.6, contrast=0.41, bump=0.012)
GREY = family(
    "River stone",
    "7d7662 776f62 76725b 817865 8e8671",
    lambda k, c: texture(mat(k, c), freq=3, contrast=0.32, bump=0.014),
)
PEBBLE = family("Shore pebble", "7b6351 998263 ac9471 866c4c 655541")
RUBBLE = family(
    "Tamped bank",
    "987856 a0815a 806643 92734e 9f7e56",
    lambda k, c: texture(mat(k, c), freq=5, contrast=0.55, bump=0.019),
)


def brink(side, y):
    return V((side * bank(y, side), y, 0))


def retaining(side, a, b, stone):
    g = Mesh()
    if stone:
        for i in range(6):
            # Stagger the joints. Displaced centreline follows the changing slope.
            heading = a
            while heading < b - 0.133:
                span = rnd.uniform(0.74, 1.632) if i < 5 else rnd.uniform(1.09, 2.023)
                if heading == a and i % 2:
                    span *= 0.51
                if b - heading < span + 0.338:
                    span = b - heading
                h = 0.312
                height = -0.04 + (i + 0.5) * h
                y = heading + span / 2
                p = V((bank(heading, side), heading, height))
                q = V((bank(heading + span, side), heading + span, height))
                offset = -0.542 + 0.131 * i + rnd.uniform(-0.046, 0.035)
                shift = V((side * offset, 0, rnd.uniform(-0.009, 0.009)))
                g.slab(
                    p + shift,
                    q + shift,
                    0.763 if i < 5 else 0.924,
                    h - 0.012,
                    (rnd.choice(STONE) if i > 1 else rnd.choice(GREY) if i else MOSS),
                )
                if i in (2, 4) and rnd.random() < 0.321:
                    normal = (q - p).cross(V((0, 0, 1))).normalized()
                    g.ball(
                        anchor(p, q) + shift - 0.365 * side * normal,
                        (0.057, 0.116, 0.029),
                        MOSS,
                        7,
                        4,
                    )
                heading += span
    else:
        # A crib of small timber piles alternating with split planks on the dirt berm.
        yy = points(a, b, max(1, round((b - a) / 1.172)))
        for i, y in enumerate(yy):
            x = bank(y, side)
            z = rnd.uniform(0.727, 1.457)
            dx = rnd.uniform(-0.079, 0.066)
            root = V((x - 0.894 * side, y, -0.428))
            end = V((x + side * (dx - 0.627), y + rnd.uniform(-0.046, 0.05), z))
            rad = rnd.uniform(0.073, 0.119)
            g.tube(root, end, rad, rnd.choice(POST), rad * 0.843, n=8)
            g.tube(root, mix(root, end, 0.422), rad + 0.008, WET, n=8)
            g.tube(end, end + V((0, 0, 0.014)), rad * 0.826, PINE, n=8)
            if i:
                for j in range(6):
                    h = 0.176 * j + 0.062
                    off = -side * (0.688 - 0.045 * j)
                    g.slab(
                        (bank(yy[i - 1], side) + off, yy[i - 1], h),
                        (x + off, y, h),
                        0.112,
                        0.169,
                        rnd.choice(TEAK) if j > 1 else WET,
                    )
            if i and i % 4 == 0:
                lash(g, end - V((0, 0, 0.195)), end - V((0, 0, 0.077)), rad + 0.004, LINE, 4, 0.015)
    for k in range(int((b - a) * 3)):
        y = rnd.uniform(a, b)
        x = bank(y, side) - side * rnd.uniform(0.714, 1.573)
        f = rnd.uniform(0.052, 0.296)
        g.ball(
            (x, y, -0.04),
            (f, 0.61 * f, 0.593 * f),
            rnd.choice(GREY),
            7,
            4,
            (rnd.random(), rnd.random(), rnd.random()),
            False,
        )
    g.out(("石驳岸" if stone else "木桩护岸") + f" {a:0.0f}")


def jetty(i, s, y, edge, length, u):
    depth = 1.654
    z = 0.684
    g = Mesh()
    # The inboard side of the landing meets an individual stair and stringers.
    steps = 7
    v = (length / 2 - 1.158) * u * s
    run = (s * bank(y + s * v, s) - edge - depth + 0.915) / steps
    rise = (H - z) / steps
    for k in range(steps):
        xx = depth + (k + 0.5) * run
        h = z + rise * (k + 1)
        g.box((xx, v, h - 0.058), (run - 0.007, 2.047, 0.116), FLAX[k % 5])
        for b in (-1, 1):
            if k % 2 == 1:
                g.box((xx, v + b * 0.875, (h - 0.25) * 0.5), (0.152, 0.136, h + 0.14), POST[k % 3])
        g.box((depth + (k + 0.981) * run, v, h - 0.063), (0.047, 2.066, 0.114), HEART)
    for b in (-1, 1):
        g.slab(
            (depth - 0.137, v + 0.823 * b, z - 0.187),
            (depth + run * steps + 0.064, v + 0.823 * b, H - 0.156),
            0.145,
            0.199,
            FLAX[1],
        )
        lane = -u * s
        if b == u * s:
            for k in (0, 3, 6):
                g.box(
                    (depth + run * (k + 0.5), v + b * 0.973, z + rise * k + 0.409),
                    (0.086, 0.085, 1.143),
                    POST[2],
                )
            for a in (0.663, 0.945):
                g.slab(
                    (depth, v + b * 0.973, z + a),
                    (depth + run * steps, v + b * 0.973, H + a),
                    0.092,
                    0.094,
                    HEART,
                )
    for x in (0.138, depth - 0.149):
        g.box((x, 0, z - 0.167), (0.148, length + 0.239, 0.221), TEAK[3])
        for j, q in enumerate(points(-length / 2 + 0.142, length / 2 - 0.142, 4)):
            tall = j in (0, 4) or (x < 0.5 and j % 2)
            h = z + (0.47 if tall else -0.12)
            g.tube((x, q, -0.691), (x, q, h), 0.125, POST[2], 0.107, 10)
            g.tube((x, q, -0.4), (x, q, 0.229), 0.13, WET, n=10)
            if tall:
                g.tube((x, q, h - 0.099), (x, q, h - 0.032), 0.117, IRON, n=10)
                g.tube((x, q, h), (x, q, h + 0.019), 0.091, PINE, n=10)
                lash(g, (x, q, h - 0.315), (x, q, h - 0.227), 0.115, LINE, 4, 0.012)
    n = round(length / 0.22)
    for j in range(n):
        m = (j + 0.5) * length / n - length * 0.5
        g.box(
            (0.50 * depth, m, z - 0.051),
            (depth + rnd.uniform(-0.018, 0.05), length / n - 0.009, 0.102),
            rnd.choice(FLAX),
        )
    crate = -u * s * (length / 2 - 1.012)
    if i % 2 == 0:
        chest(g, (0.891, crate, z), 1.055, 0.729, 0.54, TEAK[2])
        chest(g, (1.071, crate - 0.037, z + 0.565), 0.611, 0.614, 0.345, STRAW[3])
        for a in (-1, 1):
            crock(g, (0.455, crate + a * 0.651, z), 0.209, 0.557, VATS[(i + a) % 6], True, 11)
    else:
        for a in (-1, 1):
            basket(g, (0.904, crate + a * 0.398, z), 0.331, 0.442, 1 if i < 4 else -1, False, 1)
    coil(g, (0.614, crate + u * s * 0.966, z + 0.043), 0.278, 6, 0.021, HEMP)
    o = g.out(f"埠头 {i + 1} · landing", (s * edge, y, 0), r=(0, 0, pi if s < 0 else 0))
    return o


def uneven_margin():
    g = Mesh()
    for s in (-1, 1):
        for i in range(760):
            y = rnd.uniform(-58, 63)
            if abs(y) < 6.4:
                continue
            x = bank(y, s) + rnd.uniform(0.392, 0.911) * s
            b = rnd.uniform(0.029, 0.164)
            h = elevation(x, y, s) - b * 0.184 - 0.009
            g.ball(
                (x, y, h),
                (b * 0.941, b * 1.122, b * 0.497),
                rnd.choice(RUBBLE if i % 4 else PEBBLE),
                9,
                5,
                r=(0.043, 0.18, rnd.uniform(-2, 2)),
                smooth=False,
            )
    g.out("河沿 · earth & gravel")


def build():
    section("22  驳岸与码头   •   Retaining walls")
    for s in (-1, 1):
        for i, (a, b) in enumerate(
            (
                (-62, -47),
                (-42, -35),
                (-28.51, -20.291),
                (-20.291, -7.008),
                (7.008, 17.37),
                (17.37, 24.5),
                (30.24, 41.58),
                (44.58, 61.86),
            )
        ):
            retaining(s, a, b, i in ((1, 3, 4, 6) if s == 1 else (1, 2, 4, 7)))
    uneven_margin()
    for i, entry in enumerate(LANDINGS):
        jetty(i, *entry)
