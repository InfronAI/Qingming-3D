"""Metre-scale hand sculpts. Finger spines and palm sections are authored in mm."""

from palette import *
from sculpting import spline, fuse, project, fine_line
from textile import inner, silk
import numpy as np

flesh = grain(mat("Terracotta skin", "dc976e", 0.563), 582, 0.047, bump=0.000117)
nail = mat("Nail", "e3a282", 0.408)
cuticle = mat("Lunula", "e8b293", 0.49)
free_edge = mat("Nail · edge", "ecd0a8", 0.415)
crease = mat("Fold", "c37c5b", 0.71)
for m in (flesh, nail, cuticle):
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Subsurface Weight"].default_value = 0.098
    bs.inputs["Subsurface Scale"].default_value = 0.0034


def warmed_skin():
    """Subtle colour along the knuckles, the pads, and the area around the thumb."""
    nodes = flesh.node_tree.nodes
    link = flesh.node_tree.links.new
    bs = nodes["Principled BSDF"]
    attr = nodes.new("ShaderNodeAttribute")
    attr.location = (-461, 497)
    attr.attribute_name = "Warmth"
    blend = nodes.new("ShaderNodeMixRGB")
    blend.location = (-172, 310)
    blend.inputs[2].default_value = (0.731, 0.172, 0.108, 1)
    link(bs.inputs["Base Color"].links[0].from_socket, blend.inputs[1])
    link(attr.outputs["Fac"], blend.inputs[0])
    link(blend.outputs[0], bs.inputs[0])


warmed_skin()


def mm(p):
    return V(p) * 0.001


def stroke(g, pts, r=0.29, m=crease, normal=(0, 0, 1)):
    if not hasattr(g, "lines"):
        g.lines = []
    g.lines.append(([mm(p) for p in pts], r * 0.000719, m, normal))


def finger(g, path, up=1, show_nail=True):
    sections = list(spline(path, 5))
    spine = [V(p[:3]) for p in sections]
    rows = []
    for i, (pt, sec) in enumerate(zip(spine, sections)):
        axis = (spine[min(i + 1, len(spine) - 1)] - spine[max(0, i - 1)]).normalized()
        u = V((0, 0, 1)).cross(axis).normalized()
        v = axis.cross(u)
        rows.append(
            [
                mm(pt + sec[3] * (cos(a) * u + 0.895 * sin(a) * v))
                for a in [tau * k / 24 for k in range(24)]
            ]
        )
    g.rings(rows, flesh)
    if not hasattr(g, "knuckles"):
        g.knuckles = []
    g.knuckles.extend([mm(path[j][:3]) for j in (-3, -6)])
    if show_nail:
        if not hasattr(g, "nails"):
            g.nails = []
        target = V(path[-1][:3])
        tangent = (target - V(path[-4][:3])).normalized()
        normal = V((0, 0, float(up))) if isinstance(up, (float, int)) else V(up).normalized()
        normal = (normal - tangent * normal.dot(tangent)).normalized()
        base = mm(target - 8.67 * tangent)
        g.nails.append((base, tangent, normal, path[-4][3] * 0.001))


def nail_plate(g, projector, base, tangent, normal, r):
    """Curved nail and a fine crescent laid flush against the freshly fused finger."""
    binormal = normal.cross(tangent)
    rows = []
    n = 20
    for j in range(25):
        y = (j / 24 - 0.5) * 2
        root = 0.88 * sqrt(max(0, 1 - y * y))
        row = []
        for i in range(n + 1):
            f = i / n
            a = mix(-0.42 - 0.25 * root, 0.47 + 0.201 * root, f)
            center = base + tangent * (a * r) + binormal * (y * r * (0.489 + 0.048 * sin(f * pi)))
            height = 0.000035 + 0.000131 * (1 - y * y) * (0.61 + 0.39 * sin(f * pi))
            row.append(projector(center, normal, height, 0.0148))
        rows.append(row)
    for j in range(24):
        for i in range(n):
            y = abs((j + 0.5) / 12 - 1)
            color = free_edge if i == n - 1 else cuticle if i < 2.15 * (1 - y * y) - 0.16 else nail
            g.part(
                [rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]],
                [(0, 1, 2, 3)],
                color,
                True,
            )


