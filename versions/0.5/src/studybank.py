"""Two extra sectional banks for the isolated model. Not part of the river set."""

import bpy
from form import Mesh, section, H, deck
from random import Random


def material(name, code):
    m = bpy.data.materials.new("断面 · " + name)
    m.diffuse_color = tuple(
        ((k / 255 + 0.055) / 1.055) ** 2.4 for k in bytes.fromhex(code)
    ) + (1,)
    return m


def banks():
    section("剖开两岸 · Optional cross-section")
    rng = Random(1043)
    stone = [
        material("护岸 " + str(i), c)
        for i, c in enumerate("887f69 a0957a 97876d 8e8067 8b836f".split())
    ]
    earth = [
        material("土层 " + str(i), c)
        for i, c in enumerate(
            "584134 705641 836145 775940 936f4a a98158 b59366 c2a174".split()
        )
    ]
    out = []
    for s in (-1, 1):
        g = Mesh()
        x0, x1 = 10.69, 17.76
        levels = (-0.46, -0.16, 0.121, 0.356, 0.618, 0.782, 1.13, 1.32, H - 0.19)
        for j, (a, b) in enumerate(zip(levels, levels[1:])):
            g.box(
                (s * (x1 + x0) / 2, 0, (a + b) / 2),
                (x1 - x0, 12.88, b - a - 0.0015),
                earth[j],
            )
        for j in range(6):
            a = j * 0.299 - 0.02
            y = -6.44
            while y < 6.44 - 0.02:
                v = min(6.44, y + rng.uniform(0.93, 1.58))
                if 6.44 - v < 0.32:
                    v = 6.44
                left = 10.01 + j * 0.042
                g.box(
                    (s * (x0 + left) / 2, (y + v) / 2, a + 0.1495),
                    (x0 - left, v - y - 0.014, 0.289),
                    rng.choice(stone),
                )
                y = v
        for sign in (-1, 1):
            g.box(
                (s * (x1 + x0) / 2, sign * 5.48, H - 0.098),
                (x1 - x0, 1.918, 0.181),
                earth[-1],
            )
        for j in range(20):
            a = x0 + (x1 - x0) * j / 20
            b = a + (x1 - x0) / 20
            top = min(deck(b) - 0.23, H - 0.012) if a <= 17.1 else H - 0.012
            if top > H - 0.184:
                g.box(
                    (s * (a + b) / 2, 0, (top + H - 0.19) * 0.5),
                    (b - a, 9.042, top - H + 0.19),
                    earth[-1],
                )
        out.append(g.out(("东" if s > 0 else "西") + " · 岸堤断面", bevel=0.008))
    bpy.context.view_layer.update()
    return out
