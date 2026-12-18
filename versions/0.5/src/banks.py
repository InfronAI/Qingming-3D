"""S03 / R12. Laden carts, bundles, pennants, front tables and a crowd of
boat people. The ink is part of each sign's animated three-dimensional cloth.
"""

from traffic import *
from bazaar import basket, chest, wares, parasol
from town import crock, VATS, text, GOLD
from junk import lash, coil
from quay import LANDINGS
from functools import lru_cache

randoms = Random(14933)
U = randoms.uniform


@lru_cache(None)
def glyph(ch):
    o = text(None, ch, (0, 0, 0), 1.0, INK)
    bpy.context.view_layer.update()
    data = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    pts = np.array([tuple(v.co) for v in data.vertices])
    faces = [tuple(p.vertices) for p in data.polygons]
    a = pts.min(axis=0)
    b = pts.max(axis=0)
    pts = (pts - 0.5 * (a + b)) / max(b[0] - a[0], b[1] - a[1])
    bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.meshes.remove(data)
    return pts, faces


def pennant(index, x, y, word, height, angle, color=1):
    g = Mesh()
    m = HEART if color >= 0 else DYE[0]
    cloth = DYE[color] if color >= 0 else PAPER
    ink = GOLD if color in (0, 2, 4, 6) else SOOT_INK
    length = 1.991 if len(word) == 1 else 2.382
    w = 1 if len(word) == 1 else 0.842
    center = -0.201 - 0.5 * w
    g.lathe(
        (0, 0, -0.061), [(0.264, 0), (0.243, 0.146), (0.181, 0.347), (0.101, 0.416)], STONE[1], 8
    )
    g.tube((0, 0, 0), (0, 0, height + 0.461), 0.081, POST[3], 0.051, 10)
    g.tube((-w - 0.417, 0, height), (0.265, 0, height), 0.046, BAMBOO, n=9)
    for u in (-w - 0.414, 0.27):
        g.ball((u, 0, height), (0.086, 0.069, 0.073), m, 10, 6)
    g.tube((0, 0, height + 0.382), (0, 0, height + 0.489), 0.073, BRONZE, n=8)
    g.tube((0, 0, height + 0.49), (0, 0, height + 0.72), 0.063, CARMINE, 0.013, n=9)
    for k in range(4):
        a = 2.39 * k
        g.tube(
            (0.037 * cos(a), 0.037 * sin(a), height + 0.441),
            (0.074 * cos(a), 0.085 * sin(a), height + 0.313),
            0.026,
            VERMILION,
            0.012,
            n=5,
        )
    for z in (0.405, height - 0.203, height + 0.033):
        lash(g, (0, 0, z), (0, 0, z + 0.151), 0.077, HEMP, 5, 0.016)
    g.cord(
        [(-w - 0.328, 0, height + 0.04), (0, 0, height + 0.381), (0.2, 0, height + 0.041)],
        0.014,
        LINE,
    )
    for k in range(6):
        g.hoop((center + w * (k / 5 - 0.5), 0, height - 0.034), (1, 0, 0), 0.094, 0.011, LINE, 10, 5)
    pole = g.out("幌杆 · " + word, (x, y, H), r=(0, 0, angle))
    duration = 138 + index * 14
    letters = [glyph(c) for c in word]

    def flag(t):
        q = Mesh()
        phase = t * FPS * tau / duration + 0.937 * index

        def wave(u, v, k=0):
            a = tau * (v - 0.115 * u)
            flow = v * (0.142 + 0.091 * cos(phase * 2 + index) + 0.048 * sin(phase * 5 + u))
            y = sin(a - 3 * phase) * 0.075 * v + 0.055 * sin(u * 5.776 + v * 2.21 - 2 * phase) * (
                0.366 + 0.744 * v
            )
            return (
                center + u * w - flow,
                y - 0.114 * v + k,
                height - 0.117 - v * length + 0.031 * v * sin(4.76 * u + phase * 3 + 0.682),
            )

        for x0, x1, m in (
            (-0.5, -0.432, CARMINE),
            (-0.432, -0.402, HEART),
            (-0.402, 0.402, cloth),
            (0.402, 0.432, HEART),
            (0.432, 0.5, CARMINE),
        ):
            q.shell(
                [
                    [wave(u, v) for u in points(x0, x1, 14 if x1 - x0 > 0.3 else 1)]
                    for v in points(0, 1, 24)
                ],
                m,
                True,
                True,
            )
        for dy in (0, 0.933, 0.961):
            q.shell(
                [[wave(u, v, -0.006) for u in points(-0.496, 0.496, 20)] for v in (dy, dy + 0.019)],
                HEART,
                True,
                True,
            )
        size = 0.671 if len(word) == 1 else 0.589
        for j, (points0, faces) in enumerate(letters):
            middle = 0.477 + (j - (len(letters) - 1) * 0.5) * 0.327
            pts = [
                wave(u * size, middle - v * size * w / length, -0.024 - 0.141 * z)
                for u, v, z in points0
            ]
            q.part(pts, faces, ink)
        for i in range(8):
            u = (i / 7 - 0.5) * 0.897
            p = V(wave(u, 1))
            b = p + V((-0.024, 0.046 * sin(3 * phase + u * 5.12), -0.185 + 0.024 * cos(phase + i)))
            q.tube(p, b, 0.016, CARMINE, 0.024, n=6)
        return q

    shape_sequence("布幌 · " + word, pole, samples(1, duration + 1, 6), flag, True)


