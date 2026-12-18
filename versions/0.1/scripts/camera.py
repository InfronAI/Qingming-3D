from core import *


def camera(path, lens=23, focus=None, stop=4, name="River"):
    data = bpy.data.cameras.new(name)
    data.lens = lens
    data.clip_start = 0.012
    data.clip_end = 800
    cam = obj(name, data)
    S.camera = cam
    if focus:
        data.dof.use_dof = True
        data.dof.focus_object = focus
        data.dof.aperture_fstop = stop
    for f, *v in path:
        rot = (V(v[3:]) - V(v[:3])).to_track_quat("-Z", "Y").to_euler()
        if f != path[0][0]:
            rot.make_compatible(cam.rotation_euler)
        key(cam, f, location=v[:3], rotation_euler=rot)
    for curve in cam.animation_data.action.fcurves:
        pts = curve.keyframe_points
        for i, pt in enumerate(pts):
            a, b = pts[max(0, i - 1)].co.copy(), pts[min(len(pts) - 1, i + 1)].co.copy()
            slope = (b.y - a.y) / (b.x - a.x) if i < len(pts) - 1 else 0
            pt.handle_left_type = pt.handle_right_type = "FREE"
            pt.handle_left = pt.co - V((1, slope)) * (pt.co.x - a.x) / 3
            pt.handle_right = pt.co + V((1, slope)) * (b.x - pt.co.x) / 3
    return cam


def light():
    sun = bpy.data.lights.new("Morning", "SUN")
    sun.energy = 5.2
    sun.angle = 0.085
    sun.color = (1, 0.81, 0.57)
    obj("Morning", sun, (0, 0, 30), r=(0.38, -0.8, -0.35))
    w = S.world = bpy.data.worlds.new("Haze")
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.67, 0.79, 0.92, 1)
    bg.inputs[1].default_value = 0.85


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
    grad.color_ramp.elements[0].color = (2.18, 1.7, 1.09, 1)
    grad.color_ramp.elements[1].color = (0.32, 0.635, 0.891, 1)
    grad.color_ramp.elements.new(0.42).color = (1.04, 1.295, 1.38, 1)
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
    w.mist_settings.start = 4
    w.mist_settings.depth = 148
    w.mist_settings.falloff = "QUADRATIC"
    fog = nt.nodes.new("CompositorNodeMath")
    fog.operation = "MULTIPLY"
    fog.inputs[1].default_value = 0.885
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
    mist_color.inputs[2].default_value = (1.03, 1.14, 1.13, 1)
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