def palm(g, sections):
    rows = []
    for x, y, z, w, d in spline(sections, 6):
        rows.append(
            [
                mm((x, y + w * cos(a), z + d * math.copysign(abs(sin(a)) ** 0.727, sin(a))))
                for a in [tau * k / 52 for k in range(52)]
            ]
        )
    g.rings(rows, flesh)


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def fit_support(points):
    """Flatten the contact patch only. Preserve the convex pad around the thumb."""
    x, y, z = points.T
    r = np.hypot(x + (0 if S.name == "coin" else 0.012), y)
    size = 0.0152 if S.name == "coin" else (0.031 if S.name == "soup" else 0.021)
    amount = (1 - smoothstep(size, size + 0.009, r)) * smoothstep(-0.0068, -0.0028, z)
    points[:, 2] = z * (1 - amount) + amount * (-0.000051 if S.name == "coin" else -0.000015)


def motion(part, pose):
    part.shape_key_add(name="Rest")
    sk = part.shape_key_add(name="Flex", from_mix=False)
    coords = np.empty((len(sk.data), 3), np.float32)
    sk.data.foreach_get("co", coords.ravel())
    x, y, z = coords.copy().T * 1000
    if pose == "offer":
        # The thumb and index separate independently of the relaxed, curled fingers.
        fac = smoothstep(-65, -8, x) * np.maximum(
            smoothstep(11, 21, np.abs(y)), smoothstep(-40, -24, x)
        )
        coords[:, 1] += fac * np.where(y > 0, 0.0101, -0.0129)
        coords[:, 2] += 0.0051 * fac
        times = [
            (1, 0),
            (part.parent["release_frame"], 0),
            (41, 0.17),
            (42, 0.71),
            (44, 1),
            (53, 0.85),
            (72, 0.58),
        ]
    elif pose == "dust":
        # Thumb rubs across the fingertip as the powder falls in small pulses.
        fac = smoothstep(-41, -5, x)
        coords[:, 1] += fac * np.where(y > 0, 0.0027, -0.0032)
        coords[:, 2] += fac * np.where(y > 0, 0.002, -0.0036)
        coords[:, 0] += fac * np.where(y > 0, 0.0012, -0.0047)
        times = [(f, flour_release(f)) for f in range(1, 50)]
    elif pose == "receive":
        t = smoothstep(-36, -94, x)
        thumb = smoothstep(32, 57, y)
        coords[:, 2] += 0.015 * t + 0.008 * thumb
        coords[:, 0] += 0.0067 * t + 0.0021 * thumb
        coords[:, 1] -= 0.008 * thumb + 0.0013 * t * (y / 36)
        times = [
            (1, 0.35),
            (18, 0.14),
            (35, 0),
            (43, 0),
            (46, 0.39),
            (50, 0.31),
            (64, 0.94),
            (72, 1),
        ]
    else:
        lead = smoothstep(-44, -96, x)
        coords[:, 2] += 0.0036 * lead
        coords[:, 1] -= 0.0042 * smoothstep(39, 60, y)
        times = [(1, 0.7), (18, 0.37), (46, 0.78), (61, 0.52), (72, 0.48)]
    sk.data.foreach_set("co", coords.ravel())
    for f, value in times:
        key(sk, f, value=value)


def flour_release(f):
    return ease((f - 1) / 4) * (1 - ease((f - 38) / 6)) * (0.58 - 0.42 * cos(f * 0.857))


def sculpt(g, name, parent, pose=None, fit=None):
    o = fuse(g, name, parent)
    mesh = o.data
    points = np.empty((len(mesh.vertices), 3), np.float32)
    mesh.vertices.foreach_get("co", points.ravel())
    if fit:
        fit(points)
    elif name == "Open palm":
        fit_support(points)
    elif pose == "offer":
        # Seat each pad on the outside of the cast rim before projecting the nail.
        x, y, z = points.copy().T
        for side in (-1, 1):
            region = (np.abs(z) < 0.001) & (np.abs(x) < 0.008) & (y * side > 0)
            gap = (
                np.min(np.hypot(x[region], y[region]))
                - 0.015009
                + (0.000059 if side < 0 else 0.000027)
            )
            points[:, 1] -= gap * side * (y * side > 0) * smoothstep(-0.034, -0.009, x)
    elif name == "Cup grip":
        fit_grip(points)
    mesh.vertices.foreach_set("co", points.ravel())
    mesh.update()
    warm = np.zeros(len(points), dtype=np.float32)
    for p in g.knuckles:
        d2 = np.sum((points - np.array(p, dtype=np.float32)) ** 2, axis=1)
        np.maximum(warm, 0.233 * np.exp(-d2 / (0.014**2)), out=warm)
    color = mesh.attributes.new("Warmth", "FLOAT", "POINT")
    color.data.foreach_set("value", warm)
    projector = project(o)
    detail = Mesh()
    for p in getattr(g, "nails", []):
        nail_plate(detail, projector, *p)
    for pts, r, material, normal in getattr(g, "lines", []):
        fine_line(detail, projector, pts, r, material, normal)
    parts = [o]
    if detail.faces:
        parts.append(detail.out("Fine lines", parent=parent))
    if pose:
        for part in parts:
            motion(part, pose)
    return o


