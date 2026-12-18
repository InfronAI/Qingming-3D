"""Hand-modelled pears with depressed calyx, folded leaves and a packed basket."""

from palette import *
from forms import hoop, sweep, cubic
from sculpting import spline
from mathutils.bvhtree import BVHTree
from textile import inner
import numpy as np

tones = ["c1b13d", "b1b533", "bfb43a", "b9ac44", "acac39"]
leaf_green = grain(mat("Pear · leaf", "586e34", 0.45), 101, 0.194, bump=0.000261)
rib = mat("Pear · vein", "95a959", 0.58)
stem = grain(mat("Pear · pedicel", "624327", 0.772), 97, 0.41, (12, 12, 1), 0.000306)
pores = mat("Pear · lenticels", "866330", 0.72)
dew = mat("Pear · dew", "ccdfb3", 0.071)
dew.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.84
dew.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.338
cord = grain(mat("Basket · twisted reed", "c48847", 0.586), 162, 0.17, (1, 1, 4), 0.000143)


def peel(i):
    m = grain(mat("Pear · skin " + str(i), tones[i], 0.385), 93.6, 0.164, bump=0.00018)
    n = m.node_tree.nodes
    link = m.node_tree.links.new
    bs = n["Principled BSDF"]
    bs.inputs["Coat Weight"].default_value = 0.126
    bs.inputs["Coat Roughness"].default_value = 0.298
    bs.inputs["Subsurface Weight"].default_value = 0.044
    bs.inputs["Subsurface Scale"].default_value = 0.0021
    tc = next(o for o in n if o.type == "TEX_COORD")
    pores = n.new("ShaderNodeTexVoronoi")
    pores.location = (-831, 577)
    pores.inputs["Scale"].default_value = 337
    link(tc.outputs["Object"], pores.inputs["Vector"])
    stipple = n.new("ShaderNodeValToRGB")
    stipple.location = (-589, 616)
    for e, p, k in zip(stipple.color_ramp.elements, (0.059, 0.142), (0.78, 0)):
        e.position = p
        e.color = (k, k, k, 1)
    link(pores.outputs["Distance"], stipple.inputs["Fac"])
    dots = n.new("ShaderNodeMixRGB")
    dots.location = (-213, 391)
    link(stipple.outputs[0], dots.inputs[0])
    link(bs.inputs[0].links[0].from_socket, dots.inputs[1])
    dots.inputs[2].default_value = (0.263, 0.134, 0.035, 1)
    link(dots.outputs[0], bs.inputs[0])
    return m


fruit_colors = [peel(i) for i in range(len(tones))]
sections = [
    (0.04, 0.073),
    (0.173, 0.023),
    (0.318, 0.001),
    (0.433, 0),
    (0.65, 0.082),
    (0.859, 0.268),
    (0.976, 0.512),
    (1, 0.759),
    (0.947, 1.035),
    (0.803, 1.268),
    (0.612, 1.499),
    (0.512, 1.698),
    (0.429, 1.812),
    (0.319, 1.857),
    (0.224, 1.851),
    (0.132, 1.811),
    (0.053, 1.727),
]


def leaf(g, start, a, scale, focus):
    axis = V((cos(a), sin(a), 0))
    across = V((-sin(a), cos(a), 0))
    up = V((0, 0, 1))

    def at(t, k):
        width = scale * 0.00983 * sin(t * pi) ** 0.79 * (1 - 0.166 * t)
        center = start + scale * (
            0.0463 * axis * t
            + up * (0.0181 * sin(t * pi * 0.833) + 0.0023 * t)
            + 0.00433 * across * sin(t * 4.67)
        )
        return center + width * (
            across * (k * 0.917) + up * (k * (0.472 + t * 0.41) - 0.341 * abs(k))
        )

    n = 30 if focus else 12
    g.part(
        [at(i / n, s) for i in range(n + 1) for s in (-1, -0.45, 0, 0.45, 1)],
        [(k, k + 5, k + 6, k + 1) for k in range(n * 5) if k % 5 != 4],
        leaf_green,
        True,
    )
    sweep(
        g,
        [at(i / n, 0) for i in range(n + 1)],
        [scale * (0.00049 * (1 - i / n) + 0.000074) for i in range(n + 1)],
        rib,
        6,
    )
    if focus:
        for k in (-1, 1):
            for i in range(7):
                t = 0.083 + 0.108 * i
                sweep(
                    g,
                    [at(t + 0.02 * j, k * (j / 6) ** 0.759) for j in range(7)],
                    [0.000146 - 0.000019 * j for j in range(7)],
                    rib,
                    5,
                )
        g.ball(
            at(0.566, -0.417) + V((0, 0, 0.000389)),
            (0.00181, 0.00128, 0.000824),
            dew,
            16,
            11,
            (0.76, 0, 0),
        )


