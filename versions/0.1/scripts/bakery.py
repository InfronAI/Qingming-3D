"""Hand-rolled dough, a floured pastry board, and baked ballistic flour particles."""

from macro import *
from costume import cord
from mathutils.bvhtree import BVHTree

flour_dust = grain(mat("Fine flour", "fff5d8", 0.911), 694, 0.112, bump=0.000081)
wheat = grain(mat("Wheat · kneaded", "ebc893", 0.647), 211, 0.121, bump=0.000513)
pinwood = grain(mat("Beech pin", "ddae6d", 0.495), 14, 0.215, (21, 20, 1), 0.000213)
boardwood = grain(mat("Pastry board", "bf854a", 0.59), 4, 0.309, (1.7, 41, 18), 0.000733)
tone = grain(mat("Fresh noodles", "f7dcaa", 0.72), 185, 0.083, bump=0.000246)
base = 0.018


def dough():
    g = Mesh()
    n = 128

    def point(u, a):
        # Two thumb indentations and slight drag from the last fold.
        r = sin(u) * (1 + 0.036 * sin(3 * a + 0.17) + 0.019 * sin(7 * a) + 0.009 * cos(13 * a))
        x = r * cos(a) * 0.127
        y = r * sin(a) * 0.096
        z = 0.030 + 0.047 * cos(u)
        press = 0.0052 * exp(-(((x + 0.042) / 0.033) ** 2) - ((y - 0.019) / 0.027) ** 2)
        press += 0.0031 * exp(
            -(((x + 0.051) / 0.063) ** 2) - ((y - 0.003 - 0.36 * x) / 0.0076) ** 2
        )
        press += 0.0026 * exp(-(((x - 0.041) / 0.037) ** 2) - ((y - 0.018 + 0.25 * x) / 0.009) ** 2)
        press += 0.0022 * exp(-(((x - 0.08) / 0.027) ** 2) - ((y - 0.006 + 0.34 * x) / 0.025) ** 2)
        z -= (
            press
            + 0.00116 * sin(56 * x - 24 * y)
            + 0.00139 * cos(46 * y + 48 * x)
            + 0.000351 * sin(311 * x) * sin(186 * y)
        )
        return (x - 0.013, y - 0.001, base + max(0, z))

    g.rings(
        [[point(2.467 * (1 - i / 66) + 0.00026, a * tau / n) for a in range(n)] for i in range(67)],
        wheat,
    )
    return g.out("Kneaded dough")


def worktop():
    g = Mesh()
    g.box((0, 0, 0.009), (0.631, 0.442, 0.018), boardwood)
    board = g.out("Pastry board", bevel=0.0034)
    g = Mesh()
    for s in (-1, 1):
        for j in range(2):
            g.box((s * (0.295 + j * 0.004), 0, base + 0.00001), (0.0013, 0.426, 0.0001), timber)
    g.out("Pastry board · inlay")
    g = Mesh()
    profile = [
        (0.003, -0.244),
        (0.009, -0.242),
        (0.011, -0.236),
        (0.0105, -0.198),
        (0.0098, -0.186),
        (0.012, -0.178),
        (0.018, -0.176),
        (0.022, -0.174),
        (0.0234, -0.171),
        (0.0245, -0.154),
        (0.025, 0),
    ]
    g.lathe((0, 0, 0), profile + [(r, -z) for r, z in reversed(profile[:-1])], pinwood, 64)
    for s in (-1, 1):
        for z in (0.15, 0.154):
            hoop(g, (0, 0, s * z), 0.02453, 0.000417, timber, 64, 6)
        for j in range(4):
            hoop(g, (0, 0, s * (0.193 + 0.00267 * j)), 0.01062, 0.000994, cord, 32, 6)
    pin = g.out("Rolling pin", (-0.039, 0.148, base + 0.025), r=(0, pi / 2, 0.099))
    cup = bowl((0.194, -0.013, base), 0.908, False)
    g = Mesh()
    g.rings(
        [
            [
                (
                    0.066 * t * cos(a),
                    0.066 * t * sin(a),
                    0.0567
                    + 0.036 * (1 - t * t) ** 1.227
                    + 0.0016 * t * sin(a * 6 + 4 * t)
                    + 0.0007 * sin(t * 26 + 2.6 * a) * t
                    - 0.006 * exp(-(((t - 0.46) / 0.176) ** 2) - ((a - 3.6) / 0.55) ** 2),
                )
                for a in (i * tau / 64 for i in range(64))
            ]
            for t in (1 - j / 27.05 for j in range(28))
        ],
        flour_dust,
    )
    mound = g.out("Flour bowl · heap", (0.194, -0.013, base))
    return [board, pin, cup, mound]


