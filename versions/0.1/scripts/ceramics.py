"""Carved celadon, metal-bound lips and an animated tea surface in local cup space."""

from palette import *
from forms import hoop, sweep
from sculpting import spline
import numpy as np

jade = mat("Incised celadon", "558980", 0.235)
porcelain = mat("Glaze · edge", "b0cabe", 0.226)
clay = grain(mat("Biscuit foot", "b19776", 0.61), 308, 0.14, bump=0.000106)
gold = grain(mat("Gilt lip", "dba454", 0.237, 0.68), 498, 0.078, bump=0.000034)


def glaze():
    m = grain(mat("Celadon", "81af9d", 0.234), 94, 0.116, bump=0.000068)
    ns = m.node_tree.nodes
    link = m.node_tree.links.new
    bs = ns["Principled BSDF"]
    bs.inputs["Coat Weight"].default_value = 0.41
    bs.inputs["Coat Roughness"].default_value = 0.157
    bs.inputs["Coat IOR"].default_value = 1.51
    bs.inputs["IOR"].default_value = 1.45
    tc = next(n for n in ns if n.type == "TEX_COORD")
    crackle = ns.new("ShaderNodeTexVoronoi")
    crackle.feature = "DISTANCE_TO_EDGE"
    crackle.location = (-851, 621)
    crackle.inputs["Scale"].default_value = 189
    link(tc.outputs["Object"], crackle.inputs[0])
    extent = ns.new("ShaderNodeMapRange")
    extent.location = (-561, 597)
    extent.inputs["From Max"].default_value = 0.032
    extent.inputs["To Min"].default_value = 0.244
    extent.inputs["To Max"].default_value = 0
    link(crackle.outputs["Distance"], extent.inputs[0])
    dye = ns.new("ShaderNodeMixRGB")
    dye.location = (-192, 304)
    link(extent.outputs[0], dye.inputs[0])
    link(bs.inputs[0].links[0].from_socket, dye.inputs[1])
    dye.inputs[2].default_value = (0.079, 0.157, 0.136, 1)
    link(dye.outputs[0], bs.inputs[0])
    return m


ceramic = glaze()
outer = [
    (0, 26.1),
    (0.14, 28.2),
    (0.86, 29.5),
    (2.1, 29.7),
    (3.9, 29.26),
    (7, 29.5),
    (8.61, 30.134),
    (10.2, 33.88),
    (13.4, 40.2),
    (19.1, 48.7),
    (26.4, 56.3),
    (34.2, 63.157),
    (44, 69.277),
    (54, 74.083),
    (62, 76.861),
    (69.6, 78.482),
    (74.72, 79.119),
    (77.09, 79.326),
    (79.3, 79.724),
    (80.38, 79.41),
]
outer_dense = list(spline(outer, 5))


def radius(z):
    """Nominal outside radius in metres, before the shallow carved recesses."""
    times, radii = zip(*outer_dense)
    return np.interp(np.asarray(z) * 1000, times, radii) * 0.001


def petal(z, a):
    amp = ease((z - 9.8) / 18) * ease((71.8 - z) / 8.94)
    seam = (0.5 + 0.5 * cos(a * 16 + 0.178 * sin(z * 0.099))) ** 3
    return amp * (-0.881 * seam + 0.075 * cos(a * 32))


