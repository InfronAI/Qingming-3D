"""Banks and the first pass over the water surface."""

from paint import *


def shoreline():
    section("20  河湾与土岸   •   Banks")
    for s in (-1, 1):
        g = Mesh()
        bankline = points(-120.0, 120.0, 1200)
        profiles = []
        for y in bankline:
            cols = levee(y, s)
            profiles.append([(xx * s, y, z) for xx, z in cols])
        for i, m in enumerate([MOSS, STONE[2], GROUND, GROUND, GROUND, GROUND, GROUND]):
            g.shell([row[i : i + 2] for row in profiles], m, smooth=True, reverse=s < 0)
        g.out(("东" if s > 0 else "西") + " · 河堤")
    section("21  水面   •   Current")
    if ROUGH:
        g = Mesh()
        g.box((0, 0, -0.21), (64, 236, 0.42), mat("Water test", "547772", 0.17))
        g.out("汴河")
    else:
        return water()


HARMONICS = (
    (0.94, 2.36, 0.013, 2.76),
    (-1.59, 3.81, 0.009, 3.69),
    (-3.55, -1.08, 0.0062, 3.02),
    (2.61, 6.18, 0.0057, 4.62),
)


def surface_material():
    m = mat("Bian water", "3e6d65", 0.185)
    n = m.node_tree.nodes
    link = m.node_tree.links.new
    bs = n["Principled BSDF"]
    bs.inputs["IOR"].default_value = 1.337
    bs.inputs["Coat Weight"].default_value = 0.36
    bs.inputs["Coat Roughness"].default_value = 0.116
    bs.inputs["Coat IOR"].default_value = 1.337

    def add(kind, x, y):
        node = n.new("ShaderNode" + kind)
        node.location = (x, y)
        return node

    coords = add("TexCoord", -1580, 180)
    cloud = add("TexNoise", -1210, 510)
    link(coords.outputs["Object"], cloud.inputs[0])
    cloud.inputs["Scale"].default_value = 0.19
    cloud.inputs["Detail"].default_value = 2.75
    color = add("ValToRGB", -640, 550)
    for elt, v, tone in zip(
        color.color_ramp.elements,
        (0.24, 0.76),
        ((0.027, 0.062, 0.054, 1), (0.090, 0.154, 0.135, 1)),
    ):
        elt.position = v
        elt.color = tone
    link(cloud.outputs[0], color.inputs[0])
    link(color.outputs[0], bs.inputs[0])
    normal = None
    for i, (sx, sy, speed, width) in enumerate(
        ((1.36, 3.15, 0.17, 0.042), (5.2, 9.5, 0.087, 0.0067))
    ):
        y = -380 * i
        drift = add("Mapping", -1230, y)
        link(coords.outputs["Object"], drift.inputs[0])
        drift.inputs["Scale"].default_value = (sx, sy, 1)
        for f in (0, S.frame_end + 1):
            t = (f - 1) / FPS
            drift.inputs["Location"].default_value = (
                t * (0.027 - i * 0.071) * sx,
                t * speed * sy,
                t * 0.14,
            )
            drift.inputs["Location"].keyframe_insert("default_value", frame=f)
        noise = add("TexNoise", -920, y)
        noise.inputs["Scale"].default_value = 1
        noise.inputs["Detail"].default_value = 2.25
        noise.inputs["Roughness"].default_value = 0.47
        link(drift.outputs[0], noise.inputs[0])
        bump = add("Bump", -660 + 220 * i, y)
        bump.inputs["Distance"].default_value = width
        bump.inputs["Strength"].default_value = 0.47
        link(noise.outputs[0], bump.inputs["Height"])
        if normal:
            link(normal, bump.inputs["Normal"])
        normal = bump.outputs[0]
    link(normal, bs.inputs["Normal"])
    for fc in m.node_tree.animation_data.action.fcurves:
        for point in fc.keyframe_points:
            point.interpolation = "LINEAR"
    return m


def water():
    # Deliberately open in X. A wrapped cross-section would lay an extra reflecting
    # sheet over each row, making wide horizontal bands at grazing angles.
    # Open mesh over the full shot. Bases follow the harmonic construction in 0.1.
    # Finer than the background mesh along the bow, oars and stern tracks.
    ux = np.r_[
        np.linspace(-29, -9.6, 52)[:-1], np.linspace(-9.6, 13.8, 271), np.linspace(13.8, 29, 42)[1:]
    ]
    vy = np.r_[
        np.linspace(-100, -57, 111)[:-1], np.linspace(-57, 37, 996), np.linspace(37, 112, 192)[1:]
    ]
    nx, ny = len(ux), len(vy)
    x, y = np.meshgrid(ux, vy)
    z = 0.0017 * np.sin(4.81 * x - 5.92 * y + np.cos(1.98 * y))
    points = np.stack((x, y, z), axis=-1).reshape(-1, 3).astype(np.float32)
    g = Mesh()
    g.part(
        points.tolist(),
        [(i, i + 1, i + nx + 1, i + nx) for i in range(nx * (ny - 1)) if i % nx != nx - 1],
        surface_material(),
        True,
    )
    o = g.out("Current")
    o["grid"] = [nx, ny]
    o.shape_key_add(name="Still")
    # Quadrature pairs preserve volume and travel continuously across the river.
    for i, (kx, ky, amp, rate) in enumerate(HARMONICS):
        phi = (
            kx * x
            + ky * y
            + 1.21 * np.sin(0.47 * x + 0.604 * y + i * 2.04)
            + 0.52 * np.sin(1.48 * y - 0.49 * x)
        )
        env = amp * (0.8 + 0.2 * np.sin(0.92 * x - 0.53 * y + i))
        for j, field in enumerate((np.sin(phi), np.cos(phi))):
            sk = o.shape_key_add(name=f"Wave {i + 1} {'AB'[j]}", from_mix=False)
            sk.slider_min = -1
            xyz = points.copy()
            xyz[:, 2] += (field * env).ravel()
            sk.data.foreach_set("co", xyz.ravel())
            for f in range(-4, S.frame_end + 6, 2):
                key(sk, f, value=cos(rate * (f - 1) / FPS + j * pi / 2))
    return o
