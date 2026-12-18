"""World, separation and atmospheric perspective adapted from the 0.1 camera rig."""

from form import *


def light():
    section("01  光与机位   •   Cameras")
    sun = bpy.data.lights.new("斜阳 · day", "SUN")
    sun.color = (1, 0.83, 0.63)
    sun.energy = 5.1
    sun.angle = 0.102
    obj("Soft spring sun", sun, (-18, -12, 21), r=align((0, 0, 0), (-18, -12, 21)))
    fill = bpy.data.lights.new("反光 · water bounce", "AREA")
    fill.energy = 842
    fill.color = (0.75, 0.91, 0.89)
    fill.shape = "RECTANGLE"
    fill.size = 13
    fill.size_y = 7.4
    fill.specular_factor = 0.10
    indirect = obj("水面反光板", fill, (0, 0, 0.24), r=(pi, 0, 0))
    indirect.visible_glossy = False
    w = S.world = bpy.data.worlds.new("素绢   •   River haze")
    w.use_nodes = True
    sky()


def sky():
    # Cold overhead vs warm low haze. Separate the sky from the mist pass so the
    # world gradient and the fine cirrus remain visible behind high roofs.
    w = S.world
    nodes = w.node_tree.nodes
    link = w.node_tree.links.new

    def add(kind, x, y):
        n = nodes.new("ShaderNode" + kind)
        n.location = (x, y)
        return n

    tc = add("TexCoord", -1460, 10)
    sep = add("SeparateXYZ", -1220, 180)
    link(tc.outputs["Normal"], sep.inputs[0])
    height = add("Math", -1030, 230)
    height.operation = "MULTIPLY"
    height.inputs[1].default_value = -2.04
    link(sep.outputs[2], height.inputs[0])
    grad = add("ValToRGB", -770, 270)
    grad.color_ramp.elements[0].color = (1.88, 1.56, 1.13, 1)
    grad.color_ramp.elements[1].color = (0.42, 0.66, 0.76, 1)
    grad.color_ramp.elements.new(0.42).color = (1.08, 1.235, 1.22, 1)
    link(height.outputs[0], grad.inputs[0])
    scale = add("VectorMath", -1230, -90)
    scale.operation = "MULTIPLY"
    scale.inputs[1].default_value = (1, 1, 3.35)
    link(tc.outputs["Normal"], scale.inputs[0])
    cirrus = add("TexNoise", -1010, -115)
    cirrus.inputs["Scale"].default_value = 3.2
    cirrus.inputs["Detail"].default_value = 5.2
    cirrus.inputs["Roughness"].default_value = 0.62
    link(scale.outputs[0], cirrus.inputs["Vector"])
    wisps = add("ValToRGB", -750, -100)
    for e, x, f in zip(wisps.color_ramp.elements, [0.49, 0.72], [0, 0.72]):
        e.position = x
        e.color = (f, f, f, 1)
    link(cirrus.outputs[0], wisps.inputs[0])
    tint = add("MixRGB", -361, 36)
    tint.inputs[2].default_value = (2.13, 1.9, 1.63, 1)
    link(wisps.outputs[0], tint.inputs[0])
    link(grad.outputs[0], tint.inputs[1])
    link(tint.outputs[0], nodes["Background"].inputs[0])
    nodes["Background"].inputs[1].default_value = 0.8
    S.use_nodes = True
    nt = S.node_tree
    nt.nodes.clear()
    layer = nt.nodes.new("CompositorNodeRLayers")
    layer.location = (-740, 80)
    S.view_layers[0].use_pass_mist = True
    S.view_layers[0].use_pass_environment = True
    w.mist_settings.start = 13
    w.mist_settings.depth = 175
    w.mist_settings.falloff = "QUADRATIC"
    fog = nt.nodes.new("CompositorNodeMath")
    fog.operation = "MULTIPLY"
    fog.inputs[1].default_value = 0.936
    fog.location = (-470, 110)
    nt.links.new(layer.outputs["Mist"], fog.inputs[0])
    # With film transparency, pass Env is the unpremultiplied world contribution
    # only in empty pixels. Keep the same world radiance for glossy reflections.
    S.render.film_transparent = True
    mixnode = nt.nodes.new("CompositorNodeMixRGB")
    mixnode.location = (-110, 90)
    mist_color = nt.nodes.new("CompositorNodeMixRGB")
    mist_color.location = (-375, -105)
    mist_color.inputs[1].default_value = (0, 0, 0, 0)
    mist_color.inputs[2].default_value = (0.97, 0.96, 0.85, 1)
    nt.links.new(layer.outputs["Alpha"], mist_color.inputs[0])
    nt.links.new(fog.outputs[0], mixnode.inputs[0])
    nt.links.new(layer.outputs[0], mixnode.inputs[1])
    nt.links.new(mist_color.outputs[0], mixnode.inputs[2])
    over = nt.nodes.new("CompositorNodeMixRGB")
    over.location = (122, 90)
    over.blend_type = "ADD"
    over.inputs[0].default_value = 1
    nt.links.new(layer.outputs["Env"], over.inputs[1])
    nt.links.new(mixnode.outputs[0], over.inputs[2])
    opaque = nt.nodes.new("CompositorNodeSetAlpha")
    opaque.mode = "REPLACE_ALPHA"
    opaque.location = (329, 90)
    nt.links.new(over.outputs[0], opaque.inputs[0])
    opaque.inputs[1].default_value = 1
    out = nt.nodes.new("CompositorNodeComposite")
    out.location = (535, 90)
    nt.links.new(opaque.outputs[0], out.inputs[0])