def body(g):
    n = 192

    def ring(z, r):
        return [
            ((r + petal(z, t)) * 0.001 * cos(t), (r + petal(z, t)) * 0.001 * sin(t), 0.001 * z)
            for t in (j * tau / n for j in range(n))
        ]

    g.rings([ring(z, r) for z, r in outer_dense], ceramic, False)
    g.lathe(
        (0, 0, 0),
        [
            (0.001, 0.00571),
            (0.022, 0.00566),
            (0.024, 0.005),
            (0.0243, 0.0009),
            (0.02485, 0.00002),
            (0.0262, 0),
        ],
        clay,
        n,
        True,
        True,
    )
    inner = [
        (79.41, 80.38),
        (78.91, 80.83),
        (77.33, 80.867),
        (76.531, 80.07),
        (76.08, 78.441),
        (75.2, 73.62),
        (73.69, 67.21),
        (71.5, 60),
        (67.4, 49.78),
        (61.44, 39.65),
        (53.17, 30.41),
        (44.648, 24.16),
        (34.72, 19.13),
        (25.331, 16.6),
        (13.342, 15.323),
        (1.0, 15.1),
    ]
    g.lathe(
        (0, 0, 0), [(r * 0.001, z * 0.001) for r, z in spline(inner, 5)], ceramic, n, closed=False
    )
    g.lathe((0, 0, 0), [(0.001, 0.0147), (0.0011, 0.0151)], ceramic, 24)
    # Keep the outermost lip at precisely 80.4 mm for the shared clink cue.
    g.lathe(
        (0, 0, 0),
        [
            (r / 1000, z / 1000)
            for r, z in [
                (79.2, 77.1),
                (79.85, 77.4),
                (80.26, 77.93),
                (80.4, 79.0),
                (80.12, 79.987),
                (79.76, 80.59),
                (79.167, 80.974),
                (78.616, 81.077),
                (77.19, 81.054),
                (76.49, 80.55),
                (76.29, 80.02),
                (75.98, 78.907),
                (76.16, 78.25),
            ]
        ],
        gold,
        n,
        closed=False,
    )
    for z, r, w, m in [
        (0.004, 0.02938, 0.00038, jade),
        (0.007, 0.02961, 0.00061, ceramic),
        (0.0092, 0.03162, 0.00059, porcelain),
        (0.0716, 0.078919, 0.000327, jade),
        (0.0734, 0.079128, 0.000241, jade),
        (0.07415, 0.07915, 0.000171, porcelain),
        (0.0752, 0.07555, 0.000291, jade),
    ]:
        hoop(g, (0, 0, z), r, w, m, 144, 6)
    # Sixteen overlapping scallops, each traced along the curvature of the bowl.
    for j in range(16):
        angle = (j + 0.5) * tau / 16
        for side in (-1, 1):
            points = []
            for k in range(35):
                u = k / 34
                z = 0.0141 + 0.0532 * sin(1.57 * u)
                a = angle + side * 0.159 * sin(pi * u) ** 0.66
                r = radius(z) + 0.001 * petal(z * 1000, a) + 0.000073
                points.append((r * cos(a), r * sin(a), z))
            sweep(
                g,
                points,
                [0.00012 + 0.000248 * sin(pi * k / 34) ** 0.5 for k in range(35)],
                jade,
                6,
            )
        for level in (0.022, 0.02616):
            r = radius(level) + 0.00004
            g.ball((r * cos(angle), r * sin(angle), level), (0.000825,) * 3, porcelain, 9, 6)


def tea_material():
    m = mat("Tea · amber", "894319", 0.119)
    n = m.node_tree.nodes
    link = m.node_tree.links.new
    bs = n["Principled BSDF"]
    bs.inputs["IOR"].default_value = 1.336
    bs.inputs["Coat Weight"].default_value = 0.617
    bs.inputs["Coat Roughness"].default_value = 0.079
    bs.inputs["Coat IOR"].default_value = 1.337
    bs.inputs["Transmission Weight"].default_value = 0.184
    tc = n.new("ShaderNodeTexCoord")
    tc.location = (-1172, 210)
    xy = n.new("ShaderNodeVectorMath")
    xy.operation = "MULTIPLY"
    xy.inputs[1].default_value = (13.623, 13.623, 0)
    xy.location = (-915, 215)
    link(tc.outputs["Object"], xy.inputs[0])
    distance = n.new("ShaderNodeVectorMath")
    distance.operation = "LENGTH"
    distance.location = (-679, 232)
    link(xy.outputs[0], distance.inputs[0])
    color = n.new("ShaderNodeValToRGB")
    color.location = (-414, 248)
    color.color_ramp.elements[0].color = (0.106, 0.028, 0.009, 1)
    color.color_ramp.elements[1].color = (0.556, 0.226, 0.048, 1)
    color.color_ramp.elements.new(0.81).color = (0.229, 0.066, 0.011, 1)
    link(distance.outputs["Value"], color.inputs[0])
    link(color.outputs[0], bs.inputs[0])
    return m


amber = tea_material()
leaf_dark = mat("Tea · rolled leaf", "4e5125", 0.31)
leaf_light = mat("Tea · tender bud", "888338", 0.39)
bubble = mat("Tea · air", "a77937", 0.091)
bubble.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.72