SOOT_INK = mat("Banner ink", "312926")


def cart(x, y, r, style):
    # Hand cart. Remains parked behind the towpath and off the camera track.
    g = Mesh()
    for s in (-1, 1):
        p = V((0, s * 0.704, 0.541))
        g.hoop(p, (0, 1, 0), 0.493, 0.052, HEART, 24)
        g.hoop(p, (0, 1, 0), 0.538, 0.018, IRON, 24)
        g.tube((0, s * 0.653, 0.541), (0, s * 0.824, 0.541), 0.114, FLAX[1], 0.089, 10)
        for a in points(0, tau, 16)[:-1]:
            g.beam(p, p + V((cos(a), 0, sin(a))) * 0.482, 0.036, FLAX[2])
        g.box((0, s * 0.497, 0.683), (2.07, 0.091, 0.129), HEART)
        g.slab((0.64, s * 0.487, 0.712), (2.641, s * 0.456, 0.11), 0.091, 0.107, BAMBOO)
        for i in (-1, 0, 1):
            g.box((i * 0.926, s * 0.589, 0.991), (0.081, 0.086, 0.756), FLAX[2])
        for j in (0, 1):
            g.box((0, s * 0.579, 0.943 + j * 0.26), (1.971, 0.067, 0.172), TEAK[j])
    g.tube((0, -0.776, 0.542), (0, 0.776, 0.542), 0.079, HEART, n=10)
    for i in range(10):
        g.box(((i - 4.5) * 0.2, 0, 0.789), (0.193, 1.193, 0.086), TEAK[i % 6])
    if style:
        chest(g, (-0.352, 0, 0.847), 0.991, 0.94, 0.564, TEAK[1])
        basket(g, (0.486, 0.148, 0.854), 0.344, 0.547, -1, False, 1)
        coil(g, (-0.426, 0.012, 1.435), 0.304, 5, 0.018)
    else:
        for j in range(2):
            for i in (-1, 0, 1):
                g.ball(
                    (i * 0.59, 0, 0.971 + 0.351 * j),
                    (0.327, 0.493, 0.213),
                    STRAW[(i + j) % 4],
                    10,
                    6,
                )
        for x1 in (-0.693, 0.692):
            g.cord(
                [
                    (x1, -0.572, 0.712),
                    (x1, -0.491, 1.387),
                    (x1, 0, 1.555),
                    (x1, 0.513, 1.381),
                    (x1, 0.572, 0.712),
                ],
                0.028,
                LINE,
            )
    g.out("待运 · hand cart", (x, y, H + 0.014), r=(0, 0, r))


