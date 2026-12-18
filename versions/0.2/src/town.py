"""S01, S03, S06 and S07. Shop fronts face local -Y with upper rooms set back.
Only the near eaves have modeled roll tiles. Rows meet at a common ridge so the
same module also works with shallow side hips and with a vertical gable wall.
"""

from paint import *
from kinetic import shape_sequence
from functools import lru_cache

rnd = Random(CONF["seed"] + 310)
WALL = family(
    "Plaster",
    "dbc9a7 cac1a7 c4a67e bcad8d",
    lambda k, c: texture(mat(k, c), freq=1.2, bump=0.007, contrast=0.24),
)
SOOT = mat("Carved shop sign", "35201b")
GOLD = mat("Ochre paint", "f4c77a", 0.43, 0.24)
GREY = mat("Unglazed curved tile", "424947")
ALGAE = mat("Aged eave", "435654")
SLIP = mat("Red slip", "8f4c36", 0.34)
JADE = mat("Celadon", "689083", 0.29)
VATS = family("Kiln", "412a22 713828 513729 886744 385249 3b2824", lambda k, c: mat(k, c, 0.31))
LAMP = texture(mat("Woven lantern", "cb502b"), freq=14, contrast=0.17, bump=0.0005)
LINEN = mat("Warm paper", "eeddb2")


@lru_cache(None)
def font():
    f = bpy.data.fonts.load(str(ROOT / "assets/Signs.otf"))
    f.pack()
    return f


def text(parent, word, p, h, m=GOLD, r=(pi / 2, 0, 0)):
    # CJK em square of the bundled subset.
    if any(c not in (ROOT / "assets/letters.txt").read_text() for c in word):
        raise ValueError(word)
    a = bpy.data.curves.new("題 · " + word, "FONT")
    a.body = word
    a.font = font()
    a.align_x = "CENTER"
    a.align_y = "CENTER"
    a.resolution_u = 4
    a.size = h * 2.65
    a.extrude = 0.003
    a.materials.append(m)
    return obj(word, a, p, parent, r)


def sign(parent, word, p, h=0.345):
    g = Mesh()
    w = max(1.57, h * 1.08 * len(word) + 0.35)
    height = h + 0.264
    g.box((0, 0.069, 0), (w + 0.09, 0.140, height + 0.094), POST[1])
    g.box((0, 0, 0), (w, 0.069, height), SOOT)
    for i in (-1, 1):
        g.box((0, -0.038, i * (height / 2 - 0.034)), (w - 0.055, 0.012, 0.014), GOLD)
        g.box((i * (w / 2 - 0.036), -0.038, 0), (0.014, 0.012, height - 0.053), GOLD)
        g.ball((i * (w / 2 - 0.105), -0.046, 0), (0.026, 0.017, 0.026), BRASS, 8, 4)
    a = g.out("匾 · " + word, p, parent)
    text(a, word[::-1], (0, -0.048, 0), h)


def vertical(parent, word, p, h=0.352, dy=1.0, s=-1):
    # Hung from the extension of one front beam. Written top to bottom on both faces.
    g = Mesh()
    w = h + 0.194
    l = h * 1.18 * len(word) + 0.207
    g.tube((0, 0.42, 0.15), (0, -dy - w * 0.64, 0.15), 0.048, HEART, n=10)
    g.tube((0, 0.105, 0.51), (0, -dy, 0.18), 0.016, LINE, n=6)
    g.tube((0, -dy - w * 0.64, 0.15), (0, -dy - w * 0.78, 0.15), 0.066, BRASS, n=10)
    g.box((0, -dy, -l / 2), (0.085, w, l), HEART)
    g.box((0, -dy, -l / 2), (0.101, w - 0.074, l - 0.082), PAPER if s < 0 else SOOT)
    for v in (-1, 1):
        g.tube((0, -dy + v * 0.34 * w, 0.151), (0, -dy + v * 0.34 * w, -0.02), 0.014, LINE)
        g.tube((0, -dy + v * 0.33 * w, -l + 0.016), (0, -dy + v * 0.33 * w, -l - 0.204), 0.012, LINE)
        g.tube(
            (0, -dy + v * 0.33 * w, -l - 0.15),
            (0, -dy + v * 0.33 * w, -l - 0.36),
            0.033,
            CARMINE,
            0.049,
        )
    a = g.out("幌 · " + word, p, parent)
    for i, c in enumerate(word):
        for d in (-1, 1):
            text(
                a,
                c,
                (d * 0.057, -dy, (len(word) - 1 - 2 * i) * h * 0.59 - l / 2),
                h,
                INK if s < 0 else GOLD,
                (pi / 2, 0, d * pi / 2),
            )