def add_tea(parent, side):
    rng = random.Random(6613 + side)
    g = Mesh()
    deck = 0.06752
    # Rising meniscus. Extend through the inner wall by a fraction of a millimetre
    # so no dry gap appears between the surface and the glaze during the stroke.
    radii = list(np.linspace(0.00004, 0.0704, 43)) + [
        0.07171,
        0.0725,
        0.0732,
        0.07355,
        0.07389,
        0.0742,
        0.07461,
    ]
    g.lathe(
        (0, 0, 0),
        [(r, deck + 0.00185 * exp((r - 0.0745) / 0.00096)) for r in reversed(radii)],
        amber,
        144,
        True,
        False,
    )
    g.lathe((0, 0, 0), [(0.000041, deck - 0.0001), (0.000041, deck)], amber, 12)
    # Small curled leaves float just below the reflecting surface.
    for j, (x, y, angle, l) in enumerate(
        [
            (-0.034, 0.032, 0.31, 0.0234),
            (-0.024, 0.039, 0.7, 0.0194),
            (0.053, -0.008, -1.24, 0.0188),
            (-0.044, -0.035, -0.514, 0.0146),
        ]
    ):
        edge = V((-sin(angle), cos(angle), 0))
        d = V((cos(angle), sin(angle), 0))
        verts = []
        rib = []
        for i in range(17):
            u = i / 16
            w = 0.14 * l * sin(u * pi) ** 0.84
            center = (
                V((x, y, deck + 0.000327 + 0.000253 * sin(u * 6 + j)))
                + d * l * (u - 0.5)
                + edge * (0.147 * l * sin(pi * u))
            )
            rib.append(center)
            for k in (-1, 0, 1):
                verts.append(
                    center
                    + edge * w * k
                    + V((0, 0, w * (k * sin(pi * u * 1.4 + j) * 0.43 - 0.34 * abs(k))))
                )
        g.part(
            verts,
            [(k, k + 3, k + 4, k + 1) for k in range(48) if k % 3 != 2],
            leaf_dark if j % 2 == 0 else leaf_light,
            True,
        )
        sweep(g, rib, 0.000143, leaf_dark, 5)
    for j in range(37):
        a = (0.661, 2.84, 4.14)[j % 3] + rng.uniform(-0.269, 0.134)
        r = rng.uniform(0.0689, 0.0718)
        w = rng.uniform(0.00032, 0.00131)
        g.ball((r * cos(a), r * sin(a), deck + 0.00018), (w, w, w * 0.694), bubble, 12, 7)
    o = g.out("Tea surface", parent=parent)
    if S.name not in ("soup", "toast", "cups"):
        return
    o.shape_key_add(name="Meniscus")
    pts = np.asarray(g.verts, dtype=np.float32)
    x, y, _ = pts.T
    r = np.hypot(x, y)
    mask = 1 - np.clip((r - 0.069) / 0.0046, 0, 1) ** 2
    fields = [
        x / 0.073,
        y / 0.073,
        np.cos(169 * r) * np.exp(-r * 4),
        np.cos(154 * np.hypot(x - 0.062, y)),
        np.sin(154 * np.hypot(x - 0.062, y)),
    ]
    start = 72 if S.name == "cups" else 0
    for idx, field in enumerate(fields):
        sk = o.shape_key_add(
            name=["Lateral", "Fore-aft", "Concentric", "Impact A", "Impact B"][idx], from_mix=False
        )
        sk.slider_min = -1
        out = pts.copy()
        out[:, 2] += 0.00276 * field * mask
        sk.data.foreach_set("co", out.ravel())
        for f in range(-4, (149 if S.name in ("toast", "cups") else 76)):
            t = (f - 1) / fps
            if S.name == "soup":
                # Slosh lags the tray at the acceleration and settling beats.
                speed = 0.297 * exp(-t * 1.147) - 0.28 * exp(-(((t - 2.64) / 0.389) ** 2))
                amps = (
                    speed + 0.122 * sin(12.52 * t),
                    0.19 * cos(11.92 * t + 1.6),
                    0.107 * sin(16.15 * t),
                    0,
                    0,
                )
            else:
                dt = (f - 105) / fps
                impulse = 0 if dt < 0 else 0.626 * exp(-dt * 2.744)
                amps = (
                    0.141 * sin(13.63 * t + side) + impulse * sin(17.51 * dt),
                    0.093 * sin(9.73 * t + side * 2.76),
                    0.063 * cos(14.21 * t + side),
                    impulse * cos(19.416 * dt),
                    impulse * sin(19.416 * dt),
                )
            key(sk, f - start, value=amps[idx])


def bowl(p, scale=1, liquid=True, side=0):
    g = Mesh()
    body(g)
    cup = g.out("Celadon cup", p)
    cup.scale = (scale,) * 3
    if liquid:
        add_tea(cup, side)
    return cup
