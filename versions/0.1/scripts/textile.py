"""Rolled double cuffs with a brocaded band. Profiles are in millimetres."""

from palette import *
from forms import sweep

inner = grain(mat("Silk lining", "f1ddb9", 0.61), 789, 0.065, (1, 1.71, 1.71), 0.000074)
filament = mat("Couching · ochre", "d5a460", 0.43, 0.135)
highlight = mat("Couching · straw", "f4da9f", 0.51, 0.083)
piping = mat("Braid · ink", "3d3634", 0.65)


def fabric(dye):
    name = dye.name + " · fine cloth"
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = dye.copy()
    m.name = name
    n = m.node_tree.nodes
    link = m.node_tree.links.new
    b = n.get("Principled BSDF")
    b.inputs["Sheen Weight"].default_value = 0.21
    b.inputs["Sheen Roughness"].default_value = 0.58
    b.inputs["Sheen Tint"].default_value = m.diffuse_color
    tc = n.new("ShaderNodeTexCoord")
    tc.location = (-1120, -389)
    weave = n.new("ShaderNodeTexNoise")
    weave.location = (-868, -384)
    weave.inputs["Scale"].default_value = 1083
    weave.inputs["Detail"].default_value = 2.23
    weave.inputs["Roughness"].default_value = 0.53
    link(tc.outputs["Object"], weave.inputs[0])
    relief = n.new("ShaderNodeBump")
    relief.location = (-305, -314)
    relief.inputs["Strength"].default_value = 0.34
    relief.inputs["Distance"].default_value = 0.000192
    link(weave.outputs[0], relief.inputs["Height"])
    if b.inputs["Normal"].is_linked:
        link(b.inputs["Normal"].links[0].from_socket, relief.inputs["Normal"])
    link(relief.outputs[0], b.inputs["Normal"])
    return m


def silk(parent, x, sign, dye, z=0, scale=1):
    g = Mesh()
    face = fabric(dye)
    trim = fabric(cloths[4] if dye == cloths[2] else cloths[6] if dye == cloths[0] else dyed_trim())
    stitched = S.name in ("toast", "cups", "fruit")
    length = 77 if stitched else 262

    # Compress the underside slightly on the table. Flow into a wider outer sleeve.
    def at(u, a, r):
        fold = (
            0.036 * sin(8 * a + u * 0.017)
            + 0.019 * cos(13 * a - u * 0.027)
            + 0.013 * sin(6 * a + u * 0.043)
        )
        w = r * (1 + fold) + 0.64 * cos(2 * a + u * 0.118)
        bend = max(0, u - 45) / 220
        dx = sign * (u + 0.88 * sin(4 * a + 0.11 * u) + 0.47 * cos(3 * a))
        h = z + 1.081 * w * sin(a) + 3.87 * bend - 1.68
        if S.name in ("soup", "coin", "fruit"):
            h += max(0, (-h - 40.76)) ** 1.2 * 0.26
        return V((x + dx, w * cos(a), h)) * 0.001

    def shell(profile, material):
        rows = [[at(u, tau * i / 112, r) for i in range(112)] for u, r in profile]
        g.rings(rows if sign > 0 else rows[::-1], material, False, True)

    shell(
        [
            (22, 27),
            (3, 26.8),
            (0, 28),
            (-1.38, 30.6),
            (-1.35, 34.1),
            (-0.08, 36.3),
            (1.5, 37.3),
            (3.461, 37.3),
            (5, 36.9),
            (7, 37.32),
            (10, 38.13),
            (13, 38.33),
            (14.54, 38.14),
            (17, 38.27),
            (20, 39.8),
            (24, 41.27),
        ],
        inner,
    )
    shell([(3.4, 37.5), (4.35, 37.51)], filament)
    shell([(6.2, 37.28), (6.75, 37.47)], highlight)
    shell(
        [
            (32, 36.7),
            (19.6, 36.7),
            (14.2, 37.6),
            (12.82, 39.37),
            (12.89, 42.16),
            (13.27, 44.18),
            (14.49, 45.92),
            (16.38, 46.44),
            (19, 46.9),
            (24, 47.4),
            (30, 47.77),
            (37, 48.222),
            (42, 48.6),
            (44, 48.6),
            (46, 48.16),
            (48, 48.12),
        ],
        trim,
    )
    # Corded hem with a subtler secondary row on the lining.
    for u, w in ((15.71, 46.43), (19.1, 47.02), (39.773, 48.6), (43.13, 48.65)):
        shell(
            [
                (u - 0.6, w - 0.22),
                (u - 0.48, w + 0.44),
                (u, w + 0.736),
                (u + 0.49, w + 0.51),
                (u + 0.8, w - 0.2),
            ],
            filament,
        )

    def thread(u, a):
        return at(u, a, 45.8 + 0.073 * u + 0.263)

    # A continuous double vine. Alternate the side of each silk leaf.
    for s in (-1, 1):
        pts = [
            thread(29.5 + s * 4.08 * sin(a * 16), a) for a in (k * tau / 384 for k in range(385))
        ]
        sweep(g, pts, 0.000387, filament if s < 0 else highlight, 6)
    for j in range(32):
        a = (j + 0.5) * tau / 32
        v = (-1) ** j
        base = thread(29.5, a)
        g.ball(base, (0.00119,) * 3, highlight, 8, 6)
        for s in (-1, 1):
            pts = [
                thread(29.5 + s * (5.31 + 2.53 * sin(pi * k / 8)), a + (k - 4) * 0.016 * v)
                for k in range(9)
            ]
            sweep(g, pts, [0.00011 + 0.00048 * sin(pi * k / 8) for k in range(9)], filament, 6)
    profile = [(43.1, 46.2), (45.7, 48.51), (46.7, 49.25), (48, 49.51), (50.1, 49.67), (52, 49.52)]
    for t in range(55, length + 4, 3):
        profile.append(
            (t, 49.325 + 0.095 * (t - 52) + 1.887 * cos(0.161 * t) * exp(-(t - 52) / 58))
        )
    if S.name in ("toast", "cups"):
        # Roll the back of the cuff under the sleeve, so a steeply raised
        # forearm cannot expose the open edge of a short tube.
        profile = [point for point in profile if point[0] <= 61]
        profile.extend(
            [
                (62, 49.7),
                (64, 49.1),
                (65.5, 47.3),
                (66.1, 45.2),
                (65.4, 41.9),
                (63, 35.4),
                (61.6, 29.7),
            ]
        )
    shell(profile, face)
    # A double lockstitch just below the piping.
    for j in range(84):
        a = j * tau / 84
        sweep(g, [at(50.1, a + t, 50.15) for t in (0, 0.023, 0.047)], 0.000243, filament, 4)
    o = g.out("Silk sleeve", parent=parent)
    o.scale = (scale,) * 3
    return o


def dyed_trim():
    return mat("Braid · madder", "562937", 0.71)