def lamp(g, p, h=0.69):
    x, y, z = p
    g.lathe(
        p,
        [
            (a * h, b * h)
            for a, b in (
                (0.16, -0.43),
                (0.279, -0.34),
                (0.308, -0.17),
                (0.309, 0.18),
                (0.276, 0.34),
                (0.17, 0.43),
            )
        ],
        LAMP,
        16,
        False,
    )
    for s in (-1, 1):
        for k, r in ((0.41, 0.214), (0.24, 0.308), (0.27, 0.3)):
            g.hoop(
                (x, y, z + s * h * k), (0, 0, 1), r * h, 0.011, BRASS if k != 0.41 else HEART, 16, 4
            )
        g.tube((x, y, z + s * h * 0.407), (x, y, z + s * h * 0.495), 0.187 * h, HEART, n=12)
    g.tube((x, y, z + h * 0.4), (x, y, z + h * 0.94), 0.013, LINE, n=6)
    g.tube((x, y, z - h * 0.428), (x, y, z - h * 0.708), 0.023, BRASS, n=6)
    g.tube((x, y, z - h * 0.663), (x, y, z - 0.953 * h), 0.042, CARMINE, 0.061, n=10)


def crock(g, p, r, h, col, tied=False, n=14):
    # Rolled lip and hollow interior. Origin at bottom.
    g.lathe(
        p,
        [
            (u * r, v * h)
            for u, v in (
                (0.61, 0),
                (0.69, 0.034),
                (0.81, 0.148),
                (0.99, 0.541),
                (1, 0.65),
                (0.935, 0.73),
                (0.65, 0.82),
                (0.464, 0.87),
                (0.456, 0.932),
                (0.524, 0.94),
                (0.524, 1),
                (0.377, 1),
                (0.369, 0.88),
                (0.419, 0.813),
                (0.27, 0.698),
            )
        ],
        col,
        n,
    )
    if tied:
        x, y, z = p
        g.tube((x, y, z + 0.938 * h), (x, y, z + 1.032 * h), r * 0.61, DYE[2], r * 0.521, n=10)
        g.hoop((x, y, z + h * 0.958), (0, 0, 1), 0.582 * r, 0.009, HEMP, 14, 5)


