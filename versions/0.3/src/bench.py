"""Close puppet hands for cutting and sewing the patch.

The centres of the palms drive the existing arm solver. The fingers live in
tool space. The two rings pivot around the same brass pin as the blades,
and the pads meet across the sewing needle or the hem of the fabric.
Dimensions in the sculpt functions are in millimetres.
"""

from math import sin, cos, tau, copysign
from direction import V, Z, tr, rz, ry, axes, mix, smooth
from paint import mat

HEEL = {"shears": (-112, 9, 73), "hem": (33, 53, 49), "needle": (-87, 27, 56)}
BOW_HEIGHT = 0.021


def target(pose, tool, value):
    return pose @ (V(HEEL[tool]) * 0.001), "craft", (pose, tool, value)


def shears(basis, matrix, angle):
    return target(basis.inverted() @ matrix, "shears", angle)


def hem(basis, point, tangent, depth, lift):
    # Tangent frame of the actual cloth, slightly ahead of the leading edge.
    x = tangent.normalized()
    z = x.cross(depth).normalized()
    y = z.cross(x)
    return target(basis.inverted() @ tr(point, axes(x, y, z)), "hem", lift)


def needle(basis, at, closed, dip):
    return target(basis.inverted() @ tr(at, ry(dip)), "needle", closed)


