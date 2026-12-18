"""Secondary motion for the water-level camera. Keep the opening scene intact."""

from core import S, bpy, Mesh, V, Euler, fps, key, mat, pi, tau, sin, cos, ease
from surface import Surface, feelers
from mathutils.bvhtree import BVHTree
import numpy as np


def wake_field():
    # Signed distance to a curved bow wave. The wavelength broadens down the
    # wake and weakens as it travels. Both cycles use the same phase clock.
    graph = bpy.data.node_groups.new("Diverging waves", "ShaderNodeTree")
    graph.interface.new_socket(name="Bird space", in_out="INPUT", socket_type="NodeSocketVector")
    graph.interface.new_socket(name="Phase", in_out="INPUT", socket_type="NodeSocketFloat")
    graph.interface.new_socket(name="Height", in_out="OUTPUT", socket_type="NodeSocketFloat")
    nodes, connect = graph.nodes, graph.links.new

    def node(kind, x, y):
        n = nodes.new(kind)
        n.location = (x, y)
        return n

    def op(action, x, y, a, b=0):
        n = node("ShaderNodeMath", x, y)
        n.operation = action
        n.hide = True
        for i, v in enumerate((a, b)):
            if isinstance(v, (float, int)):
                n.inputs[i].default_value = v
            else:
                connect(v, n.inputs[i])
        return n.outputs[0]

    source = node("NodeGroupInput", -1780, 0)
    xyz = node("ShaderNodeSeparateXYZ", -1570, 0)
    connect(source.outputs[0], xyz.inputs[0])
    phase = source.outputs[1]
    a = op("SUBTRACT", -1370, 120, 0.232, xyz.outputs[0])
    b = op("ABSOLUTE", -1370, -105, xyz.outputs[1])
    forward = op("MAXIMUM", -1180, 120, a, 0)
    wide = op("MULTIPLY", -980, 60, forward, 0.259)
    nose = op("MULTIPLY", -980, -35, forward, 5.61)
    nose = op("MINIMUM", -790, -36, nose, 1)
    nose = op("SQRT", -610, -36, nose)
    nose = op("MULTIPLY", -420, -36, nose, 0.076)
    d = op("SUBTRACT", -790, 70, b, wide)
    d = op("SUBTRACT", -210, 70, d, nose)
    wobble = op("MULTIPLY", -780, -216, forward, 16.6)
    wobble = op("SUBTRACT", -600, -216, wobble, phase)
    wobble = op("SINE", -420, -216, wobble)
    wobble = op("MULTIPLY", -210, -216, wobble, 0.0067)
    d = op("SUBTRACT", 0, 0, d, wobble)
    width = op("MULTIPLY", -625, 212, forward, 0.057)
    width = op("ADD", -410, 212, width, 0.039)
    d = op("DIVIDE", 180, 0, d, width)
    height = op("MULTIPLY", 355, -75, d, 3.663)
    height = op("COSINE", 528, -75, height)
    falloff = op("MULTIPLY", 355, 69, d, d)
    falloff = op("MULTIPLY", 528, 69, falloff, -0.57)
    falloff = op("EXPONENT", 712, 69, falloff)
    height = op("MULTIPLY", 900, 0, height, falloff)
    bow = op("MULTIPLY", -990, 340, a, 14.3)
    bow = op("MAXIMUM", -800, 340, bow, 0)
    bow = op("MINIMUM", -610, 340, bow, 1)
    tail = op("MULTIPLY", 0, 330, forward, -1.393)
    tail = op("EXPONENT", 180, 330, tail)
    envelope = op("MULTIPLY", 370, 330, bow, tail)
    height = op("MULTIPLY", 1090, 0, height, envelope)
    sink = node("NodeGroupOutput", 1290, 0)
    connect(height, sink.inputs[0])
    return graph


def wakes(roots):
    water = S.objects["Current"].data.materials[0]
    nodes, link = water.node_tree.nodes, water.node_tree.links.new
    bs = nodes["Principled BSDF"]
    prior = bs.inputs["Normal"].links[0].from_socket
    graph = wake_field()
    combined = nodes.new("ShaderNodeMath")
    combined.location = (-598, -790)
    combined.operation = "ADD"
    for i, root in enumerate(roots):
        # The original high-angle camera uses a narrow painted crest strip.
        # This lower lens catches the moving reflection across the wave itself.
        for strip in root.children:
            if strip.name.startswith("Mallard · wake"):
                strip.hide_render = strip.hide_viewport = True
        src = nodes.new("ShaderNodeTexCoord")
        src.location = (-1176, -810 - 315 * i)
        src.object = root
        shape = nodes.new("ShaderNodeGroup")
        shape.location = (-933, -812 - 315 * i)
        shape.node_tree = graph
        shape.label = root.name
        link(src.outputs["Object"], shape.inputs[0])
        for f in (0, S.frame_end + 1):
            key(shape.inputs[1], f, default_value=f / fps * 9.15 + i * 2.667)
        link(shape.outputs[0], combined.inputs[i])
    bump = nodes.new("ShaderNodeBump")
    bump.location = (-213, -505)
    bump.label = "Waves left by the pair"
    bump.inputs["Distance"].default_value = 0.00345
    bump.inputs["Strength"].default_value = 0.77
    link(combined.outputs[0], bump.inputs["Height"])
    link(prior, bump.inputs["Normal"])
    link(bump.outputs[0], bs.inputs["Normal"])
    link(bump.outputs[0], bs.inputs["Coat Normal"])
    for curve in water.node_tree.animation_data.action.fcurves:
        for k in curve.keyframe_points:
            k.interpolation = "LINEAR"


