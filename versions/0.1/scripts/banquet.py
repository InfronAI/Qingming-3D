"""A six-second continuous toast, shared by the wide and reverse close camera."""

from macro import *
from vapor import vapour
from friends import portrait
from costume import bent_sleeve, elbow_position, torso
from textile import dyed_trim
from inn import dining_room


def raise_cup(f, s):
    # The two people start on different beats. They meet on a single frame with
    # aligned lips, immediately recoil a few millimetres, then draw the tea back.
    lift = ease((f - 5 + 2.6 * s) / 70)
    reach = min(1, max(0, (f - 69) / 36))
    advance = reach * reach * (2 - reach)
    after = max(0, f - 105)
    tap = 0.0094 * (1 - exp(-0.54 * after)) + 0.00465 * sin(after * 0.58) * exp(-after * 0.236)
    draw = ease((after - 2.71 - s * 1.75) / 36)
    sway = 0.0067 * sin(f * 0.078 + s) * (1 - advance)
    x = (
        0.045024
        + 0.131 * (1 - advance)
        + (0.169 + 0.005 * s) * (1 - lift)
        + tap
        + (0.253 - 0.01 * s) * draw
    )
    y = -0.097 - 0.027 * (1 - advance) + 0.014 * sin(lift * pi) + -0.025 * draw + sway
    z = (
        0.385
        - 0.056 * (1 - advance)
        - (0.218 + 0.007 * s) * (1 - lift)
        + 0.052 * draw
        - 0.0047 * sin(0.539 * after) * exp(-0.167 * after)
        + 0.47 * sway
    )
    yaw = -s * (0.244 + 0.074 * lift - 0.041 * advance + 0.012 * draw)
    return V((s * x, y, z)), yaw


def body_motion(f, s):
    lift = ease((f - 6 + s * 4) / 70)
    lean = ease((f - 64) / 39)
    relax = ease((f - 105) / 36)
    nod = exp(-(((f - 36 - 5 * s) / 7.8) ** 2)) + 0.71 * exp(-(((f - 119 + s * 4) / 8.9) ** 2))
    a = 0.031 + lift * 0.043 + lean * 0.074 - relax * 0.087 + 0.026 * nod
    rot = Euler(
        (s * 0.012 * sin(f * 0.049), a, s * (0.131 + 0.067 * lift + 0.053 * lean - 0.085 * relax))
    )
    pivot = V((0, 0, 0.632))
    p = pivot - rot.to_matrix() @ pivot + V((0, 0, 0.00245 * sin(f * 0.071 + s)))
    down = 1 - ease((f - 9 + 3 * s) / 25) + 0.7 * ease((f - 66) / 21) - 0.47 * ease((f - 108) / 19)
    gaze = (
        s * (-0.038 + 0.018 * cos(f * 0.049)),
        0.018 - a + 0.197 * down + 0.113 * nod,
        s * (0.039 + 0.018 * sin(f * 0.084) + 0.064 * down),
    )
    return p, rot, gaze


def resting_hand(f, s):
    # Rest on the rear edge of the table. A small wrist turn follows the torso.
    return V((s * 0.384, 0.298, 0.061)), -s * (0.073 + 0.036 * sin(f * 0.043 + s))