def roof(g, width, depth, z, rise, hip, tile, fine=1, up=0.213):
    # width, depth are HALF dimensions to the eave edges. At height fraction u
    # the linear extent shrinks by hip*u. Each roll stays on its own roof plane.
    n = 9 if fine else 5
    color = TILE[tile]
    ridge = width - hip
    for face in range(4 if hip > 0 else 2):
        end = face > 1
        d = 1 if face % 2 else -1
        w = depth if end else width
        cap = w if end else hip

        def surface(x, k):
            v = abs(x) / max(0.001, w - cap * k)
            h = z + rise * k * (0.54 + 0.46 * k) + up * v**4 * (1 - k) ** 2
            return V((d * (width - hip * k), x, h) if end else (x, d * depth * (1 - k), h))

        def e(v, k):
            return surface(v * (w - cap * k), k)

        reverse = (d < 0) if end else (d > 0)
        g.shell(
            [[e(v, k) for v in points(-1, 1, 14)] for k in points(0, 1, n)], color, True, reverse
        )
        g.shell(
            [[e(v, k) - V((0, 0, 0.117)) for v in points(-1, 1, 12)] for k in points(0, 1, n)],
            HEART,
            False,
            not reverse,
        )
        # Drip edge, tiling, circular ends and exposed rafter tails.
        edge = [e(v, 0) for v in points(-1, 1, 20)]
        g.cord([p - V((0, 0, 0.087)) for p in edge], 0.091, HEART, 7)
        g.cord(edge, 0.046, color, 7)
        if fine:
            count = max(5, round(2 * w / 0.218))
            normal = V((d, 0, 0) if end else (0, d, 0))
            for i, x in enumerate(points(-w, w, count)[1:-1]):
                top = min(1.0, (w - abs(x)) / cap) if cap else 1.0
                steps = max(1, round(top * n))
                p = surface(x, 0)
                roll = [p + normal * 0.094] + [surface(x, k) for k in points(0, top, steps)]
                g.cord(roll, 0.053, GREY if i % 4 else color, 6, True)
                if fine > 1:
                    g.tube(p + normal * 0.076, p + normal * 0.117, 0.067, GREY, n=10)
                    g.tube(p + normal * 0.113, p + normal * 0.124, 0.044, TILE[4], n=10)
                    g.tube(p + normal * 0.119, p + normal * 0.131, 0.023, GREY, n=8)
                    if i % 2:
                        g.beam(
                            p + normal * 0.028 - V((0, 0, 0.109)),
                            surface(x, min(top, 0.232)) - V((0, 0, 0.078)),
                            0.104,
                            rnd.choice(TEAK),
                            0.12,
                        )
            if fine > 1:
                for k in points(0.058, 0.995, round(depth / 0.29)):
                    g.cord([e(v, k) + V((0, 0, 0.009)) for v in points(-1, 1, 14)], 0.014, GREY, 4)
        if not end:
            for s in (-1, 1):
                path = [e(s, k) + V((0, 0, 0.054)) for k in points(0, 1, n)]
                dx = V((s * 0.43 if hip else 0, d, 0.2)).normalized()
                j = path[0]
                if hip > 0:
                    path = [
                        j + dx * 0.268 + V((0, 0, 0.171)),
                        j + dx * 0.179 + V((0, 0, 0.04)),
                    ] + path
                    g.cord(path, [0.032, 0.092] + [0.119] * (n + 1), GREY, 8)
                else:
                    g.cord(path, 0.113, GREY, 8)
                    g.cord([p - V((0, 0, 0.157)) for p in path], 0.106, TEAK[4], 6)
    top = z + rise + 0.072
    g.box((0, 0, top), (ridge * 2 + 0.142, 0.211, 0.204), GREY)
    g.tube((-ridge - 0.08, 0, top + 0.143), (ridge + 0.08, 0, top + 0.143), 0.111, color, n=8)
    for s in (-1, 1):
        g.cord(
            [
                (s * (ridge - 0.19 + a), 0, top + b)
                for a, b in (
                    (0, 0.083),
                    (0.19, 0.15),
                    (0.294, 0.284),
                    (0.328, 0.422),
                    (0.283, 0.517),
                )
            ],
            [0.151, 0.15, 0.113, 0.074, 0.016],
            GREY,
            8,
        )
        if fine > 1:
            g.ball((s * (ridge + 0.046), 0, top + 0.276), (0.11, 0.112, 0.122), TILE[2], 10, 6)


def panel(g, x, y, z, w, h, glass, style=0):
    # Folding shutters with a screen above a plank panel.
    g.box((x, y, z), (w, 0.046, h), glass)
    g.box((x, y - 0.034, z - h * 0.34), (w - 0.052, 0.038, h * 0.252), TEAK[3])
    for k in (-0.474, -0.215, -0.151, 0.379, 0.475):
        g.box((x, y - 0.049, z + k * h), (w, 0.052, 0.052), HEART)
    for a in (-1, 1):
        g.box((x + a * (w * 0.5 - 0.032), y - 0.048, z), (0.06, 0.06, h), POST[1])
    for dx in points(-w * 0.45, w * 0.45, max(3, int(w / 0.134))):
        g.box((x + dx, y - 0.047, z + h * 0.149), (0.019, 0.031, h * 0.612), POST[1])
    for k in (0.013, 0.221) if style else (0.121,):
        g.box((x, y - 0.059, z + k * h), (w, 0.026, 0.021), HEART)
    if style:
        for k in (-0.081, 0.114, 0.306):
            g.box((x, y - 0.064, z + k * h), (w, 0.027, 0.018), HEART)