def noodles(rng):
    g = Mesh()
    for i in range(17):
        y = -0.197 + (i % 12) * 0.00499
        x = rng.uniform(-0.214, -0.125)
        length = rng.uniform(0.237, 0.349)
        pts = []
        for k in range(103):
            t = k / 102
            end = ease((t - 0.789) / 0.22)
            wave = (
                0.0083 * sin(t * 14 + 0.147 * i)
                + 0.00423 * cos(t * 25 - 0.13 * i)
                + 0.0014 * sin(t * 42 + 0.31 * i)
            )
            pts.append(
                (
                    x + t * length,
                    y + wave + 0.0193 * end * sin(i * 1.61),
                    base
                    + 0.002213
                    + (0.0045 if i >= 12 else 0)
                    + 0.00058 * sin(t * 63 + i)
                    + 0.0012 * sin(27 * t + i) ** 4,
                )
            )
        sweep(g, pts, [0.00195 * (1 + 0.076 * sin(k * 0.73 + i)) for k in range(len(pts))], tone, 8)
    return g.out("Fresh-cut noodles")


def surface(objects):
    tree = []
    for o in objects:
        m = o.matrix_local.copy()
        tree.append(
            BVHTree.FromPolygons(
                [m @ v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]
            )
        )

    def at(x, y):
        z = 0
        obj = -1
        for i, bvh in enumerate(tree):
            pt, normal, _, _ = bvh.ray_cast(V((x, y, 0.416)), V((0, 0, -1)))
            if pt is not None and pt.z > z:
                z = pt.z
                obj = i
        return z, obj

    return at


def powder(rng, at):
    """A previously used board. Place dust at the actual height of the wood and noodles."""
    g = Mesh()
    for j in range(2801):
        a = rng.uniform(0, tau)
        w = 0.152 + rng.gauss(0, 0.043)
        x = 1.291 * w * cos(a) - 0.031
        y = 0.766 * w * sin(a) - 0.014
        if abs(x) > 0.279 or abs(y) > 0.212:
            continue
        z, which = at(x, y)
        if which in (2, 3):
            continue
        width = rng.uniform(0.000157, 0.000941)
        g.ball((x, y, z + 0.00008), (width, width * 0.778, width * 0.134), flour_dust, 6, 3)
    g.out("Flour · board residue")


def shake(f):
    u = (f - 1) / 47
    a = flour_release(f)
    p = V(
        (
            -0.112 + 0.206 * ease(u * 1.179) + 0.003 * sin(f * 0.674),
            0.027 * sin(f * 0.206 + 0.7),
            0.22 + 0.006 * sin(f * 0.423) + 0.011 * cos(f * 0.857) + 0.015 * ease((f - 39) / 9),
        )
    )
    rotation = Euler(
        (0.483 + 0.091 * a, 0.123 - 0.053 * cos(f * 0.857), 0.191 * sin(f * 0.151) + 0.061)
    )
    return p, rotation