def pear(p, r=0.039, seed=4, focus=False, with_leaf=True, angle=0):
    g = Mesh()
    rng = random.Random(23002 + seed)
    n = 84 if focus else 36
    phi = seed * 2.399
    high = rng.uniform(0.951, 1.055) if not focus else 1.053
    dx = rng.uniform(-0.067, 0.079)
    dy = rng.uniform(-0.049, 0.071)

    def at(w, z, t):
        lobes = 0.018 + 0.029 * ease((z - 1.427) / 0.369) + 0.015 * ease((0.41 - z) / 0.31)
        radius = w * (
            1
            + lobes * cos(5 * t + phi + 0.46 * z)
            + 0.021 * cos(2 * t + 0.89 * z)
            + 0.0085 * sin(11 * t - 1.71 * z)
        )
        root = ease((z - 0.09) / 1.47)
        return (
            V(
                (
                    radius * cos(t) + dx * root,
                    radius * sin(t) + dy * root,
                    max(0, z * high) + root * 0.0086 * cos(4 * t - phi),
                )
            )
            * r
        )

    rings = list(spline(sections, 5 if focus else 2))
    g.rings([[at(w, z, i * tau / n) for i in range(n)] for w, z in rings], fruit_colors[seed % 5])
    a = angle if focus else angle + 0.341 * sin(phi)
    base = at(0, 1.678, 0)
    twig = cubic(
        base,
        base + V((0.002, 0, 0.012)),
        base + V((0.0054 * cos(a), 0.0022, 0.015)),
        base + V((0.0088 * cos(a), 0.005 * sin(a), 0.0242 if focus else 0.0177)),
        12,
    )
    sweep(g, twig, [0.002165 - 0.00061 * i / 12 for i in range(13)], stem, 12)
    if with_leaf:
        leaf(g, twig[7], a, r / 0.042 * (1 if focus else 0.67), focus)
    if focus:
        for k in range(292):
            t = rng.uniform(-pi, pi)
            j = rng.randrange(22, len(rings) - 8)
            w, z = rings[j]
            size = rng.uniform(0.000079, 0.000283)
            g.ball(at(w, z, t), (size, size, size), pores, 7, 5)
        for j, t, w in [
            (36, -1.35, 0.00145),
            (48, -2.11, 0.00104),
            (40, -1.23, 0.000434),
            (55, -1.494, 0.000521),
            (29, -0.47, 0.000688),
            (52, -0.563, 0.00104),
        ]:
            center = at(*rings[j], t)
            g.ball(center, (w, w, w * 1.164), dew, 16, 12)
    o = g.out("Fragrant pear", p)
    o["seed"] = seed
    return o


def basket(p, r, H):
    g = Mesh()
    g.lathe((0, 0, 0), [(r * 0.781, 0), (r * 0.82, 0.006), (r * 0.87, 0.034)], cord, 72)
    g.lathe((0, 0, 0), [(r * 0.85, 0.032), (r * 0.861, 0.0355)], inner, 80)
    for i in range(48):
        t = tau * i / 48
        g.tube(
            (r * 0.82 * cos(t), r * 0.82 * sin(t), 0),
            (r * cos(t), r * sin(t), H),
            0.00204,
            wood,
            n=7,
        )
    for j in range(11):
        rows = []
        for k in (0, 0.07, 0.93, 1):
            z = H * (j + 0.961 * k) / 11
            row = []
            for i in range(192):
                a = i * tau / 192
                w = (
                    r * (0.82 + 0.18 * z / H)
                    + 0.00266 * cos(24 * a + j * pi)
                    + 0.000371 * sin(k * pi)
                )
                row.append((w * cos(a), w * sin(a), z))
            rows.append(row)
        g.rings(rows, cord if j % 3 else oak, False)
    for z in (0.007, H - 0.001):
        hoop(g, (0, 0, z), r * (1 if z > 0.012 else 0.846), 0.00486, cord, 112, 8)
    for j in range(3):
        pts = []
        for k in range(801):
            a = tau * k / 800
            phase = 0.333333 * tau * j + 59 * a
            d = r + 0.0035 * cos(phase)
            pts.append((d * cos(a), d * sin(a), H + 0.00265 + 0.0035 * sin(phase)))
        sweep(g, pts, 0.00313, cord if j != 1 else oak, 6)
    g.out("Woven basket", p)


def settle(bottom, upper):
    """Rest the fruit on the actual silhouettes of the layer below it."""
    verts, faces = [], []
    for piece in bottom:
        start = len(verts)
        faces.extend([tuple(v + start for v in f.vertices) for f in piece.data.polygons])
        verts.extend([v.co + piece.location for v in piece.data.vertices])
    tree = BVHTree.FromPolygons(verts, faces)
    for piece in upper:
        top = -1
        for v in piece.data.vertices[: 36 * 15]:
            probe = v.co + piece.location
            probe.z = 0.15
            q, _, _, _ = tree.ray_cast(probe, V((0, 0, -1)))
            if q is not None:
                top = max(top, q.z - v.co.z)
        assert top > 0
        # Edge-on-edge contacts can fall between vertex rays. Refine against
        # the full triangulation including the stems, then leave a small tolerance.
        polygons = [p.vertices[:] for p in piece.data.polygons]
        low, high = top - 0.00065, top + 0.02
        for _ in range(12):
            mid = (low + high) / 2
            piece.location.z = mid
            check = BVHTree.FromPolygons(
                [v.co + piece.location for v in piece.data.vertices], polygons
            )
            if check.overlap(tree):
                low = mid
            else:
                high = mid
        piece.location.z = high + 0.000034


def display():
    for side in (-1, 1):
        x, y = side * 0.238, -0.113
        basket((x, y, 0), 0.155, 0.091)
        lower = []
        upper = []
        start = 0.146 * side
        for j in range(9):
            a = j * tau / 8 + start
            d = 0.101 if j < 8 else 0
            location = (x + d * cos(a), y + d * sin(a), 0.03552)
            lower.append(
                pear(location, 0.0342 if j < 8 else 0.0381, 25 * side + j, False, j in (1, 3, 5), a)
            )
        for j in range(4):
            a = j * tau / 4 + start + pi / 8
            upper.append(
                pear(
                    (x + 0.0575 * cos(a), y + 0.0575 * sin(a), 0),
                    0.0372,
                    71 * side + j,
                    False,
                    j % 2 == 0,
                    a,
                )
            )
        settle(lower, upper)
