from hands import *
from architecture import sign
from camera import camera
from random import uniform as U

from ceramics import bowl, ceramic
from forms import hoop, sweep, cubic
from textile import fabric

board = grain(mat("Elm", "8f5331", 0.51), 6, 0.395, (0.86, 23, 33), 0.00095)
dark_board = grain(mat("Elm · heartwood", "82452a", 0.54), 8, 0.408, (0.712, 19, 36), 0.00082)
sapwood = grain(mat("Elm · quartered", "995d36", 0.48), 6.2, 0.424, (0.74, 29, 31), 0.000976)


def highlights():
    # The reflected paper panes make the curved glaze and the liquid legible.
    paper_light = mat("Window reflection", "f5eedb")
    shader = paper_light.node_tree.nodes["Principled BSDF"]
    shader.inputs["Emission Color"].default_value = (1, 0.86, 0.685, 1)
    shader.inputs["Emission Strength"].default_value = 3.781
    p = Mesh()
    for v in range(3):
        for u in range(5):
            p.box(
                (-0.279 + 0.102 * u, 0.566, 0.156 + 0.131 * v), (0.095, 0.001, 0.121), paper_light
            )
    window = p.out("Window · reflected lattice")
    for property in ("camera", "diffuse", "transmission", "volume_scatter", "shadow"):
        setattr(window, "visible_" + property, False)
    nodes = paper_light.node_tree.nodes
    link = paper_light.node_tree.links.new
    rays = nodes.new("ShaderNodeLightPath")
    rays.location = (280, 690)
    transparent = nodes.new("ShaderNodeBsdfTransparent")
    transparent.location = (289, 311)
    combine = nodes.new("ShaderNodeMixShader")
    combine.location = (558, 234)
    nodes["Material Output"].location = (817, 217)
    link(rays.outputs["Is Glossy Ray"], combine.inputs[0])
    link(transparent.outputs[0], combine.inputs[1])
    link(shader.outputs[0], combine.inputs[2])
    link(combine.outputs[0], nodes["Material Output"].inputs[0])
    paper_light.cycles.emission_sampling = "NONE"


def matting(position, r):
    def straw(name, color, frequency, amount, scale, relief):
        return bpy.data.materials.get(name) or grain(
            mat(name, color, 0.562), frequency, amount, scale, relief
        )

    # A woven coaster. Every other weft passes across the warp.
    x, y, z = position
    g = Mesh()
    rush = straw("Straw · mat", "c89056", 214, 0.21, (0.43, 1.8, 1), 0.000147)
    shade = straw("Straw · dark", "956334", 182, 0.18, (0.42, 1.97, 2), 0.000111)
    g.lathe((x, y, z), [(r, 0), (r, 0.00072)], shade, 88)
    n = 31
    step = r / (n + 1)
    for row in range(-n, n + 1):
        a = sqrt(r * r - (row * step) ** 2) - 0.00081
        pts = [
            (
                x + t * a,
                y + row * step,
                z + 0.00123 + 0.00037 * cos(0.996 * t * a * pi / step + pi * row),
            )
            for t in np.linspace(-1, 1, 99)
        ]
        sweep(g, pts, step * 0.436, rush if row % 3 else shade, 6)
    for j in (0, 1):
        hoop(g, (x, y, z + 0.00151), r - j * 0.00281, 0.00153, rush if j else shade, 88, 8)
    g.out("Woven saucer")