def expression(root, crown, i):
    # The lower mandible pivots under the stationary upper bill on the two
    # different calls. It nests inside the painted seam when the mouth closes.
    call = 24 if i else 60
    g = Mesh()
    hinge = V((0.096, 0, 0.132))
    start = crown["bill_span"][0]
    rows = []
    tongue = []
    for j in range(9):
        vs = [v.co for v in crown.data.vertices[start + 28 * j : start + 28 * (j + 1)]]
        x = vs[0].x
        z = (vs[7].z + vs[21].z) * 0.5
        width = vs[0].y
        radius = (vs[7].z - vs[21].z) * 0.5
        outline = []
        palate = []
        for k in range(28):
            a = k * tau / 28
            outline.append(
                V((x, 0.924 * width * cos(a), z - radius * (0.47 - 0.501 * sin(a)))) - hinge
            )
            palate.append(
                V((x, 0.738 * width * cos(a), z + radius * (0.035 + 0.129 * sin(a)))) - hinge
            )
        rows.append(outline)
        tongue.append(palate)
    dye = mat("Mandible · " + str(i), "b1612e" if i else "cf8627", 0.409)
    g.rings(rows, dye)
    g.rings(tongue[1:-1], mat("Mandible · inside", "a3493a", 0.41))
    jaw = g.out("Lower mandible", hinge, crown)
    for beat in [call, call + 6] if i else [call]:
        for t, open_amount in [(-1.1, 0), (0.6, 1), (2.4, 0.686), (4.5, 0)]:
            key(jaw, beat + t, rotation_euler=(0, open_amount * 0.27, 0))
    jaw["call_frame"] = call
    # Feather-coloured lids close over the eye at the instant of submersion.
    # Only the two painted eyes and their catchlights are moved, never the bill.
    crown.shape_key_add(name="Bright eyes")
    blink = crown.shape_key_add(name="Blink")
    moved = 0
    for v in blink.data[crown["bill_span"][1] :]:
        x, y, z = v.co
        if 0.069 < x < 0.097 and 0.15 < z < 0.176 and abs(y) > 0.042:
            v.co.z = 0.163 + (z - 0.163) * 0.081
            v.co.y *= 0.973 if x < 0.08 else 0.956
            moved += 1
    assert moved == 2 * (18 * 13 + 10 * 7), moved
    for centre in [16, 68, 104] if i else [39, 87]:
        for t, weight in [(-2.3, 0), (-0.43, 1), (0.38, 1), (2.2, 0)]:
            key(blink, centre + t, value=weight)


def sample(f):
    S.frame_set(int(f), subframe=f % 1)


def impact_ring(level, spot, impact, bird):
    """A small surface pulse fitted to the water at the actual splashdown."""
    n, size = 56, 7
    azimuth = np.arange(n)[:, None] * tau / n
    section = np.linspace(-1, 1, size)[None, :]
    g = Mesh()
    faces = [
        (a * size + j, (a + 1) % n * size + j, (a + 1) % n * size + j + 1, a * size + j + 1)
        for a in range(n)
        for j in range(size - 1)
    ]
    frames = [impact] + [int(impact) + j for j in range(1, 17)]
    values = []
    water = S.objects["Current"]
    for f in frames:
        sample(f)
        level.update()
        u = (f - impact) / (frames[-1] - impact)
        age = (f - impact) / fps
        radius = 0.012 + 0.583 * age**0.789
        r = radius + section * (0.0071 + 0.025 * u)
        x = spot.x + r * np.cos(azimuth)
        y = spot.y + r * np.sin(azimuth) + 0.067 * age
        amplitude = 0.0073 * min(1, 16.7 * u) * (1 - u) ** 1.46
        z = level.z(x, y) - 0.00051 - 0.0032 * section**4 + amplitude * np.exp(-4.7 * section**2)
        values.append((np.stack([x, y, z], axis=2).reshape(-1, 3) - tuple(spot)).astype(np.float32))
    hidden = values[0].copy()
    hidden[:, 2] -= 0.084
    g.part(hidden, faces, water.data.materials[0], True)
    o = g.out("Drip · travelling ring", spot)
    o["impact_frame"] = impact
    o["bird"] = bird.name
    o.shape_key_add(name="Submerged")
    for j, (f, coords) in enumerate(zip(frames, values)):
        sk = o.shape_key_add(name=f"Pulse {f:.3f}", from_mix=False)
        sk.data.foreach_set("co", coords.ravel())
        key(sk, frames[j - 1] if j else f - 1, value=0)
        key(sk, f, value=1)
        key(sk, frames[j + 1] if j + 1 < len(frames) else f + 1, value=0)
    for fc in o.data.shape_keys.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"


