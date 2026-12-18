"""Open river surface with travelling waves. All animation is saved inside the shot."""

import numpy as np
from palette import *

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
        ((0.018, 0.069, 0.067, 1), (0.083, 0.177, 0.134, 1)),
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
            t = f / fps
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


def waves():
    # Deliberately open in X. A wrapped cross-section would lay an extra reflecting
    # sheet over each row, making wide horizontal bands at grazing angles.
    creek = S.name == "creek"
    width = 7.2 if creek else 15.4
    nx = 73 if creek else 155
    ny = 425 if creek else 576
    x, y = np.meshgrid(
        np.linspace(-width, width, nx), np.linspace(-27 if creek else -44, 57 if creek else 71, ny)
    )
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
                key(sk, f, value=cos(rate * f / fps - j * pi / 2))
    return o


def trailing_ripples(boats):
    """Move a train of low crests outwards from each hull, on the river mesh itself.

    Derive positions from the animated boats. A common surface keeps the normals,
    the shadow and the reflected buildings continuous through the bow wave.
    """
    water = S.objects["Current"]
    verts = water.data.vertices
    basis = np.empty((len(verts), 3), np.float32)
    verts.foreach_get("co", basis.ravel())
    step = 9
    for f in range(-step, S.frame_end + 2 * step, step):
        S.frame_set(f)
        coords = basis.copy()
        for boat in boats:
            angle = boat.rotation_euler.z
            scale = boat.scale.x
            dx = (basis[:, 0] - boat.location.x) / scale
            dy = (basis[:, 1] - boat.location.y) / scale
            cross = np.abs(dx * cos(angle) + dy * sin(angle))
            along = 5.67 + dx * sin(angle) - dy * cos(angle)
            distance = np.maximum(0, along)
            # The displaced water curves around the bow, then separates from the planking.
            d = cross - (0.29 + 1.016 * (1 - np.exp(-0.91 * distance)) + 0.104 * distance)
            d += 0.063 * np.sin(along * 1.67 + 0.3 * f / fps) + 0.02 * np.sin(cross * 5.41 + along)
            envelope = np.clip(along / 1.1, 0, 1) * np.clip((17.0 - along) / 7.1, 0, 1)
            envelope *= np.exp(-0.12 * distance)
            wave = np.cos(7.81 * d) * np.exp(-(((d - 0.21) / 0.713) ** 2))
            # A lighter second train spreads from the stern.
            aft = np.maximum(0, along - 10.93)
            wake = cross - 0.24 - 0.37 * aft + 0.05 * np.sin(3.51 * along + f / fps)
            stern = (
                np.minimum(aft, 1) * np.exp(-0.23 * aft - 2.68 * wake * wake) * np.cos(wake * 7.73)
            )
            coords[:, 2] += scale * (0.031 * envelope * wave + 0.0146 * stern)
        sk = water.shape_key_add(name=f"Wake {f:03}", from_mix=False)
        sk.data.foreach_set("co", coords.ravel())
        for at, amount in [(f - step, 0), (f, 1), (f + step, 0)]:
            key(sk, at, value=amount)
    # Cross-fade consecutive samples linearly without holding the peaks.
    for fc in water.data.shape_keys.animation_data.action.fcurves:
        if "Wake " in fc.data_path:
            for pt in fc.keyframe_points:
                pt.interpolation = "LINEAR"
    S.frame_set(1)