def table():
    g = Mesh()
    for j in range(-6, 3 if S.name == "fruit" else 7):
        g.box(
            (0, j * 0.111 - (0.051 if S.name == "fruit" else 0), -0.024),
            (1.86, 0.1104, 0.048),
            random.choice([board, dark_board, sapwood]),
        )
    g.out("Counter", bevel=0.0012)
    g = Mesh()
    for j in range(128):
        x, y = U(-0.43, 0.43), U(-0.3, 0.209 if S.name == "fruit" else 0.46)
        g.tube(
            (x, y, 0.0001),
            (x + U(0.005, 0.085), y + U(-0.002, 0.002), 0.0001),
            U(0.00008, 0.00037),
            random.choice([timber, oak]),
            0.00005,
            n=4,
        )
    g.out("Knife marks")
    for j in range(-5, 6):
        g = Mesh()
        g.box((j * 0.24, 0.75, 0.23), (0.24, 0.02, 1.8), bark if j % 3 else timber)
        g.box((j * 0.24, 0.71, 0.26), (0.17, 0.025, 0.68), paper)
        for k in range(-2, 3):
            g.box((j * 0.24 + k * 0.036, 0.69, 0.26), (0.006, 0.012, 0.71), wood)
        for side in (-1, 1):
            for z in (0.091, 0.368):
                a = j * 0.24 + 0.052 * side
                g.box((a, 0.681, z), (0.063, 0.008, 0.005), wood)
                g.box(
                    (a - 0.03 * side, 0.681, z + (-0.026 if z < 0.3 else 0.026)),
                    (0.005, 0.009, 0.051),
                    wood,
                )
            g.box((j * 0.24 + 0.092 * side, 0.68, 0.26), (0.011, 0.018, 0.812), timber)
        for z in (0.02, 0.07, 0.42, 0.48):
            g.box((j * 0.24, 0.68, z), (0.18, 0.016, 0.008), wood)
        g.out("Screen")
    highlights()
    light = bpy.data.lights.new("Window", "AREA")
    light.energy = 4.8
    light.shape = "DISK"
    light.size = 0.58
    light.color = (1, 0.86, 0.71)
    obj("Window", light, (-0.32, 0.25, 0.68), r=(-0.43, -0.45, 0))
    S.world.node_tree.nodes["Background"].inputs[1].default_value = 0.48


def cash():
    g = Mesh()
    bronze = grain(mat("Cast cash", "986535", 0.428, 0.763), 424, 0.23, bump=0.00019)
    rim = grain(mat("Cast rim", "d39e49", 0.317, 0.79), 674, 0.16, bump=0.000136)
    dark = grain(mat("Patina", "555538", 0.55, 0.61), 391, 0.32, bump=0.000128)
    # Patchy verdigris is concentrated in the cast recesses.
    for matl in (bronze, dark):
        ramp = next(n for n in matl.node_tree.nodes if n.type == "VALTORGB")
        ramp.color_ramp.elements[0].position = 0.427
        ramp.color_ramp.elements.new(0.324).color = (0.092, 0.131, 0.078, 1)
    raised = grain(mat("Burnished legend", "f3be61", 0.29, 0.74), 220, 0.16, bump=0.00006)

    # Continuous annulus. Square inner ring remains open on both faces.
    def row(r, z, square=False):
        pts = []
        for j in range(96):
            t = j * tau / 96
            a = r / (max(abs(cos(t)), abs(sin(t))) if square else 1)
            pts.append(mm((a * cos(t), a * sin(t), z)))
        return pts

    profile = [
        (3.1, -1, True),
        (4, -1, True),
        (4, -0.73, True),
        (13.54, -0.73),
        (13.54, -1),
        (14.8, -1),
        (15, -0.78),
        (15, 0.78),
        (14.8, 1),
        (13.54, 1),
        (13.54, 0.782),
        (13.37, 0.732),
        (13.18, 0.719),
        (12.978, 0.73),
        (4.411, 0.73, True),
        (4.1, 0.732, True),
        (4, 0.79, True),
        (4, 1, True),
        (3.1, 1, True),
        (3.1, -1, True),
    ]
    for a, b in zip(profile, profile[1:]):
        matl = (
            dark
            if a[0] in (13.37, 13.18, 4.411, 4.1)
            else bronze
            if a[0] in (12.978, 15) or a[1] < 0
            else rim
        )
        g.rings([row(*a), row(*b)], matl, False, False)
    o = g.out("Cash")
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(o.data)
    bm.free()
    mod = o.modifiers.new("Wear · rim", "BEVEL")
    mod.width = 0.000042
    mod.segments = 3
    for label, x, y in [
        ("宋", 0, 0.00865),
        ("元", 0, -0.00865),
        ("通", 0.00865, 0),
        ("寶", -0.00865, 0),
    ]:
        letter = sign(o, label, (x, y, 0.00073), 0.00755)
        letter.rotation_euler = (0, 0, 0)
        letter.scale.z = 0.038
        bevel = letter.modifiers.new("Rounded legend", "BEVEL")
        bevel.width = 0.000018
        bevel.segments = 2
        letter.data.materials[0] = raised
    return o