def falling_bead(bird, crown, i):
    lift, release = (71, 74.5) if i else (43, 46.75)
    radius = 0.0051 if i else 0.0057
    level = Surface(S.objects["Current"])
    anchor = V((0.206, 0, 0.1148))
    drop_mat = mat("Dew · refracted sky", "c8e5db", 0.094)
    shader = drop_mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["IOR"].default_value = 1.335
    shader.inputs["Transmission Weight"].default_value = 0.653
    shader.inputs["Coat Weight"].default_value = 0.349
    g = Mesh()
    g.ball((0, 0, 0), (radius,) * 3, drop_mat, 28, 17)
    drop = g.out("Drip · bead")
    lo, hi = crown["bill_span"]
    bill_vertices = [v.co.copy() for v in crown.data.vertices[lo:hi]]
    bill_faces = [
        [j - lo for j in p.vertices] for p in crown.data.polygons if lo <= p.vertices[0] < hi
    ]
    faces = [p.vertices[:] for p in drop.data.polygons]
    beads = [v.co.copy() for v in drop.data.vertices]

    def attached(f):
        sample(f)
        a = ease((f - lift + 0.85) / 1.9)
        z = 1 + 0.884 * ease((f - lift - 0.33) / (release - lift - 0.33))
        width = a / z**0.5
        height = a * z
        position = crown.matrix_world @ anchor
        # The underside is pitched and curved. A vertical radius alone puts
        # part of the stretched bead inside the neighbouring bill polygons.
        if height > 0.0001:
            beak = BVHTree.FromPolygons(
                [crown.matrix_world @ q - position for q in bill_vertices], bill_faces
            )
            pts = [V((v.x * width, v.y * width, v.z * height)) for v in beads]
            low, high = 0.4 * radius * height, 2.15 * radius * height
            for _ in range(15):
                mid = 0.5 * (low + high)
                centre = V((0, 0, -mid))
                sphere = BVHTree.FromPolygons([p + centre for p in pts], faces)
                if sphere.overlap(beak):
                    low = mid
                else:
                    high = mid
            position.z -= high + 0.000002
        return position, (width, width, height)

    for k in range(4 * (lift - 1), int(release * 4) + 1):
        f = k / 4
        p, scale = attached(f)
        key(drop, f, location=p, scale=scale)
    start, _ = attached(release)
    velocity = (attached(release + 0.05)[0] - attached(release - 0.05)[0]) * (fps / 0.1)
    gravity = V((0, 0, -9.81))

    def trajectory(f):
        t = (f - release) / fps
        return start + velocity * t + gravity * (0.5 * t**2)

    # Solve for the bottom of the sphere, with the surface still in motion.
    a, b = release + 2, release + 13
    for _ in range(18):
        mid = (a + b) * 0.5
        sample(mid)
        p = trajectory(mid)
        if p.z - radius > level.update().z(p.x, p.y):
            a = mid
        else:
            b = mid
    impact = (a + b) / 2
    spot = trajectory(impact) - V((0, 0, radius))
    print("BEAD", bird.name, release, impact, tuple(spot))
    assert release + 4 < impact < release + 9
    drop["bird"] = bird.name
    drop["anchor"] = list(anchor)
    drop["radius"] = radius
    drop["release"] = release
    drop["velocity"] = list(velocity)
    drop["impact"] = impact
    drop["start"] = list(start)
    for f, aspect in [
        (release + 1.4, 0.87),
        (release + 2.5, 1.073),
        (impact - 0.4, 1),
        (impact, 1),
    ]:
        r = aspect**-0.5
        key(drop, f, scale=(r, r, aspect))
    end = impact + 0.49
    key(drop, end, location=trajectory(end), scale=(0, 0, 0))
    for fc in drop.animation_data.action.fcurves:
        if fc.data_path != "location":
            continue
        # Exact cubic Hermite form of gravity, including the inherited bill velocity.
        k = fc.array_index
        a, b = fc.keyframe_points[-2], fc.keyframe_points[-1]
        dt = (b.co.x - a.co.x) / fps
        a.handle_right_type = b.handle_left_type = "FREE"
        a.handle_right = a.co + V((dt * fps / 3, velocity[k] * dt / 3))
        b.handle_left = b.co - V((dt * fps / 3, (velocity[k] + gravity[k] * dt) * dt / 3))
        fc.update()
    impact_ring(level, spot, impact, bird)


def build():
    parts = feelers(S)
    roots = [S.objects["Mallard · " + name] for name in ("drake", "hen")]
    wakes(roots)
    for i, bird in enumerate(roots):
        crown = parts[bird][0]
        expression(bird, crown, i)
        falling_bead(bird, crown, i)