def sprinkle():
    table()
    # A short shutter lobe keeps fast grains and fingertips individually readable.
    shutter = S.render.motion_blur_shutter_curve
    curve = shutter.curves[0]
    curve.points[0].location = (0, 0)
    curve.points[-1].location = (1, 0)
    for a, b in [(0.305, 0), (0.382, 0.765), (0.618, 0.765), (0.695, 0)]:
        curve.points.new(a, b)
    for p in curve.points:
        p.handle_type = "VECTOR"
    shutter.update()
    deposit(wheat, True)
    deposit(boardwood, False)
    rng = random.Random(8243)
    surfaces = worktop() + [dough(), noodles(rng)]
    bpy.context.view_layer.update()
    at = surface(surfaces)
    powder(rng, at)
    hand = obj("Baker")
    pinch(hand)
    for f in range(0, 51):
        p, rotation = shake(f)
        key(hand, f, location=p, rotation_euler=rotation)
    # A dwindling pinch of flour at the point from which the grains actually leave.
    g = Mesh()
    for i in range(41):
        g.ball(
            (
                rng.uniform(-0.006, 0.005),
                rng.uniform(-0.0017, 0.0017),
                rng.uniform(-0.0023, 0.0024),
            ),
            (0.0019, 0.00162, 0.0017),
            flour_dust,
            7,
            5,
        )
    pinch_mass = g.out("Flour · pinch", (-0.00061, 0, -0.00026), hand)
    for f in range(0, 50):
        t = 1 - ease((f - 27) / 16)
        key(pinch_mass, f, scale=(t, (0.61 + 0.471 * flour_release(f)) * t, t))
    granule = Mesh()
    granule.ball((0, 0, 0), (0.001,) * 3, flour_dust, 7, 5)
    # A small cluster of fine grains fans out from each clump.
    for j in range(5):
        a = j * 2.399
        d = 0.0016 + 0.0006 * j
        granule.ball(
            (d * cos(a), d * sin(a), 0.0004 * sin(j * 2.44)),
            (0.00032, 0.00032, 0.00038),
            flour_dust,
            5,
            3,
        )
    proto = granule.out("Particle")
    frames = range(2, 42)
    choices = rng.choices(frames, weights=[flour_release(f) ** 1.23 for f in frames], k=1488)
    for i, f in enumerate(choices):
        o = obj("Grain", proto.data) if i else proto
        p, rotation = shake(f)
        start = p + rotation.to_matrix() @ V(
            (rng.uniform(-0.0051, 0.0051), rng.uniform(-0.0015, 0.0015), -0.00361)
        )
        speed = (shake(f + 0.5)[0] - shake(f - 0.5)[0]) * fps
        drift = (
            V((rng.gauss(0, 0.197), rng.gauss(0, 0.208), -rng.uniform(0.041, 0.237))) + 0.63 * speed
        )
        width = 0.263 + 0.716 * rng.random() ** 1.61
        # Air drag slows the lateral motion of small grains. Solve contact at subframes.
        drag = 2.51 / (0.5 + width)

        def ballistic(t):
            k = (1 - exp(-drag * t)) / drag
            return start + drift * k + V((0, 0, -9.81 * (t - k) / drag))

        key(o, f - 0.49, scale=(0,) * 3, location=start)
        for k in range(13):
            t = k / fps
            pt = ballistic(t)
            if pt.z <= at(pt.x, pt.y)[0] + 0.0005 * width:
                a, b = t - 1 / fps, t
                for _ in range(10):
                    mid = (a + b) / 2
                    q = ballistic(mid)
                    if q.z > at(q.x, q.y)[0] + 0.0005 * width:
                        a = mid
                    else:
                        b = mid
                pt = ballistic(b)
                z, which = at(pt.x, pt.y)
                pt.z = z + 0.000061 * width
                key(
                    o, f + fps * b, location=pt, scale=(width * 1.061, width * 0.961, width * 0.148)
                )
                o["contact"] = f + fps * b
                o["surface"] = which
                break
            key(o, f + k, location=pt, scale=(width, width, width * 1.017))
        else:
            raise ValueError("No impact")
        o["release"] = f
        for fc in o.animation_data.action.fcurves:
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"
    for f in range(7, 40, 7):
        S.timeline_markers.new("Shake", frame=f)
    focus = obj("Dough focus", None, (-0.006, 0, 0.117))
    camera(
        [(1, -0.12, -0.608, 0.436, -0.02, 0, 0.099), (48, 0.05, -0.573, 0.392, 0, 0, 0.109)],
        37.5,
        focus,
        8,
        "Dust",
    )