def settle(cash, receiver, release, landing, height):
    """Match velocity during free flight and the exact palm motion after impact.

    Blender's automatic tangents round off the collision. At the contact key the
    incoming derivative is ballistic, while the outgoing derivative belongs to
    the receiving hand. Store both so even shutter samples are hand-supported.
    """
    hand = receiver.animation_data.action.fcurves
    for fc in cash.animation_data.action.fcurves:
        vertical = fc.data_path == "location" and fc.array_index == 2
        points = list(fc.keyframe_points)
        if vertical:
            for a, b in zip(points, points[1:]):
                if a.co.x < release - 0.0001 or b.co.x > landing:
                    continue
                dt = (b.co.x - a.co.x) / 3
                for p, side in [(a, +1), (b, -1)]:
                    slope = -9.81 * (p.co.x - release) / (fps * fps)
                    h = p.co + V((dt, dt * slope)) * side
                    if side > 0:
                        p.handle_right_type = "FREE"
                        p.handle_right = h
                    else:
                        p.handle_left_type = "FREE"
                        p.handle_left = h
        reference = hand.find(fc.data_path, index=fc.array_index)
        dy = V((0, height if vertical else 0))
        for p in points:
            if p.co.x < landing:
                continue
            q = reference.keyframe_points[round(p.co.x) - 1]
            assert abs(p.co.x - q.co.x) < 0.0001
            if p.co.x > landing:
                p.handle_left_type = "FREE"
                p.handle_left = q.handle_left + dy
            p.handle_right_type = "FREE"
            p.handle_right = q.handle_right + dy
        fc.update()


def coin():
    S.frame_end = 72
    table()
    for x, y, size in [(-0.118, 0.128, 0.83), (0.113, 0.181, 1.1)]:
        matting((x, y, 0.00013), 0.071 * size)
        bowl((x, y, 0.00294), size)
    g = Mesh()
    for j in range(11):
        g.lathe((0.127, -0.093, 0.0022 * j), [(0.014, 0), (0.014, 0.0019)], gilt, 48)
    g.out("Change")
    give = obj("Giver")
    take = obj("Receiver")
    c = cash()
    seat = 0.00095
    z0, z1 = 0.144, 0.096 + seat
    leave_frame = 43 - fps * sqrt(2 * (z0 - z1) / 9.81)
    give["release_frame"] = leave_frame
    pinch(give)
    receive(take)
    for f in range(1, 73):
        extend = ease((f - 1) / 36)
        retract = ease((f - 47) / 26)
        reach = ease((f - 5) / 29)
        leave = ease((f - 51) / 22)
        slot = V(
            (
                -0.104 * (1 - extend) - 0.119 * retract,
                0.012 * (1 - extend) + 0.04 * retract,
                0.171
                - 0.027 * extend
                + 0.015 * ease((f - leave_frame) / (47 - leave_frame))
                + 0.027 * retract,
            )
        )
        palmpos = V(
            (
                0.134 * (1 - reach) + 0.075 * leave,
                -0.021 * (1 - reach) - 0.017 * leave,
                0.077
                + 0.019 * reach
                - 0.014 * leave
                - (0.0032 * exp(-(f - 43) / 5) * sin((f - 43) * 0.83) if f > 43 else 0),
            )
        )
        angle = (0.17 * (1 - extend), -0.11 * (1 - extend), -0.23 * (1 - extend) + 0.1 * retract)
        # Rotate around the normal of the round coin, leaving the legend upright.
        hand_rot = Euler(angle).to_matrix() @ Matrix.Rotation(-0.59, 3, "Z")
        key(give, f, location=slot, rotation_euler=hand_rot.to_euler())
        key(take, f, location=palmpos, rotation_euler=(0, 0, -0.1 * leave))
        # Free flight starts once both pads begin opening. Impact is cushioned by the palm.
        if f <= 40:
            pos, rot = slot, angle
        elif f < 43:
            dt = (f - leave_frame) / fps
            pos = V((0, 0, z0 - 4.905 * dt * dt))
            tilt = sin(pi * (f - leave_frame) / (43 - leave_frame))
            rot = (0.036 * tilt, 0.028 * tilt, 0)
        else:
            pos, rot = palmpos + V((0, 0, seat)), (0, 0, -0.1 * leave)
        key(c, f, location=pos, rotation_euler=rot)
    key(give, leave_frame, location=(0, 0, z0), rotation_euler=(0, 0, -0.59))
    key(c, leave_frame, location=(0, 0, z0), rotation_euler=(0, 0, 0))
    settle(c, take, leave_frame, 43, seat)
    for f, name in [(1, "Offer"), (19, "Align"), (41, "Open"), (43, "Land"), (49, "Withdraw")]:
        S.timeline_markers.new(name, frame=f)
    camera(
        [
            (1, -0.056, -0.326, 0.409, -0.044, 0, 0.115),
            (35, -0.012, -0.274, 0.373, 0, 0, 0.115),
            (72, 0.056, -0.29, 0.368, 0.046, 0, 0.095),
        ],
        46,
        c,
        10,
        "Payment",
    )