def facade(g, w, d, h, z, N, style, fine, floor):
    back = (
        -d + rnd.choice((0.732, 0.996, 1.104)) if not floor else -d + (0.71 if style % 2 else 0.45)
    )
    # Recessed room volume with a lintel, side walls and open shaded bays.
    wood = CARMINE if style in (3, 9) else POST[1]
    plaster = WALL[style % 4]
    xs = points(-w, w, N)
    g.box((0, 0.71, z + 0.5 * h), (2 * w - 0.08, 2 * d - 1.43, h - 0.028), plaster)
    g.box((0, -d + 1.231, z + 0.44 * h), (w * 2 - 0.106, 0.087, h * 0.863), SHADOW)
    for k in (-1, 1):
        g.box((k * (w - 0.042), 0, z + 0.487 * h), (0.119, d * 2, h * 0.954), plaster)
        for y in points(-d, d, 3):
            g.box((k * w, y, z + 0.5 * h), (0.161, 0.164, h), wood)
        for f in (0.094, 0.763, 0.822, 0.971):
            g.box(
                (k * w, 0, z + h * f),
                (0.143, 2 * d, 0.112 if f < 0.917 else 0.181),
                TEAK[(style + 1) % 6],
            )
        if fine:
            for y in points(-d * 0.32, d * 0.32, 9):
                g.box((k * (w + 0.029), y, z + 0.52 * h), (0.067, d * 0.077, h * 0.285), SOOT)
                g.box((k * (w + 0.071), y, z + 0.52 * h), (0.058, 0.033, h * 0.294), wood)
            for v in (0.371, 0.669):
                g.box((k * (w + 0.055), 0, z + v * h), (0.12, 0.789 * d, 0.076), wood)
    g.box((0, d, z + 0.821 * h), (2 * w + 0.21, 0.129, 0.154), HEART)
    for x in xs:
        for y in (-d, d):
            g.tube((x, y, z), (x, y, z + h + 0.066), 0.117, wood, 0.101, 10, True)
            g.lathe(
                (x, y, z), [(0.182, 0), (0.183, 0.111), (0.144, 0.149), (0.146, 0.178)], STONE[0], 10
            )
            if fine:
                g.box((x, y, z + h - 0.365), (0.256, 0.261, 0.124), HEART)
                g.box((x, y, z + h - 0.247), (0.514, 0.151, 0.138), wood)
                g.box((x, y, z + h - 0.172), (0.207, 0.722, 0.149), wood)
                for a in (-1, 1):
                    g.beam((x, y, z + h - 0.471), (x + a * 0.432, y, z + h - 0.16), 0.087, FLAX[1])
        g.box((x, d, z + 0.5 * h), (0.139, 0.163, h), POST[3])
    for k in (0.81, 0.936, 0.986):
        g.box((0, -d, z + h * k), (2 * w + 0.312, 0.195, 0.146 if k > 0.9 else 0.173), TEAK[3])
    for j, (a, b) in enumerate(zip(xs, xs[1:])):
        mid = (a + b) * 0.5
        if fine:
            step = (b - a - 0.26) / 14
            g.box((mid, -d + 0.014, z + h * 0.873), (b - a - 0.201, 0.067, 0.373), PAPER)
            for k in range(15):
                g.box(
                    (a + 0.134 + k * step, -d - 0.053, z + 0.879 * h), (0.033, 0.061, 0.325), HEART
                )
        if floor or (j + style) % 4 == 0:
            for k in range(4 if fine else 1):
                count = 4 if fine else 1
                width = (b - a - 0.111) / count
                xx = mid + width * (k - (count - 1) / 2)
                if fine:
                    panel(
                        g,
                        xx,
                        back,
                        z + h * 0.449,
                        width,
                        h * 0.689,
                        LINEN if j % 2 else INK,
                        style % 2,
                    )
                else:
                    g.box((xx, back, z + h * 0.449), (width, 0.09, h * 0.683), SOOT)
                    for i in points(-0.43, 0.43, 7):
                        g.box(
                            (xx + width * i, back - 0.067, z + h * 0.449),
                            (0.06, 0.06, h * 0.69),
                            wood,
                        )
            g.box((mid, back, z + h * 0.076), (b - a, 0.181, h * 0.134), HEART)
        elif fine:
            # Back shelves and the counter. Leave the central doorway free.
            if j != N // 2:
                g.box(
                    (mid, -d + 0.118, z + 0.431),
                    (b - a - 0.133, 0.543, 0.846),
                    POST[(style + j) % 4],
                )
                for xx in points(a + 0.13, b - 0.13, 10):
                    g.box((xx, -d - 0.164, z + 0.449), (0.023, 0.042, 0.739), HEART)
                g.box((mid, -d + 0.118, z + 0.874), (b - a - 0.064, 0.708, 0.087), FLAX[3])
                if fine > 1:
                    for i, xx in enumerate(points(a + 0.363, b - 0.363, 4)):
                        crock(
                            g,
                            (xx, -d + 0.02, z + 0.918),
                            rnd.uniform(0.105, 0.151),
                            rnd.uniform(0.251, 0.381),
                            VATS[(style + i) % 6],
                            tied=style % 3 == 0,
                        )
            if fine > 1 and j != N // 2:
                for dz in (1.224, 1.738):
                    g.box((mid, -d + 0.734, z + dz), (b - a - 0.106, 0.501, 0.066), TEAK[2])
                    for i, xx in enumerate(points(a + 0.281, b - 0.281, 6)):
                        crock(
                            g,
                            (xx, -d + 0.656, z + dz + 0.034),
                            0.115,
                            0.335,
                            VATS[(style + i) % 6],
                            False,
                            8,
                        )
    if floor and fine:
        for xx in points(-w, w, N * 7):
            g.box((xx, -d - 0.431, z + 0.371), (0.052, 0.061, 0.688), wood)
        for f in (0.067, 0.52, 0.728):
            g.box((0, -d - 0.43, z + f), (2 * w + 0.198, 0.086, 0.073), HEART)
        for x in xs:
            g.box((x, -d - 0.43, z + 0.401), (0.119, 0.116, 0.861), wood)