def receive(parent, dye=cloths[0]):
    # The crown of the receiving palm at x=y=0 defines the contact plane z=0.
    g = Mesh()
    palm(
        g,
        [
            (-43, 0, -11, 24, 6),
            (-35, 0, -11, 36, 10),
            (-24, 0, -12, 39, 11.6),
            (0, 0, -14, 39, 14),
            (23, 0, -15, 36, 14.8),
            (44, -1, -15, 30, 15),
            (66, 0, -16, 28, 16),
            (124, 0, -18, 35, 22),
        ],
    )
    for j, (y, L) in enumerate([(28, 72), (9, 82), (-10, 77), (-28, 61)]):
        r = [9.1, 9.4, 8.8, 7.5][j]
        path = []
        for t, w, z in [
            (0, 1.09, -11),
            (0.23, 1, -10),
            (0.44, 1.02, -9),
            (0.51, 0.95, -8),
            (0.68, 0.89, -5),
            (0.82, 0.87, -2),
            (0.91, 0.79, 1),
            (0.975, 0.53, 2.5),
            (1, 0.24, 2.8),
        ]:
            path.append((-30 - L * t, y * (1 + 0.16 * t), z + (j - 1) * t * t * 2, w * r))
        finger(g, path, show_nail=False)
        for t, z in [(0.46, -8.6), (0.72, -4.0)]:
            x = -30 - L * t
            Y = y * (1 + 0.16 * t)
            Z = z + r * (0.91 if t < 0.5 else 0.82) + (j - 1) * t * t * 2
            stroke(g, [(x, Y - 4, Z - 0.94), (x - 0.6, Y, Z), (x, Y + 4, Z - 0.88)], 0.21)
    finger(
        g,
        [
            (30, 19, -14, 16),
            (18, 31, -10, 15),
            (-1, 45, -6, 13.5),
            (-14, 55, 1, 11),
            (-27, 60, 11, 10),
            (-38, 62, 18, 9.6),
            (-44, 63, 20, 8.6),
            (-49, 63, 21, 6),
            (-51, 63, 21, 2),
        ],
        show_nail=False,
    )
    stroke(
        g,
        [
            (-27, -30, -3),
            (-23, -22, -2),
            (-21, -8, -0.4),
            (-22, 0, -0.4),
            (-21, 8, -0.8),
            (-16, 21, -1),
            (-13, 26, -2),
        ],
    )
    stroke(
        g, [(29, 20, -2), (22, 14, 0), (11, 10, 0), (3, 11, -0.8), (-6, 15, -0.9), (-11, 24, -1.6)]
    )
    # Lightly sculpted thenar mound, outside the bearing footprint.
    if S.name == "coin":
        g.ball(mm((7, 25, -9.8)), mm((24, 14.5, 12.6)), flesh, 30, 22, (0, -0.081, -0.49))
        stroke(g, [(-33, 17, -1), (-31, 7, 0), (-32, -2, -0.2), (-35, -9, -1)], 0.175)
    stroke(g, [(37, -14, -1), (36, 1, 0), (39, 18, -2)], 0.174)
    stroke(g, [(-25, 54, 19), (-27, 58, 19), (-27, 65, 19)], 0.221)
    stroke(g, [(-29, 55, 19), (-29, 59, 19), (-29, 63, 19)], 0.131)
    sculpt(g, "Open palm", parent, "receive" if S.name == "coin" else "carry")
    silk(parent, 63, 1, dye, -16)


