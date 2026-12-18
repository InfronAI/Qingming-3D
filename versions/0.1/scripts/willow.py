"""Bent willow limbs with drooping, wind-lagged sprays of spring leaves."""

from palette import *
from forms import cubic, sweep
import numpy as np

trees = {}


def willow(p, scale=1, rot=0, variant=0, headroom=0):
    identity = (variant, headroom)
    if identity not in trees:
        trees[identity] = grow(variant, headroom)
    tree = obj("Willow", trees[identity], p, r=(0, 0, rot))
    tree.scale = (scale,) * 3
    return tree


def grow(variant, headroom):
    rng = random.Random(7251 + 239 * variant)
    u, choose = rng.uniform, rng.choice
    g = Mesh()
    fork = V((u(-0.49, 0.49), 0.063, 3.72))
    trunk = cubic((0, 0, -0.21), (0.27, 0.12, 1.24), (-0.31, -0.17, 1.99), fork, 12)
    sweep(
        g, trunk, [0.43 - 0.18 * t / 12 + 0.081 * exp(-t) for t in range(13)], bark, 16, (1, 0, 0)
    )
    for i in range(7):
        a = i * 2.4
        d = V((cos(a), sin(a), 0))
        sweep(
            g,
            [
                V((0.048, 0.02, 0.79)),
                d * 0.3 + V((0, 0, 0.27)),
                d * 0.58 + V((0, 0, 0.045)),
                d * 0.686 - V((0, 0, 0.154)),
            ],
            (0.13, 0.18, 0.102, 0.03),
            bark,
            7,
        )
    # Each range of vertices has an attachment point and its own phase delay.
    strands = []
    spring = [
        mat("Sprig" + str(i), c, 0.65)
        for i, c in enumerate(("789044", "a0ae52", "819948", "b9bd59", "577245", "9baa6a"))
    ]

    def spray(tip, az, length, kind):
        first = len(g.verts)
        dir = V((cos(az), sin(az), 0))
        side = V((-dir.y, dir.x, 0))
        drift = u(0.1, 0.56)
        turn = u(-1.2, 1.2)

        def anchor(t):
            return (
                tip
                + dir * (drift * (1 - exp(-6 * t)) + 0.087 * sin(7.2 * t))
                + side * (turn * t * 0.32 + 0.107 * sin(5 * t))
                - V((0, 0, length * t**1.18))
            )

        count = max(9, round(length / 0.15))
        # Trim just the low tips at the towpath while preserving the original
        # branch order and density. The last leaf can extend below its twig.
        if headroom:
            length = min(length, max(0.32, tip.z - headroom - 0.358))
        chain = [anchor(i / count) for i in range(count + 1)]
        sweep(g, chain, [0.013 - 0.009 * j / count for j in range(count + 1)], greens[0], 4)
        for j in range(1, count + 1):
            for s in (-1, 1):
                point = anchor((j - u(0, 0.55)) / count)
                a = az + 1.47 * s + 0.6 * sin(j * 0.84) + u(-0.9, 0.9)
                r = V((cos(a), sin(a), 0))
                width = V((-r.y, r.x, u(-0.65, 0.63))) * u(0.022, 0.038)
                size = u(0.74, 1.21)
                mid = point + size * (0.092 * r - V((0, 0, u(0.037, 0.099))))
                end = point + size * (u(0.106, 0.17) * r - V((0, 0, u(0.158, 0.271))))
                vein = mid + r * 0.009 + V((0, 0, 0.012))
                g.part(
                    [point, mid + width, vein, end, mid - width],
                    [(0, 1, 2), (1, 3, 2), (3, 4, 2), (0, 2, 4)],
                    choose([kind, kind, kind, choose(spring)]),
                    True,
                )
        strands.append((first, len(g.verts), tip.z, length, az))

    for i in range(13):
        a = i * 2.4 + u(-0.35, 0.35)
        v = V((cos(a), sin(a), 0))
        start = trunk[8 + i % 5]
        high = 1.72 + i % 4 * 0.45 + u(-0.1, 0.21)
        reach = u(1.64, 2.56) * (1.0 if i % 4 < 3 else 0.68)
        end = start + v * reach + V((0, 0, high))
        curve = cubic(
            start,
            start + V((0, 0, u(0.48, 1.26))) + v * 0.46,
            end - 0.88 * v + V((0, 0, 0.16)),
            end,
            9,
        )
        sweep(g, curve, [0.168 - 0.137 * j / 9 for j in range(10)], bark, 9)
        for j in range(7):
            b = a + u(-1.65, 1.65)
            origin = curve[4 + j % 6]
            d = V((cos(b), sin(b), 0))
            tip = origin + d * u(0.57, 1.18) + V((0, 0, u(-0.26, 0.79)))
            twig = cubic(
                origin, origin + d * 0.36 + V((0, 0, 0.33)), tip - d * 0.3 + V((0, 0, 0.38)), tip, 6
            )
            sweep(g, twig, [0.043 - 0.034 * k / 6 for k in range(7)], bark, 6)
            # Fill the canopy as well as its outer edge. Leave clearance below.
            for k in (2, 4, 6):
                crown = twig[k]
                length = min(crown.z - 1.78, u(1.23, 3.7) if k == 6 else u(0.98, 2.43))
                spray(crown, b + 0.39 * (k - 5), max(0.74, length), choose(spring))
    o = g.out("Willow nursery")
    o.shape_key_add(name="Still")
    data = np.empty(3 * len(g.verts), np.float32)
    o.data.vertices.foreach_get("co", data)
    orig = data.reshape(-1, 3)
    for i in range(2):
        sk = o.shape_key_add(name=("Breeze", "Trailing tips")[i], from_mix=False)
        sk.slider_min = -1
        xyz = orig.copy()
        for start, end, anchor, length, angle in strands:
            t = np.clip((anchor - orig[start:end, 2]) / length, 0, 1.12)
            weight = 0.058 * t**1.32 * length
            phase = 1.87 * t + 0.59 * sin(angle * 2.12) + i * 0.5 * pi
            xyz[start:end, 0] += weight * np.sin(phase)
            xyz[start:end, 1] += weight * 0.63 * np.cos(phase - 0.36)
            xyz[start:end, 2] += weight * 0.14 * np.cos(phase + angle)
        sk.data.foreach_set("co", xyz.ravel())
        offset, duration = street_clock()
        for f in range(-5 - offset, duration + 9 - offset, 4):
            t = (f + offset) / fps
            gust = 0.63 + 0.27 * sin(1.73 * t + variant)
            key(sk, f, value=gust * sin(t * 2.48 + variant + 0.5 * pi * i))
    mesh = o.data
    mesh.name = "Willow · spring " + str(variant)
    bpy.data.objects.remove(o, do_unlink=True)
    return mesh
