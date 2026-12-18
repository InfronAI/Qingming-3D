"""Father's hands over the child's hands, viewed from the reel.

Her fingers are already wrapped around the pegs. His fingertips describe
a larger arc and only close after he has reached over the wooden ends.
Coordinates relative to the rotating axle are in millimetres.
"""

import itertools
from math import copysign, cos, pi, sin, tau

from direction import V, Z, axes, mix, ry, rz, smooth
from paint import mat


def overhand(side, reel, rest, reach):
    seat = V((-45, 136 * side, 84))
    rot = reel.to_quaternion().to_matrix()
    bias = V((-0.88, 0.0, -1.49)) if side < 0 else V((-0.31, 0.0, -0.573))
    target = reel.translation + rot @ ((seat + bias) * 0.001)
    lift = sin(pi * reach)
    passing = mix(rest, target, reach) + V((0.0, 0.166 * lift * side, 0.132 * lift))
    up = 0.098 * (1.0 - smooth(reach, 0.58, 1.0))
    p = mix(passing, target + rot @ Z * up, smooth(reach, 0.53, 0.865))
    closed = smooth(reach, 0.47, 0.991)
    opening = 1.0 - smooth(reach, 0.0, 0.815)
    rot = rot @ rz(-side * opening * 0.341) @ ry(opening * 0.84)
    return p, "guide", (rot, seat, closed)


def sculpt(g, grip, elbow, side, skin, setup):
    rot, seat, closed = setup
    nail = mat("甲面  ·  clay nail", "e4ae83", 0.58)

    def local(pt):
        x, y, z = pt
        return grip + rot @ ((V((x, side * y, z)) - seat) * 0.001)

    def digit(points, r, normal):
        line = [local(pt) for pt in points]
        pts = []
        sizes = []
        for i, (a, b) in enumerate(itertools.pairwise(line)):
            tangent = (b - line[max(0, i - 1)]).normalized() * (b - a).length
            before = (line[min(i + 2, len(line) - 1)] - a).normalized() * (b - a).length
            for f in (0.0, 1 / 3, 2 / 3):
                pts.append(
                    mix(a, b, smooth(f))
                    + tangent * f * (1 - f) ** 2
                    - before * f * f * (1 - f)
                )
                sizes.append(
                    0.001
                    * r
                    * (
                        1.165
                        - 0.236 * smooth((i + f) / (len(line) - 1))
                        + 0.019 * cos(tau * f)
                    )
                )
        d = (line[-1] - line[-2]).normalized()
        r *= 0.001
        end = line[-1]
        for k, w in [
            (0, 0.945),
            (0.318, 0.89),
            (0.568, 0.732),
            (0.779, 0.49),
            (0.88, 0.261),
            (0.915, 0.056),
        ]:
            pts.append(end + d * (k * r))
            sizes.append(w * r)
        g.cord(pts, sizes, skin, 16)
        x, y, z = normal
        across = (rot @ V((x, side * y, z))).cross(d).normalized()
        top = d.cross(across)
        g.ball(
            end - 0.31 * r * d + 0.834 * r * top,
            (r * 0.916, r * 0.662, r * 0.143),
            nail,
            16,
            8,
            r=axes(d, across, top),
        )

    # The heel narrows at the wrist and the knuckles round the top of
    # the child's grasp. Preserve the plane of the palm around the wrist.
    out = (grip - elbow).normalized()
    heading = rot @ V((0.838, -side * 0.134, -0.526)).normalized()
    seam = rot @ V((side * 0.158, 1, 0)).normalized()
    rows = []
    for a, t, w, h in [
        (-73, 0, 28, 28),
        (-60, 0, 30, 30),
        (-47, 0.15, 31, 28),
        (-36, 0.25, 32, 25),
        (-25, 0.34, 35, 23),
        (-11, 0.61, 38.5, 21),
        (0, 0.84, 40, 19),
        (10, 0.94, 40, 17),
        (18, 1.0, 39, 15),
        (24, 1.0, 36, 11),
        (29, 1.0, 29, 8),
        (33, 1.0, 18, 5),
        (35, 1.0, 7, 2),
    ]:
        d = mix(out, heading, t).normalized()
        u = heading.rotation_difference(d) @ seam
        u = (u - u.dot(d) * d).normalized()
        n = d.cross(u)
        centre = grip + mix(out, heading, smooth(a, -48.0, -1.0)).normalized() * (
            a * 0.001
        )
        row = []
        for i in range(24):
            c = cos(tau * i / 24)
            s = sin(tau * i / 24)
            v = copysign(abs(c) ** (1 - 0.158 * t), c)
            z = copysign(abs(s) ** (1 - 0.158 * t), s)
            row.append(
                centre
                + 0.001
                * (
                    u * w * v
                    + n * (h * z - t * (4 * v * v - 1.1))
                    - d * (5.7 * t * v * side)
                )
            )
        rows.append(row)
    g.rings(rows, skin)

    for i, (y, r, curl) in enumerate(
        ((101, 9.65, 0.61), (122, 10.15, 0.81), (143, 9.63, 0.76), (163, 8.75, 0.57))
    ):
        k = i - 1.5
        end = closed * curl
        spread = (1.0 - closed) * k * 3.0
        # Roll the two distal phalanges down onto her knuckles.
        digit(
            [
                (-39, y + 6, 79),
                (-18, y + 2, 59),
                (-1, y + spread, 47 + 2 * (1 - closed)),
                (16, y + spread, 42 - 2 * closed),
                (31, y + spread, 39 - 7 * closed),
                (43 - 2 * closed, y + spread, 36 - 19 * end),
                (54 - 10 * closed, y + spread, 32 - 37 * end),
            ],
            r,
            (1, 0, 0.4),
        )
    digit(
        [
            (-59, 126, 81),
            (-61, 109, 71),
            (-56, 102, 61),
            (-42, 101, 53),
            (-29, 101, 46),
        ],
        11.1,
        (0, -1, 1),
    )