def pinch(parent):
    g = Mesh()
    palm(
        g,
        [
            (-220, 0, 11, 34, 21),
            (-165, 0, 8, 29, 16),
            (-142, -1, 7, 31, 15),
            (-118, 2, 6, 36, 16),
            (-91, 4, 5, 39, 15),
            (-75, 6, 4, 38, 12.5),
            (-69, 6, 4, 31, 6),
        ],
    )
    for i in range(3):
        y = 17 - 17 * i
        x = -39 - i * 7
        finger(
            g,
            [
                (-88, y, 4, 10),
                (-68, y, 3, 9.5),
                (-59 - i * 3, y + 4, 8, 9.2),
                (x - 4, y + 6, 3, 8.7),
                (x, y + 7, -6, 8.2),
                (x - 6, y + 8, -13, 7.8),
                (x - 16, y + 8, -17, 7.5),
                (x - 20, y + 8, -16, 6),
                (x - 23, y + 8, -14, 2),
            ],
            -1,
            show_nail=False,
        )

    silk(parent, -155, -1, cloths[4], 8)
    for s in (-1, 1):
        path = (
            [
                (-128, -17, 4, 15),
                (-104, -30, 1, 16),
                (-82, -38, -2, 14),
                (-58, -37, -2, 12.2),
                (-35, -32, 0, 11.6),
                (-16, -27, 0, 10.9),
                (-5, -24.77, 0, 10.1),
                (2, -24.77, 0, 10),
                (8, -25, 0, 7),
                (11, -25, 0, 2),
            ]
            if s < 0
            else [
                (-83, 34, 5, 10),
                (-63, 35, 5, 10),
                (-45, 32, 4, 9.4),
                (-31, 29, 2, 9),
                (-23, 26, 1, 9.1),
                (-14, 24, 0, 8.8),
                (-5, 23.77, 0, 8.9),
                (1, 23.77, 0, 9),
                (7, 24, 0, 6),
                (10, 24, 0, 2),
            ]
        )
        dust = S.name == "flour"
        if dust:
            path = [
                (x, y - s * (13.501 * ease((x + 51) / 41)), z + 1.56 * s, r) for x, y, z, r in path
            ]
        finger(g, path, up=(0, 0.39 * s, 1))
        for k in [3, 5]:
            x, y, z, r = path[k]
            stroke(
                g,
                [
                    (x, y - 4, z + 0.9 * r - 1.1),
                    (x - 0.5, y, z + 0.9 * r),
                    (x, y + 4, z + 0.9 * r - 1.1),
                ],
                0.25,
            )
    return sculpt(g, "Pinching hand", parent, "dust" if dust else "offer")


def fit_grip(points):
    """Seat the finger pads on the fluted bowl and support its foot with the little finger."""
    from ceramics import radius

    x, y, h = points.copy().T
    r = np.hypot(x, y)
    # The little finger curves under the foot. Limit only its upper surface.
    support = (1 - smoothstep(0.0171, 0.025, r)) * (1 - smoothstep(0.00216, 0.0056, h))
    points[:, 2] += support * (np.minimum(h, -0.000047) - h)
    z = points[:, 2]
    wall = radius(z / 0.56) * 0.56
    # Reserve the volume of the raised petal lines, edge beading and foot bands.
    band = smoothstep(0.031, 0.035, z)
    clear = wall + 0.000186 + 0.000197 * band
    for level in (0.022, 0.02616):
        clear += 0.00061 * np.exp(-(((z - level * 0.56) / 0.00116) ** 2))
    clear += 0.00052 * np.exp(-(((z - 0.00496) / 0.00124) ** 2))
    # Ease the compression out of the contact patch, preserving round fingertips.
    transition = np.clip((r - clear) / 0.0027, 0, 1)
    raise_pad = np.maximum(0, clear - r) + 0.000029 * (1 - transition) ** 2
    amount = smoothstep(-0.0023, -0.00041, z) * smoothstep(0.01485, 0.01628, r)
    points[:, :2] *= (1 + amount * raise_pad / np.maximum(0.001, r))[:, None]