def palm(g, grip, elbow, skin, setup):
    """Five tapered digits and one continuous surface from wrist to knuckles."""
    frame, tool, value = setup
    rotation = frame.to_3x3()
    nail = mat("甲面  ·  clay nail", "e4ae83", 0.58)

    def p(coords):
        return frame @ (V(coords) * 0.001)

    arm = (grip - elbow).normalized()
    heading = V(
        {
            "shears": (0.53, -0.81, -0.365),
            "hem": (-0.33, -0.94, -0.38),
            "needle": (0.8, -0.59, -0.33),
        }[tool]
    ).normalized()
    x = rotation @ heading
    y = rotation @ Z.cross(heading).normalized()
    # Carry the plane of the knuckles back towards the wrist, following
    # the forearm. It widens as the fingers fan out and curves round the
    # base of the little finger.
    stations = [
        (-79, 0.0, 27, 27),
        (-67, 0.0, 30, 30),
        (-55, 0.06, 30.3, 28.6),
        (-44, 0.126, 30.8, 25),
        (-31, 0.23, 32.9, 22.4),
        (-18, 0.42, 36.1, 21),
        (-5, 0.66, 38.6, 20),
        (8, 0.81, 39.2, 18.8),
        (19, 0.92, 37.5, 16),
        (26, 0.98, 35, 13.2),
        (31, 1.0, 29, 8.9),
        (33, 1.0, 21, 5.8),
        (34, 1.0, 10, 2.4),
    ]
    surface = []
    for dist, alpha, w, h in stations:
        forward = mix(arm, x, alpha).normalized()
        across = x.rotation_difference(forward) @ y
        up = forward.cross(across)
        # Station centres lie on a separate path so bent wrists do not
        # pull the last two rows of the forearm away from the cuff.
        spine = mix(arm, x, smooth(dist, -52, 1)).normalized()
        centre = grip + spine * (0.001 * dist)
        row = []
        for i in range(24):
            c = cos(tau * i / 24)
            s = sin(tau * i / 24)
            power = 1.0 - 0.20 * alpha
            v = copysign(abs(c) ** power, c)
            u = copysign(abs(s) ** power, s)
            bend = smooth(dist, -25, 20)
            end = smooth(dist, 0, 27)
            offset = across * (w * v) + up * (h * u - bend * (4.0 * v * v - 1.3))
            offset += forward * end * (6.4 * v - 3.3 * v * v)
            row.append(centre + offset * 0.001)
        surface.append(row)
    g.rings(surface, skin)

    def digit(coords, radius, normal=None):
        """Soften corners but place the joint and pad centres exactly."""
        path = [p(pt) for pt in coords]
        pts = []
        sizes = []
        for i, (a, b) in enumerate(zip(path, path[1:])):
            a0 = path[max(0, i - 1)]
            b1 = path[min(i + 2, len(path) - 1)]
            u = (b - a0).normalized() * (b - a).length * 0.79
            v = (b1 - a).normalized() * (b - a).length * 0.79
            for t in (0.0, 0.333, 0.667):
                pos = (
                    mix(a, b, t * t * (3.0 - 2.0 * t))
                    + u * (t * (1.0 - t) ** 2)
                    - v * (t * t * (1.0 - t))
                )
                pts.append(pos)
                length = (i + t) / (len(path) - 1)
                sizes.append(
                    radius
                    * 0.001
                    * (1.17 - 0.253 * smooth(length) + 0.019 * cos(t * 6.283))
                )
        end = path[-1]
        d = (path[-1] - path[-2]).normalized()
        r = radius * 0.001
        for step, width in (
            (0, 0.937),
            (0.28, 0.878),
            (0.535, 0.744),
            (0.747, 0.525),
            (0.871, 0.268),
            (0.904, 0.052),
        ):
            pts.append(end + step * r * d)
            sizes.append(r * width)
        g.cord(pts, sizes, skin, n=14)
        if normal is not None:
            transverse = (rotation @ V(normal)).cross(d).normalized()
            n = d.cross(transverse)
            g.ball(
                end - d * (0.345 * r) + n * (0.815 * r),
                (0.835 * r, 0.61 * r, 0.141 * r),
                nail,
                15,
                7,
                r=axes(d, transverse, n),
            )

    if tool == "shears":
        # Thumb in the far loop. Middle and ring fingers share the near
        # loop. The index steadies the shank behind the brass wraps.
        def eye(j, x=0, y=0, z=0):
            return rz(j * value) @ V(
                (-98 + x, -22 * j + y, BOW_HEIGHT * 1000 + 2.2 * j + z)
            )

        finger = eye(1, 10)
        ring = eye(1, -10)
        thumb = eye(-1, 3)
        bridge = rz(value) @ V((-45, -7.6, 16.8))
        digit(
            [
                (-97, 18, 72),
                (-73, 3, 64),
                (-57, -7, 50),
                bridge + V((-2, -1.2, 13)),
                bridge,
            ],
            10.0,
            (1, -0.4, 0.1),
        )
        digit(
            [
                (-101, 3, 74),
                (-85, -12, 62),
                finger + V((2.0, 0, 22)),
                finger,
                finger + V((-1, 2, -7.5)),
            ],
            9.1,
            (0.35, -1, 0.11),
        )
        digit(
            [
                (-115, -3, 72),
                (-106, -16, 59),
                ring + V((0, 0, 20)),
                ring,
                ring + V((-1, 2, -7.2)),
            ],
            8.95,
            (0.12, -1, 0.1),
        )
        finger = eye(1, -39)
        digit(
            [
                (-128, -5, 66),
                (-130, -14, 53),
                finger + V((1, 0, 17)),
                finger + V((-1, 0, 0)),
                finger + V((5, 1, -10)),
            ],
            8.1,
            (-0.15, -1, 0),
        )
        digit(
            [
                (-128, 21, 73),
                (-122, 35, 61),
                thumb + V((-6, 6, 27)),
                thumb + V((0, 1, 11)),
                thumb + V((0, 0, -4)),
            ],
            11.6,
            (1, 0.25, 0.0),
        )
    elif tool == "hem":
        # Four spreading pads flatten the cloth. The thumb glides around
        # its far edge before the lifting hand pulls it off the bench.
        lift = value
        for off, depth, extra, r, j in [
            (-14, -23, 0, 10.0, 0),
            (7, -27, 0, 10.1, 1),
            (29, -20, 3.8, 9.4, 2),
            (49, -5, 10.0, 8.65, 3),
        ]:
            z = r * 0.89 + extra + lift * (0.55 * j)
            point = V((off, depth + lift * (3 + j), z))
            joint = V((off + 7, 21 + j * 2.6, 43.0 + j * 0.5))
            digit(
                [
                    (off + 17, 46 + j, 49),
                    joint,
                    point + V((1, 22, 18)),
                    point + V((0, 10, 5)),
                    point,
                ],
                r,
                (0, -0.48, 1),
            )
        thumb = V((-14, 2 + 17 * sin(lift * 3.14159), 11.0 - 22.0 * lift))
        digit(
            [
                (30, 72, 43),
                (3, 64, 29),
                (-12, 43, 20.0 - lift * 16.0),
                (-16, 28, 14.0 - lift * 22.0),
                thumb,
            ],
            11.9,
            (-1, 0.1, 0.21),
        )
    elif tool == "needle":
        # The needle turns in the XZ plane. The thumb and forefinger meet
        # on its two sides with a narrow gap that follows the steel.
        release = 1.0 - value
        digit(
            [
                (-76, 17, 57),
                (-51, 1, 48),
                (-31, -15, 27),
                (-14, -16, 9),
                (0, -10.2 - 8.0 * release, 0),
            ],
            9.84,
            (0.071, -0.88, 0.51),
        )
        digit(
            [
                (-92, 48, 51),
                (-65, 49, 44),
                (-42, 34, 22),
                (-18, 22, 8),
                (0, 11.57 + 9.0 * release, 0.63),
            ],
            11.86,
            (0, 0.8, 0.6),
        )
        for j in range(3):
            a = -73 - 17.7 * j
            digit(
                [
                    (a, 17, 59 - 2 * j),
                    (a + 4, -3 - j * 3, 47 - j),
                    (a + 14, -19 - 0.82 * j, 31 + j),
                    (a + 20, -17 + j, 15 + j * 3.7),
                    (a + 14 - 3 * j, -2 + j, 11 + j * 4.6),
                ],
                9.34 - 0.52 * j,
            )
    else:
        raise ValueError(tool)