def make_rest(parent, dye):
    g = Mesh()
    palm(
        g,
        [
            (-101, 0, 16, 33, 24),
            (-51, 0, 8, 31, 20),
            (-15, 0, 0, 30, 19),
            (9, 0, -6, 35, 20),
            (33, 0, -14, 39, 18),
            (54, 1, -22, 40, 16),
            (67, 0, -25, 32, 11),
        ],
    )
    for j in range(4):
        y = 27 - j * 18
        r = 9.84 - 0.57 * j
        x = 128 - 9.2 * abs(j - 1) - 4 * j
        finger(
            g,
            [
                (39, y, -16, 12),
                (57, y, -23, 11),
                (76, y * 1.056, -29, r * 1.13),
                (x - 25, y * 1.19, -38, r),
                (x - 14, y * 1.21, -48, r * 0.92),
                (x - 8, y * 1.21, -54, r * 0.83),
                (x - 4, y * 1.21, -55, r * 0.727),
                (x, y * 1.21, -55.6, r * 0.241),
            ],
        )
    finger(
        g,
        [
            (10, -21, -6, 16),
            (24, -34, -16, 15),
            (42, -45, -27, 13),
            (55, -53, -36, 11),
            (67, -54, -43, 10),
            (76, -54, -50, 9.7),
            (82, -53, -54, 7.2),
            (85, -52, -55, 3),
        ],
    )

    def flatten(points):
        points[:, 2] = np.maximum(points[:, 2], -0.060972)

    sculpt(g, "Relaxed hand", parent, fit=flatten)
    silk(parent, -9, -1, dye, 1)


def seated_legs(parent, dye, trim):
    g = Mesh()
    g.ball((0, 0, 0.70207), (0.163, 0.202, 0.084), dye, 40, 22)
    for k in (-1, 1):
        dy = k * 0.108
        path = list(
            spline(
                [
                    (-0.026, dy, 0.705, 0.084),
                    (0.129, dy, 0.698, 0.079),
                    (0.293, dy, 0.697, 0.079),
                    (0.364, dy, 0.681, 0.076),
                    (0.391, dy, 0.609, 0.068),
                    (0.388, dy, 0.493, 0.07),
                    (0.362, dy, 0.332, 0.068),
                    (0.354, dy, 0.265, 0.061),
                ],
                5,
            )
        )
        sweep(g, [p[:3] for p in path], [p[3] for p in path], dye, 36, axis=(0, 1, 0))
        g.lathe((0.354, dy, 0.227), [(0.04, 0), (0.046, 0.069), (0.054, 0.082)], inner, 32)
        g.lathe((0.354, dy, 0.259), [(0.064, 0), (0.069, 0.012), (0.07, 0.028)], trim, 32)
        g.ball((0.393, dy, 0.215), (0.115, 0.049, 0.048), ink, 32, 14)
        g.ball((0.393, dy, 0.1753), (0.12, 0.051, 0.0192), bark, 32, 14)
    g.out("Tucked robe and shoes", parent=parent)