def house(w, d, n, levels, style, fine):
    g = Mesh()
    h = 3.184 + (0.24 if style % 3 == 0 else 0)
    z = 0.174
    g.box((0, -0.31, 0.038), (w * 2 + 0.278, d * 2 + 0.91, 0.264), STONE[style % 6])
    g.box((0, -d - 0.613, 0.061), (w * 2 + 0.162, 0.763, 0.205), STONE[0])
    g.box((0, -d - 1.054, 0.045), (w * 1.47, 0.38, 0.088), STONE[2])
    for floor in range(levels):
        if floor:
            g.box((0, 0, z), (2 * w + 0.351, 2 * d + 1.096, 0.212), FLAX[1])
            # The shop's independent pent roof projects over the stairs.
            r = 1.46
            e = w + 0.384
            g.slab((0, -d + 0.016, z + 0.094), (0, -d - r, z - 0.453), e * 2, 0.114, TILE[style % 6])
            g.box((0, -d - r, z - 0.531), (e * 2, 0.125, 0.118), HEART)
            if fine:
                for x in points(-e, e, int(e * 9)):
                    g.tube((x, -d, z + 0.162), (x, -d - r - 0.025, z - 0.412), 0.051, GREY, n=6)
            w -= 0.089
            d -= 0.091
        facade(g, w, d, h, z, n, style, fine, floor)
        z += h
        h = 2.672
    rise = d * 0.54 + 0.304
    hip = 0 if style % 4 in (0, 1) else min(w * 0.602, d * 0.694)
    aw = 0.679 if hip else 0.474
    if hip == 0:
        for side in (-1, 1):
            x = side * w
            g.shell(
                [
                    [
                        (x, t * d, z - 0.104),
                        (x, t * d, z + (0.193 + 0.806 * (1 - abs(t)) ** 1.42) * rise),
                    ]
                    for t in points(-1, 1, 14)
                ],
                WALL[style % 4],
            )
            g.box((x, 0, z + 0.463 * rise), (0.12, 0.14, 0.971 * rise), HEART)
            g.box((x, 0, z + 0.22 * rise), (0.145, 1.68 * d, 0.118), TEAK[1])
            for s in (-1, 1):
                g.beam((x, 0, z + 0.68 * rise), (x, s * d * 0.54, z + 0.029), 0.089, TEAK[1])
    g.box((0, 0, z - 0.01), (w * 2 + 0.24, d * 2 + 0.27, 0.117), HEART)
    roof(g, w + aw, d + 0.885, z - 0.069, rise, hip, style % 6, fine, 0.254 if hip else 0.109)
    if fine > 1 and style % 3 != 1:
        for x in (-w + 1.352, w - 0.87):
            lamp(g, (x, -d - 0.192, 2.708), 0.639)
    return g


