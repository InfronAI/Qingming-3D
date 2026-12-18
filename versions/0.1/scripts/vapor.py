"""Soft, animated ribbons of steam with independent curl and falloff."""

from core import *


def vapour(p, height=0.2, parent=None, side=0):
    # Thin turbulent sheets with feathered edge opacity; move through 3D noise.
    S.cycles.transparent_max_bounces = 16
    lifting = S.name == "steam"
    offset = 72 if S.name == "cups" else 0
    length = 144 if side else S.frame_end
    m = mat("Steam · rising filaments" + (str(side) if side else ""), "fff9f3")
    m.surface_render_method = "BLENDED"
    n = m.node_tree.nodes
    l = m.node_tree.links.new

    def add(k, x, y):
        a = n.new("ShaderNode" + k)
        a.location = (x, y)
        return a

    coord = add("TexCoord", -1440, 300)
    noise = add("TexNoise", -960, 500)
    shift = add("Mapping", -1180, 460)
    l(coord.outputs["Generated"], shift.inputs[0])
    l(shift.outputs[0], noise.inputs[0])
    for f in (1, length):
        shift.inputs["Location"].default_value = (0, 0.0061 * f, -0.019 * f)
        shift.inputs["Location"].keyframe_insert("default_value", frame=f - offset)
    noise.noise_dimensions = "4D"
    info = add("ObjectInfo", -1450, 719)
    phase = add("Math", -1190, 721)
    phase.operation = "MULTIPLY"
    phase.inputs[1].default_value = 10.473
    l(info.outputs["Random"], phase.inputs[0])
    l(phase.outputs[0], noise.inputs["W"])
    noise.inputs["Scale"].default_value = 4.75
    noise.inputs["Detail"].default_value = 3.05
    noise.inputs["Roughness"].default_value = 0.489
    noise.inputs["Distortion"].default_value = 0.625
    shift.inputs["Scale"].default_value = (1.103, 0.286, 0.774)
    ramp = add("ValToRGB", -720, 460)
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[1].position = 0.69
    l(noise.outputs[0], ramp.inputs[0])
    # A smooth envelope in local UV space follows both curved sides exactly.
    split = add("SeparateXYZ", -930, 140)
    l(coord.outputs["UV"], split.inputs[0])

    def sine_edge(output, y):
        wave = add("Math", -750, y)
        wave.operation = "MULTIPLY"
        l(output, wave.inputs[0])
        wave.inputs[1].default_value = pi
        sn = add("Math", -550, y)
        sn.operation = "SINE"
        sn.use_clamp = True
        l(wave.outputs[0], sn.inputs[0])
        return sn.outputs[0]

    u = sine_edge(split.outputs[0], 40)
    v = sine_edge(split.outputs[1], -170)
    width = add("Math", -340, 50)
    width.operation = "MULTIPLY"
    l(u, width.inputs[0])
    l(u, width.inputs[1])
    envelope = add("Math", -150, 30)
    envelope.operation = "MULTIPLY"
    l(width.outputs[0], envelope.inputs[0])
    l(v, envelope.inputs[1])
    remap = add("Math", 50, 80)
    remap.operation = "MULTIPLY"
    l(envelope.outputs[0], remap.inputs[0])
    if lifting:
        for f, opacity in [(1, 0.052), (7, 0.198), (14, 0.236), (28, 0.196), (48, 0.154)]:
            remap.inputs[1].default_value = opacity
            remap.inputs[1].keyframe_insert("default_value", frame=f)
    else:
        remap.inputs[1].default_value = 0.098 if side else 0.128
    scale = add("Math", -390, 350)
    scale.operation = "MULTIPLY"
    l(remap.outputs[0], scale.inputs[0])
    l(ramp.outputs[0], scale.inputs[1])
    mx = add("MixShader", 70, 400)
    trans = add("BsdfTransparent", -178, 410)
    emission = add("Emission", -178, 274)
    emission.inputs[0].default_value = (1, 0.963, 0.87, 1)
    emission.inputs[1].default_value = 1.782 if lifting else 1.725
    l(scale.outputs[0], mx.inputs[0])
    l(trans.outputs[0], mx.inputs[1])
    l(emission.outputs[0], mx.inputs[2])
    l(mx.outputs[0], n["Material Output"].inputs[0])
    for fc in m.node_tree.animation_data.action.fcurves:
        if "Location" in fc.data_path or "Mapping" in fc.data_path:
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"
    count = 4 if side else 6
    segments = 42
    for j in range(count):
        g = Mesh()
        h = height * (0.821 + 0.227 * sin(3.761 * j + 0.25))
        col = (j - (count - 1) / 2) * 0.018 * (1.56 if lifting else 0.85)

        def edge(t, k):
            width = (0.044 + 0.083 * (j % 2) + t * 0.218) * (1 + 0.169 * sin(7.5 * t + j))
            return (
                h * (0.047 * sin(3.97 * t + j * 1.42) + 0.118 * t * t + k * width),
                0.0044 * sin(4.3 * t + j) + 0.013 * t * cos(j * 2 + 1.55 * t),
                t * h,
            )

        g.part(
            [edge(i / segments, k) for i in range(segments + 1) for k in (-1, 1)],
            [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(segments)],
            m,
            True,
        )
        o = g.out("Vapour", (p[0] + col, p[1] + 0.017 * sin(j * 2.1), p[2]), parent)
        uv = o.data.uv_layers.new(name="Feathered edge")
        for i, face in enumerate(o.data.polygons):
            for loop, xy in zip(
                face.loop_indices,
                [
                    (0, i / segments),
                    (1, i / segments),
                    (1, (i + 1) / segments),
                    (0, (i + 1) / segments),
                ],
            ):
                uv.data[loop].uv = xy
        o.visible_shadow = False
        o.visible_glossy = False
        o.visible_diffuse = False
        o.visible_transmission = False
        o.shape_key_add(name="Rest")
        for q in range(2):
            sk = o.shape_key_add(name="Advection " + str(q), from_mix=False)
            sk.slider_min = -1
            for k, vtx in enumerate(sk.data):
                t = (k // 2) / segments
                phase = 10 * t + 0.31 * sin(t * 8.16 + j) + 1.97 * j + pi * q / 2
                vtx.co.x += (
                    h
                    * t**0.62
                    * (0.117 * sin(phase) + (2 * (k % 2) - 1) * 0.052 * cos(phase * 0.817))
                )
                vtx.co.y += h * 0.04 * t * cos(phase)
            for f in range(-3, length + 6, 3):
                key(
                    sk,
                    f - offset,
                    value=0.89 * cos((0.125 + 0.01 * j) * f + q * pi / 2 + side * 1.7),
                )
        for f in range(-4, length + 5, 4):
            key(
                o,
                f - offset,
                rotation_euler=(0, 0.161 * sin(f * 0.089 + j + side), 0.3 * cos(f * 0.032 + j)),
            )