def guest(s, offset):
    seat_pos = V((s * 0.703, 0.065, -0.889))
    turn = pi if s > 0 else 0
    orient = Matrix.Rotation(turn, 3, "Z")
    seat = obj("Friend", None, seat_pos, r=(0, 0, turn))
    dye = cloths[0 if s < 0 else 4]
    fabric_dye = fabric(dye)
    trim = fabric(cloths[6] if s < 0 else dyed_trim())
    g = Mesh()
    torso(g, fabric_dye, trim, flesh, detail=True, idx=21 if s < 0 else 26)
    # Gather and flatten the hips above the padded seat. The lower garment
    # beneath them continues into a pair of bent knees under the table.
    for i, pt in enumerate(g.verts):
        x, y, z = pt
        a = ease((0.911 - z) / 0.248)
        g.verts[i] = (x * (1 - 0.098 * a), y * (1 - 0.211 * a), z + 0.0521 * a)
    body = g.out("Festive robe", parent=seat)
    seated_legs(seat, fabric_dye, trim)
    face = portrait(body, s, offset)
    hand = obj("Toast hand")
    swivel = cup_grip(hand, dye)
    cup = bowl((0, 0, 0), 0.56, True, side=s)
    cup.parent = hand
    vapour((0, 0, 0.0674), 0.171, cup, side=s)
    rest = obj("Friend · resting wrist")
    make_rest(rest, dye)

    def pose(f, active=True):
        t = f + offset
        p, rot, _ = body_motion(t, s)
        shoulder_local = V((0.007, s * (0.211 if active else -0.211), 1.298))
        shoulder = seat_pos + orient @ (p + rot.to_matrix() @ shoulder_local)
        if active:
            pos, yaw = raise_cup(t, s)
            direction = Matrix.Rotation(yaw + turn, 3, "Z")
            tip = pos + direction @ swivel.location
            elbow = elbow_position(shoulder, tip, (0.219 * s, -0.473, -0.926), 0.291, 0.236)
            axis = (tip - elbow).normalized()
            forward = direction @ V((1, 0, 0))
            bend = axis.lerp(forward, 0.539).normalized()
            wrist = tip - 0.056 * bend
        else:
            pos, yaw = resting_hand(t, s)
            wrist = pos + Matrix.Rotation(yaw + turn, 3, "Z") @ V((-0.066, 0, 0.001))
            elbow = elbow_position(shoulder, wrist, (0.251 * s, 0.312, -0.702), 0.303, 0.22)
            tip = pos + V((0, 0, 0.001))
        return shoulder, elbow, wrist, tip

    for active in (True, False):
        bent_sleeve(
            None,
            "Friend · lifting sleeve" if active else "Friend · resting sleeve",
            lambda f: pose(f, active),
            fabric_dye,
            trim,
            fitted=True,
            tailored=True,
            frames=[t - offset for t in range(-2, 150, 2 if active else 3)],
        )
    for t in range(-3, 150):
        f = t - offset
        p, rot, gaze = body_motion(t, s)
        key(body, f, location=p, rotation_euler=rot)
        key(face, f, rotation_euler=gaze)
        pos, yaw = raise_cup(t, s)
        key(hand, f, location=pos, rotation_euler=(0, 0, turn + yaw))
        key(cup, f, rotation_euler=(0, 0, -yaw))
        _, _, wrist, tip = pose(f)
        along = Matrix.Rotation(-turn - yaw, 3, "Z") @ (tip - wrist).normalized()
        q = V((1, 0, 0)).rotation_difference(along)
        key(swivel, f, rotation_euler=q.to_euler())

        pos, yaw = resting_hand(t, s)
        key(rest, f, location=pos, rotation_euler=(0, 0, turn + yaw))


def banquet(close):
    offset = 72 if close else 0
    dining_room()
    for s in (-1, 1):
        guest(s, offset)
    focus = obj("Rim")
    faces = obj("Face focus")
    for t in range(-2, 149):
        a, _ = raise_cup(t, -1)
        b, _ = raise_cup(t, 1)
        p = (a + b) * 0.5 + V((0, 0, 0.033))
        key(focus, t - offset, location=p)
        key(faces, t - offset, location=(0, -0.055, 0.572))
    for t, label in [
        (10, "Offer"),
        (35, "Nod"),
        (73, "Cut to cups"),
        (105, "Rims meet"),
        (109, "Recoil"),
        (142, "Draw back"),
    ]:
        if 1 <= t - offset <= 72:
            S.timeline_markers.new(label, frame=t - offset)
    if close:
        cam = camera(
            [
                (1, -0.302, -0.964, 0.583, 0, -0.098, 0.347),
                (23, -0.103, -0.816, 0.571, 0, -0.097, 0.397),
                (33, -0.04, -0.739, 0.561, 0, -0.097, 0.403),
                (40, 0.008, -0.763, 0.578, 0, -0.09, 0.41),
                (46, 0.044, -0.899, 0.602, 0, -0.083, 0.436),
                (65, 0.139, -1.752, 0.706, 0, -0.041, 0.47),
                (72, 0.103, -1.869, 0.718, 0, -0.031, 0.461),
            ],
            50,
            focus,
            6.3,
            "Chime",
        )
        for f, lens in [(1, 50), (40, 50), (65, 35.6), (72, 34.1)]:
            key(cam.data, f, lens=lens)
    else:
        camera(
            [
                (1, 0.28, -2.025, 0.814, 0, 0.011, 0.428),
                (41, 0.059, -2.041, 0.692, 0, 0, 0.43),
                (72, -0.231, -1.981, 0.637, 0, -0.041, 0.453),
            ],
            35,
            faces,
            4.96,
            "Friends",
        )