CACHE = {}


def building(x, y, r, w, d, N, levels, style, fine, title="", board="", scale=1):
    spec = w, d, N, levels, style, fine
    name = ("楼 · " if levels > 1 else "铺 · ") + (title or "瓦肆")
    p = (x, y, H - 0.008)
    if spec in CACHE:
        a = duplicate(CACHE[spec], name, p, r=(0, 0, r))
    else:
        a = house(*spec).out(name, p, r=(0, 0, r))
        CACHE[spec] = a
    a.scale = (scale,) * 3
    if title:
        sign(a, title, (0, -d - 0.199, 2.842), 0.359)
    if board:
        vertical(a, board, (-w + 0.586, -d, 2.973), 0.381, 1.62, 1 if style % 2 else -1)
    return a


def gate():
    # S07: square opening and a long single-storey gallery, off the axis of the river.
    g = Mesh()
    stone = texture(mat("Old ramparts", "776b5c"), (1, 1, 3), 2, 0.37, 0.023)
    h = 8.643
    for s in (-1, 1):
        x = s * 3.76
        g.box((s * 7.21, 0, h / 2), (6.92, 11.72, h), stone)
        g.box((s * 10.836, 0, h / 2), (1.77, 11.636, h + 0.2), stone, (0, -s * 0.18, 0))
        g.box((s * 3.815, -6.08, 3.502), (0.295, 0.702, 7.101), HEART)
        g.box((s * 4.15, -5.973, 3.502), (0.418, 0.616, 7.142), FLAX[1])
        for j in range(28):
            x1 = s * (3.73 + 6.342 * 0.5)
            g.box((x1, -5.909, j * 0.283 + 0.105), (6.32, 0.147, 0.244), stone)
        g.box((s * 7.17, -6.01, 7.863), (7.11, 0.342, 0.536), stone)
    g.box((0, 0, h - 1.021), (13.1, 11.95, 2.05), stone)
    g.box((0, -6.034, 7.058), (8.946, 1.03, 0.586), TEAK[4])
    g.box((0, -6.034, 7.496), (9.452, 0.977, 0.326), FLAX[1])
    for i in range(17):
        x = -12.91 - i * 1.126
        g.box((x, 0, h * 0.334), (1.139, 8.234, h * 0.68), stone)
        for k in (-1, 1):
            g.box((x, 4.1 * k, 6.193), (1.162, 0.262, 0.675), STONE[1])
    g.box((0, 0, h + 0.068), (22.369, 12.346, 0.453), STONE[2])
    for s in (-1, 1):
        for x in points(-10.98, 10.98, 32):
            g.box((x, s * 6.01, h + 0.642), (0.116, 0.134, 0.951), HEART)
        for j in (0.35, 0.819, 1.015):
            g.box((0, s * 6.01, h + j), (22.098, 0.133, 0.124), VERMILION if j > 1 else HEART)
    facade(g, 9.57, 4.71, 4.53, h + 0.274, 7, 3, 1, 1)
    roof(g, 11.32, 6.12, h + 4.81, 3.342, 5.809, 1, 1, 0.384)
    g.out("城门 · 市街远处", (-29.5, 75, H - 0.04), r=(0, 0, 0.301))