def deposit(m, kneaded):
    """A powder layer settles from left to right while the landing grains flatten."""
    n = m.node_tree.nodes
    link = m.node_tree.links.new
    bs = n["Principled BSDF"]

    def add(kind, x, y):
        node = n.new("ShaderNode" + kind)
        node.location = (x, y)
        return node

    def arithmetic(op, a, b, x, y):
        node = add("Math", x, y)
        node.operation = op
        for i, val in enumerate([a, b]):
            if isinstance(val, (int, float)):
                node.inputs[i].default_value = val
            else:
                link(val, node.inputs[i])
        return node.outputs[0]

    def remap(socket, a, b, c, d, x, y):
        node = add("MapRange", x, y)
        for i, val in enumerate((a, b, c, d), 1):
            node.inputs[i].default_value = val
        link(socket, node.inputs[0])
        return node.outputs[0]

    tc = add("TexCoord", -2133, 1006)
    noise = []
    for i, frequency in enumerate((19.4, 571)):
        fleck = add("TexNoise", -1717, 971 - i * 316)
        link(tc.outputs["Object"], fleck.inputs[0])
        fleck.inputs["Scale"].default_value = frequency
        fleck.inputs["Roughness"].default_value = 0.631
        fleck.inputs["Detail"].default_value = 5
        noise.append(fleck.outputs[0])
    coarse = remap(noise[0], 0.324, 0.712, 0.023, 0.86, -1381, 969)
    fine = remap(noise[1], 0.292, 0.672, 0.046, 0.47, -1381, 683)
    opacity = arithmetic("ADD", coarse, fine, -1093, 826)
    if kneaded:
        xyz = add("SeparateXYZ", -1784, 1410)
        link(tc.outputs["Object"], xyz.inputs[0])
        level = remap(xyz.outputs[2], 0.029, 0.088, 0.021, 0.93, -1346, 1247)
        cursor = add("Value", -1476, 1512)
        for f in range(2, 51, 3):
            cursor.outputs[0].default_value = shake(f - 4)[0].x - 0.062 + 0.121 * ease((f - 6) / 38)
            cursor.outputs[0].keyframe_insert("default_value", frame=f)
        lag = arithmetic("SUBTRACT", cursor.outputs[0], xyz.outputs[0], -1085, 1493)
        trail = remap(lag, -0.048, 0.039, 0.083, 0.92, -838, 1462)
        band = arithmetic("MULTIPLY", trail, level, -636, 1197)
    else:
        shape = add("VectorMath", -1662, 1314)
        shape.operation = "MULTIPLY"
        link(tc.outputs["Object"], shape.inputs[0])
        shape.inputs[1].default_value = (2.986, 3.947, 0)
        r = add("VectorMath", -1346, 1333)
        r.operation = "LENGTH"
        link(shape.outputs[0], r.inputs[0])
        sweep = add("ValToRGB", -1065, 1396)
        for u, gain in (
            (0.227, 0.2),
            (0.344, 0.68),
            (0.421, 0.851),
            (0.535, 0.357),
            (0.597, 0.528),
            (0.643, 0.206),
            (0.708, 0.291),
            (0.923, 0.0),
        ):
            sweep.color_ramp.elements.new(u).color = (gain,) * 3 + (1,)
        sweep.color_ramp.elements[-1].color = (0, 0, 0, 1)
        warp = arithmetic("MULTIPLY", noise[0], 0.108, -1503, 1112)
        offset = arithmetic("ADD", r.outputs["Value"], warp, -1263, 1170)
        link(offset, sweep.inputs[0])
        band = sweep.outputs[0]
    deposit = arithmetic("MULTIPLY", opacity, band, -514, 846)
    finish = add("MixRGB", -191, 534)
    link(bs.inputs[0].links[0].from_socket, finish.inputs[1])
    finish.inputs[2].default_value = (0.963, 0.893, 0.769, 1)
    link(deposit, finish.inputs[0])
    link(finish.outputs[0], bs.inputs[0])
    link(remap(deposit, 0, 0.99, 0.635, 0.897, -176, 702), bs.inputs["Roughness"])