def cup_grip(parent, dye):
    """A cupped hand facing local +X. Origin at the cup foot."""
    g = Mesh()
    palm(
        g,
        [
            (-146, 0, 10.7, 23.1, 16.9),
            (-131, -0.4, 10.5, 27.1, 18.7),
            (-113, 0, 10, 29, 19),
            (-92, 1, 11.3, 30, 22),
            (-78, 4, 11.5, 34, 24),
            (-60, 8, 10, 32, 25),
            (-48, 10, 9.2, 29, 22),
            (-39, 12, 7, 23, 16),
            (-36, 12, 7, 19, 10),
        ],
    )
    # Thumb opposes the index slightly higher up the cup.
    finger(
        g,
        [
            (-91, -12, 12, 16),
            (-74, -25, 15, 16),
            (-58, -33, 19, 14),
            (-39, -39, 25, 12.5),
            (-24, -45, 28, 11),
            (-7, -49, 30, 10.1),
            (3, -49.8, 32, 9.7),
            (11, -48.4, 33, 9.1),
            (17, -46.5, 33.6, 7.8),
            (21, -44.9, 33.8, 5.6),
            (23.2, -43.6, 33.6, 2.2),
        ],
        up=(0, -1, 0.36),
    )
    for j, path in enumerate(
        [
            [
                (-62, 22, 24, 12),
                (-47, 32, 27, 11),
                (-33, 40, 30, 10.3),
                (-20, 46.6, 31.2, 9.8),
                (-5, 50.3, 31.6, 9.4),
                (9, 50, 30.6, 9.2),
                (19, 46.8, 29.5, 8.9),
                (26, 42.8, 28, 8.1),
                (30.7, 39, 27.5, 6.2),
                (33.1, 36.1, 27.1, 2.5),
            ],
            [
                (-61, 27, 12.6, 11),
                (-46, 33.5, 14, 10.6),
                (-31, 38.8, 15.1, 10.1),
                (-17, 42, 15.5, 9.7),
                (-3, 43.8, 15, 9.3),
                (11.2, 42.1, 14.3, 9.1),
                (20, 38.6, 13.7, 8.2),
                (26.6, 33.6, 13, 7.6),
                (30.6, 29.9, 12.5, 5.2),
                (32.4, 27.1, 12, 2.1),
            ],
            [
                (-59, 25, 1, 10.3),
                (-44, 30, 0.9, 9.7),
                (-32, 31, 0.1, 9.1),
                (-17, 30.8, 0.2, 8.8),
                (-3, 31.8, 0, 8.5),
                (8, 29.8, -0.3, 8.2),
                (16, 25.4, -0.5, 7.7),
                (21, 20.8, -0.2, 6.8),
                (23.8, 17.3, 0, 5.2),
                (25.4, 14.2, 0, 2.1),
            ],
            [
                (-63, 16, -8.5, 9.7),
                (-48, 18, -10.2, 8.9),
                (-33, 17, -10.1, 8.1),
                (-22, 13, -8, 7.7),
                (-9, 8.9, -6.2, 7.4),
                (1, 5, -5.7, 7.3),
                (9.8, 2.2, -5.8, 6.9),
                (16, 0, -6.2, 5.6),
                (19, -1.6, -6.5, 3.9),
                (20.6, -2.8, -6.7, 1.9),
            ],
        ]
    ):
        finger(g, path, up=(0, 1, 0.31) if j < 3 else (0, 0.491, -1))
    for x, y, z in [(-35, -37, 25), (-2, -49, 31)]:
        stroke(
            g,
            [(x - 1.4, y - 9, z - 4), (x, y - 10, z), (x + 1, y - 9, z + 4)],
            0.21,
            normal=(0, -1, 0.28),
        )
    for x, y, z, w in [
        (-18, 46.5, 31.5, 5.72),
        (8.2, 49.9, 30.8, 4.65),
        (-18.9, 42, 15.6, 5.09),
        (7.6, 42.8, 14.6, 4.58),
        (-20.6, 30.2, 0, 4.81),
        (5.2, 30, 0.1, 3.72),
    ]:
        for j in range(2):
            u = x + 1.83 * j
            h = w * (1 - 0.41 * j)
            stroke(
                g,
                [(u + 1, y + 8, z - h), (u, y + 9, z - 0.27), (u + 0.78, y + 8, z + h)],
                0.245 - 0.079 * j,
                normal=(0, 1, 0.023),
            )
    sculpt(g, "Cup grip", parent)
    swivel = obj("Wrist turn", None, (-0.113, 0, 0.01), parent)
    silk(swivel, 0, -1, dye, 0)
    return swivel