def streets():
    section("50  檐下   •   Shops")
    # Main road, two pairs of corner shops and verandas on the bridge approaches.
    for s, u, title, board, style, level in [
        (-1, -1, "陳家茶坊", "茶湯", 4, 1),
        (-1, 1, "腳店", "酒", 2, 2),
        (1, -1, "正店", "新酒", 3, 2),
        (1, 1, "米行", "米行", 1, 1),
    ]:
        a = 0 if u > 0 else pi
        building(s * 21.41, u * 9.17, a, 4.15, 2.86, 3, level, style, 2, title, board)
    for s, u, title, board, style in [
        (-1, -1, "綢布", "彩帛", 3),
        (-1, 1, "張記", "香料", 4),
        (1, -1, "客舍", "客舍", 6),
        (1, 1, "香藥鋪", "飲子", 7),
    ]:
        a = 0 if u > 0 else pi
        building(
            s * 31.72,
            u * 9.81,
            a + 0.018 * s,
            4.501,
            3.42,
            3,
            1 + (style == 7),
            style,
            1,
            title,
            board,
        )
    # Waterfront row, with a recess near -25 for the towpath.
    for s, entries in [
        (
            1,
            [
                (23.93, -17.85, 1, 1, "王家茶湯"),
                (26.94, -27.28, 2, 0, "臨河客舍"),
                (25.73, -37.42, 1, 9, "糧米"),
                (24.43, -47.36, 1, 0, ""),
                (24.97, 17.493, 1, 3, "菓子"),
                (25.12, 27.707, 2, 2, "清風樓"),
                (20.62, 37.436, 1, 5, "茶坊"),
                (21.87, 46.66, 1, 9, "香料"),
                (23.1, 56.564, 2, 4, ""),
                (25.0, 66.13, 1, 5, ""),
            ],
        ),
        (
            -1,
            [
                (24.64, -17.952, 1, 4, "酒肆"),
                (26.0, -27.364, 1, 8, ""),
                (27.68, -37.11, 1, 1, "飲子"),
                (26.3, -47.11, 1, 4, ""),
                (25.13, 17.35, 1, 1, "熟食"),
                (28.31, 26.768, 1, 5, ""),
                (26.997, 36.393, 2, 3, "腳店"),
                (23.24, 47.283, 1, 4, "茶湯"),
                (22.986, 56.61, 1, 3, ""),
            ],
        ),
    ]:
        for i, (x, y, levels, style, title) in enumerate(entries):
            a = -s * pi / 2 + rnd.uniform(-0.06, 0.06)
            building(
                s * x, y, a, 3.835, 2.764, 3, levels, style, 2 if 15 < abs(y) < 38 else 1, title
            )
    section("51  瓦舍   •   Roofscape")
    # Re-use low-detail sources in staggered courtyards beyond the main action.
    for s in (-1, 1):
        for k in range(6):
            x = s * (36.3 + 10.72 * k)
            for i in range(-7, 9):
                y = 10.152 * i + (0.647 if k % 2 else -0.712)
                if k == 0 and (abs(i) < 2 or (s < 0 and i > 5)):
                    continue
                if i == 0 or (s < 0 and y > 62 and k < 3) or rnd.random() < 0.172:
                    continue
                if abs(y) > 55 and k >= 4:
                    continue
                style = rnd.randrange(6)
                levels = 1 + (rnd.random() < 0.235)
                a = (0 if i > 0 else pi) if (abs(i) == 1 or k % 2) else -s * pi / 2
                building(
                    x + rnd.uniform(-0.425, 0.425),
                    y + rnd.uniform(-0.572, 0.572),
                    a + rnd.uniform(-0.054, 0.054),
                    3.712,
                    2.664,
                    3,
                    levels,
                    style,
                    0,
                    scale=rnd.uniform(0.887, 1.01),
                )
    for k in range(-5, 6):
        if k in (-3, -2, -1, 0, 1):
            continue
        building(k * 10.62, 89.18, 0, 3.712, 2.664, 3, 1, rnd.randrange(6), 0)
    gate()
    # Distant low crossing, nearly lost in haze. It closes the water at the horizon.
    g = Mesh()
    for x in points(-24.0, 24.0, 12):
        g.box((x, 0, 0.84), (0.392, 2.625, 3.54), STONE[2])
        g.box((x, 0, 2.211), (0.574, 3.261, 0.471), HEART)
    g.box((0, 0, 2.53), (48.1, 3.395, 0.325), HEART)
    for x in points(-24, 24, 52):
        g.box((x, -1.656, 3.066), (0.112, 0.123, 1.045), HEART)
    for z in (2.931, 3.25, 3.503):
        g.box((0, -1.656, z), (48.1, 0.116, 0.116), FLAX[0])
    g.out("远汀 · distant crossing", (0, 86.02, 0))