def goods(x, y, r, style=0):
    g = Mesh()
    if style == 0:
        for i in range(6):
            x0 = (i % 3 - 1) * 0.574
            y0 = (i // 3 - 0.5) * 0.632
            crock(g, (x0, y0, 0.0), U(0.194, 0.271), U(0.512, 0.714), VATS[i % 5], i % 3 == 0, 12)
    elif style == 1:
        for i in range(6):
            y0 = (i % 3 - 1) * 0.452
            x0 = (i // 3 - 0.5) * 0.793
            for j in range(2 + (i == 1)):
                g.ball((x0, y0, 0.157 + j * 0.288), (0.421, 0.254, 0.176), STRAW[(i + j) % 4], 9, 6)
    elif style == 2:
        for j in range(3):
            chest(g, ((j - 0.957) * 0.732, 0.047 * sin(j), 0), 0.697, 0.547, 0.356, TEAK[j])
        chest(g, (-0.253, 0.008, 0.364), 0.941, 0.536, 0.379, FLAX[2])
        coil(g, (-0.26, 0.047, 0.771), 0.216, 4, 0.016)
    elif style == 3:
        for i in range(10):
            y0 = (i % 5 - 2) * 0.211
            z = 0.11 + i // 5 * 0.211
            g.tube((-0.91, y0, z), (0.986, y0, z), 0.105, POST[i % 4], 0.094, n=9)
        for x1 in (-0.714, 0.593):
            g.cord(
                [
                    (x1, -0.54, 0.053),
                    (x1, -0.478, 0.363),
                    (x1, 0, 0.463),
                    (x1, 0.46, 0.4),
                    (x1, 0.544, 0.057),
                ],
                0.026,
                HEMP,
            )
    else:
        for side in (-1, 1):
            basket(
                g, (side * 0.389, 0, 0), 0.33, 0.409, kind=2 if side < 0 else 7, fine=False, handle=1
            )
    g.out("汀上 · cargo", (x, y, H + 0.013), r=(0, 0, r))


def dockhand(i, p, angle):
    # Transfer a basket between a high carrying position and the deck.
    duration = 149 + 13 * (i % 4)

    def lift(t):
        u = (t * FPS / duration + 0.137 * i) % 1
        weight = ramp(u, 0.042, 0.271, 0.564, 0.833)
        turn = 0.209 + 0.316 * sin(u * tau)
        c = V((0.524 + 0.109 * weight, 0.16 * sin(u * tau), 0.279 + 0.779 * weight))
        h = (0.071 * weight - 0.116, 0, 0.487 + 0.321 * weight)
        tilt = 1.157 - 0.902 * weight
        hands = {s: hold(c + V((-0.037, s * 0.211, 0.021)), (1, 0, 0)) for s in (-1, 1)}
        return c, dict(
            hips=h,
            lean=(0.034, tilt, turn * 0.621),
            nod=(0.023, 0.845 - 0.448 * weight, turn * 0.473),
            feet={1: (0.211, 0.168, 0, 0), -1: (-0.176, -0.161, 0, 0)},
            hands=hands,
        )

    frames = samples(1, duration + 1, 5)
    o = human(
        611 + i,
        p,
        angle,
        name="卸货",
        hat=("scarf", "hair", "straw")[i % 3],
        dye=DYE[(3 * i + 2) % 14],
        role="deck",
        pose=lambda t: lift(t)[1],
        frames=frames,
        cycle=True,
        fine=False,
    )
    g = Mesh()
    basket(g, (0, 0, -0.211), 0.224, 0.246, -1, False, 0)
    for j in range(3):
        g.ball(
            (0.103 * cos(j * tau / 3), 0.103 * sin(j * tau / 3), -0.037),
            (0.093, 0.088, 0.082),
            STRAW[j],
            7,
            4,
        )
    load = g.out("卸篓 · river load", parent=o)
    animate(load, frames, lambda t: (lift(t)[0], None), True)


def margins():
    section("55  临水酒旗   •   Signs")
    for i, m in enumerate(
        (
            (16.73, -7.488, "酒", 5.42, -1.137, -1),
            (-16.672, 8.084, "茶", 4.451, 1.805, 5),
            (21.494, -30.024, "客舍", 4.87, -1.519, 2),
            (21.193, 16.826, "菓子", 4.024, -1.149, -1),
            (-24.44, -20.288, "酒", 4.428, 0.455, 1),
            (-21.621, 48.677, "茶", 4.595, 1.81, 0),
            (26.721, -5.342, "店", 4.698, 2.41, 1),
        )
    ):
        pennant(i, *m)
    section("56  辎车与货垛   •   Carts")
    for d in (
        (16.421, -11.555, 1.357, 1),
        (-21.35, 15.164, 0.354, 0),
        (21.536, 24.571, -1.497, 1),
        (-20.747, -16.61, 1.41, 0),
        (24.021, -54.351, 2.413, 0),
        (-20.731, 42.316, 1.42, 1),
    ):
        cart(*d)
    for d in (
        (21.192, -34.458, 1.42, 3),
        (20.876, -46.395, 1.541, 2),
        (21.127, -39.84, 1.833, 0),
        (21.949, -32.881, 1.372, 1),
        (18.709, -16.324, 0.316, 1),
        (14.852, -9.736, 1.787, 0),
        (16.492, 12.742, 1.333, 4),
        (20.743, 21.614, -1.073, 2),
        (18.561, 29.217, 1.593, 1),
        (20.832, 25.898, 1.411, 0),
        (16.12, 35.85, -1.167, 3),
        (-22.62, -23.6, 1.25, 4),
        (-21.786, 20.328, 0.81, 2),
        (-23.081, 28.638, 1.36, 1),
        (-21.742, 36.07, 1.714, 0),
        (-19.118, 45.537, 0.44, 2),
        (-14.791, 9.451, 0.37, 4),
        (13.266, 6.372, 0, 4),
        (11.232, -7.118, 0.331, 2),
        (-13.648, -7.13, 1.053, 0),
        (14.546, 7.615, 1.472, 1),
        (26.79, 9.364, -0.461, 4),
    ):
        goods(*d)
    section("57  过客   •   Quayside")
    for i, (s, y, edge, w, u) in enumerate(LANDINGS):
        x = s * (edge + 0.731)
        if i in (0, 1, 4, 5, 6):
            dockhand(i, (x, y, 0.686), pi if s > 0 else 0.0)
        else:
            commerce(640 + i, x, y, pi if s > 0 else 0.0, False, True, name="候船", floor=0.686)
    for i, (x, y, a) in enumerate(
        (
            (15.343, -11.441, 3.612),
            (15.663, -12.148, 3.651),
            (14.74, -7.801, 4.35),
            (12.681, -6.584, 2.814),
            (11.322, -5.907, 3.413),
            (17.415, -16.039, 2.896),
            (17.206, -15.301, 3.021),
            (22.613, -31.378, 0.823),
            (20.78, -36.96, 1.834),
            (21.391, -37.72, 2.952),
            (19.416, -41.08, 3.648),
            (21.022, -51.28, 2.667),
            (20.067, -53.229, 4.386),
            (12.867, 7.661, 3.146),
            (14.524, 11.193, 2.004),
            (15.117, 11.741, 3.166),
            (17.141, 13.862, 3.936),
            (18.645, 17.901, 3.43),
            (19.211, 17.553, 3.776),
            (19.741, 23.658, 1.671),
            (20.436, 23.311, 2.21),
            (18.961, 30.279, 4.252),
            (-15.487, 11.061, 1.231),
            (-14.894, 11.07, 0.131),
            (-17.661, 14.147, 0.531),
            (-17.928, 14.92, 0.43),
            (-12.164, 6.013, -0.316),
            (-13.116, 6.645, -0.13),
            (-19.953, 21.019, 1.567),
            (-20.275, 22.11, -0.831),
            (-22.176, 25.24, -0.711),
            (-20.461, -19.581, 1.213),
            (-20.486, -18.866, -0.823),
            (-18.793, -15.84, 0.641),
            (-18.413, -15.29, 0.426),
            (-12.292, -8.13, 0.516),
        )
    ):
        commerce(
            674 + i,
            x,
            y,
            a,
            scale=0.829 if i % 9 == 1 else U(0.894, 1.023),
            name="岸客",
            floor=H + 0.004,
        )
    # Two further ranks leave narrow breaks in the silhouette. Keep the
    # travelling lanes clear, including the folds of a passing umbrella.
    for j, (x, s, scale) in enumerate(
        (
            (-7.611, -1, 0.95),
            (-6.058, -1, 0.746),
            (-4.488, -1, 0.901),
            (-3.581, -1, 0.824),
            (-1.799, -1, 0.991),
            (-0.675, -1, 0.851),
            (1.825, -1, 0.899),
            (3.944, -1, 0.828),
            (6.122, -1, 0.944),
            (7.711, -1, 0.813),
            (-7.341, 1, 0.879),
            (-6.627, 1, 1.04),
            (-4.371, 1, 0.92),
            (-3.284, 1, 0.916),
            (-1.782, 1, 0.91),
            (0.251, 1, 0.706),
            (1.636, 1, 0.963),
            (3.246, 1, 0.836),
            (5.585, 1, 0.936),
            (6.393, 1, 0.976),
            (7.491, 1, 0.812),
            (-5.39, 1, 0.867),
            (-2.664, -1, 0.911),
            (5.038, -1, 0.996),
        )
    ):
        y = s * (2.793 + 0.172 * sin(j * 1.49))
        angle = s * pi / 2 + 0.431 * sin(j * 1.831)
        commerce(
            741 + j,
            x,
            y,
            angle,
            False,
            False,
            scale,
            name="驻足",
            hat="double" if scale < 0.76 else None,
            shirt="robe" if j % 4 == 1 else "street",
        )
