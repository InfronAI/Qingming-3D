from palette import *
from forms import hoop, sweep, cord
from wharf import hemp
from frontage import lantern
from sampan import boat
from water import waves as water


def bridge():
    g = Mesh()
    R = C["span"] / 2
    planks = [
        grain(mat("Deck " + str(j), v, 0.55), 3.39, 0.316, (13, 0.74, 5), 0.004)
        for j, v in enumerate(["a16344", "a16b49", "926043", "af7850", "a6714b"])
    ]
    for i in range(96):
        a, b = -R + 2 * R * i / 96, -R + 2 * R * (i + 1) / 96
        g.beam(
            (a + 0.0025, 0, h(a) - 0.093),
            (b - 0.0025, 0, h(b) - 0.093),
            6,
            random.choice(planks),
            0.185,
        )
        g.beam((a - 0.002, 0, h(a) - 0.187), (b + 0.002, 0, h(b) - 0.187), 5.96, timber, 0.093)
        for y in (-2.658, -0.419, 0.419, 2.658):
            x = (a + b) / 2
            g.tube((x, y, h(x) - 0.041), (x, y, h(x) + 0.006), 0.019, bark, n=9)
        if abs(a) > 7.7 and i % 2 == 0:
            g.box((a, 0, h(a)), (0.052, 5.54, 0.022), timber, (0, -atan2(h(b) - h(a), b - a), 0))
    for j in range(19):
        x = (j / 9 - 1) * R
        g.box((x, 0, h(x) - 0.47), (0.36, 6.83, 0.41), timber)
        for s in [-1, 1]:
            y = s * 2.89
            g.box((x, y, h(x) + 0.26), (0.17, 0.17, 1.52), wood)
            g.lathe(
                (x, y, h(x)),
                [
                    (0.126, 0.982),
                    (0.126, 1.037),
                    (0.097, 1.068),
                    (0.109, 1.121),
                    (0.089, 1.172),
                    (0.045, 1.226),
                    (0.011, 1.246),
                ],
                oak,
                12,
            )
            for dz in (0.955, 1.056):
                g.lathe((x, y, h(x) + dz), [(0.119, 0), (0.119, 0.024)], timber, 12)
            for dz in (0.176, 0.483):
                g.box((x, y, h(x) + dz), (0.202, 0.2, 0.043), timber)
            g.beam((x, y, h(x) + 0.33), (x, s * 3.32, h(x) - 0.5), 0.115, timber)
            g.box((x, s * 3.43, h(x) - 0.46), (0.24, 0.055, 0.24), oak)
            g.tube((x, s * 3.446, h(x) - 0.46), (x, s * 3.489, h(x) - 0.46), 0.071, timber, n=12)
            g.ball((x, s * 3.493, h(x) - 0.46), (0.032, 0.014, 0.032), gilt, 10, 6)
            if j in (3, 6, 9, 12, 15):
                # Short pendants on protected frames outside the walking lane.
                g.beam((x, y, h(x) + 0.564), (x, s * 3.33, h(x) + 0.539), 0.065, timber)
                g.beam((x, y, h(x) + 0.249), (x, s * 3.231, h(x) + 0.525), 0.051, wood)
                lantern(g, x, s * 3.259, h(x) + 0.184, 0.531)
            if j == 18:
                continue
            b = x + R / 9
            for dz in [0.11, 0.54, 0.96]:
                g.beam((x, y, h(x) + dz), (b, y, h(b) + dz), 0.108, wood if dz < 0.9 else timber)
            for k in (1, 2, 3):
                t = mix(x, b, k / 4)
                g.box((t, y, h(t) + 0.34), (0.07, 0.075, 0.5), timber)
    for j in range(8):
        x = (j / 4.5 - 1) * R + R / 4.5
        g.box((x, 0, h(x) - 1.062), (0.243, 6.364, 0.292), timber)
        for s in (-1, 1):
            g.box((x, s * 3.194, h(x) - 1.066), (0.188, 0.047, 0.208), oak)
            for k in range(4):
                g.box((x, s * (2.833 + 0.052 * k), h(x) - 1.065), (0.274, 0.035, 0.335), hemp)
        for y0 in (-2.115, -0.705, 0.705, 2.115):
            g.beam(
                (x - 0.615, y0 - 0.642, h(x - 0.615) - 0.668), (x, y0, h(x) - 1.106), 0.155, wood
            )
            g.beam(
                (x, y0, h(x) - 1.106), (x + 0.615, y0 + 0.642, h(x + 0.615) - 0.668), 0.155, wood
            )
    for i in range(9):
        y = (i - 4) * 0.705
        for j in range(9):
            x = (j / 4.5 - 1) * R
            b = x + R / 4.5
            for off, d in ((0.32, 0.24), (0.93, 0.44)):
                g.beam(
                    (x - 0.08, y, h(x) - off),
                    (b + 0.08, y, h(b) - off),
                    d,
                    wood if i % 2 else timber,
                )
            a = x + (b - x) * 0.64
            g.beam((x, y, h(x) - 0.42), (a, y, h(a) - 1.02), 0.225, oak)
            g.beam((b, y, h(b) - 0.42), (a, y, h(a) - 1.02), 0.225, oak)
            if i in [0, 8]:
                for t in [0.1, 0.2, 0.85]:
                    xx = mix(x, b, t)
                    g.box(
                        (xx, y, mix(h(x), h(b), t) - 0.92),
                        (0.062, 0.46, 0.5),
                        bark,
                        (0, -atan2(h(b) - h(x), b - x), 0),
                    )
    for s in (-1, 1):
        g.box((s * (R - 0.4), 0, 0.52), (2.1, 7.3, 1.63), brick)
        for t in (-1, 1):
            x = s * 10.89
            y = t * 2.87
            z = h(x)
            g.tube((x, y, z), (x, y, z + 4.2), 0.086, timber)
            g.lathe((x, y, z + 4), [(0.11, 0), (0.14, 0.21), (0.055, 0.4)], gilt)
            for amount in (-1, 1):
                g.tube((x, y, z + 3.13), (x + 0.587 * amount, y, z + 3.131), 0.041, timber)
                lantern(g, x + 0.486 * amount, y, z + 2.662, 0.707)
            for k in range(3):
                g.box((x, y, z + 3.9 - k * 0.19), (0.73 - k * 0.13, 0.21, 0.075), red)
    g.out("Woven arch", bevel=0.012)


def bank():
    g = Mesh()
    for s in (-1, 1):
        g.box((s * 39, 0, 0.32), (50, 144, 2.66), earth)
        g.box((s * 13.93, 0, 0.53), (0.76, 126, 1.94), wet)
        for i in range(4):
            for j in range(-39, 40):
                g.box(
                    (s * random.uniform(13.68, 13.75), j * 1.44 + i % 2 * 0.72, 0.185 + i * 0.414),
                    (0.52, 1.426, 0.399),
                    [wet, brick, brick, brick][i],
                )
        for y in [-19, -5, 13, 30]:
            for j in range(6):
                g.box(
                    (s * (13.25 - j * 0.4), y, 0.68 - j * 0.132),
                    (0.44, 3.6, 1.84 - j * 0.26),
                    brick,
                )
            for t in (-1, 1):
                g.tube(
                    (s * 11.05, y + t * 1.91, -0.3), (s * 11.05, y + t * 1.91, 1.14), 0.14, timber
                )
    g.out("Quays", bevel=0.025)
