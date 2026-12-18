"""Pole, block and steering actions on the moving deck. Times in seconds."""

from figure import *
import junk as boat

LENGTH_POLE = 5.94
LEAD = V((-0.715, 4.889, boat.FORE))
HAUL = V((-0.614, 2.992, boat.FORE))


def zturn(a):
    return Matrix.Rotation(a, 3, "Z")


@lru_cache(None)
def rod_pose(t):
    force = ramp(t, 22, 27.6, 30.7, 35.2)
    beat = 0.018 * sin(t * 4)
    bearing = root_matrix(t).inverted() @ V(SOCKET)
    # The worker turns into the push. Keep the shaft diagonally across both
    # palms in front of the shoulders as the deck yaws beneath him.
    before = V((-0.29, 0.81, 0.382 + 0.077 * sin(0.72 * t))).normalized()
    after = V((-0.831, 0.656, -0.423)).normalized()
    twist = 0.982
    lift = V(
        (
            0.385 + beat + 0.041 * force,
            0.013,
            1.088 + 0.125 * ramp(t, 16, 21, 33, 41) + force * 0.046 + beat,
        )
    )
    d = before
    for _ in range(9):
        facing = atan2(d.y, d.x) + twist
        center = LEAD + zturn(facing) @ lift
        diff = bearing - center
        aim = mix(before, diff.normalized(), smooth(t, 20, 27.45))
        d = mix(aim, after, smooth(t, 31.47, 35.16)).normalized()
    w = smooth(t, 21, 27.35) * (1 - smooth(t, 31.37, 32.74))
    reach = mix(4.781, min(diff.length, 5.703), w)
    # Draw the ferrule free along the shaft before swinging it across the
    # second, hanging line. Keep both grips clear of the butt throughout.
    reach -= 0.686 * ramp(t, 31.35, 32.21, 33.29, 35.68)
    tip = center + d * reach
    return tip - d * LENGTH_POLE, tip, center, d, facing


def pole(root):
    g = Mesh()
    g.tube((0, 0, 0), (0, 0, LENGTH_POLE), 0.034, BAMBOO, 0.027, n=14, smooth=True)
    for h in points(0.31, LENGTH_POLE - 0.12, 18):
        g.tube((0, 0, h), (0, 0, h + 0.019), 0.038 - 0.006 * h / LENGTH_POLE, LINE, n=12)
    g.tube((0, 0, LENGTH_POLE - 0.107), (0, 0, LENGTH_POLE - 0.006), 0.033, IRON, n=12)
    g.ball((0, 0, LENGTH_POLE), (0.033, 0.033, 0.033), IRON, 12, 8)
    o = g.out("抵篙 · quant", parent=root)
    frames = sorted(set(samples(1, LAST, 5) + between(24, 36, 2)))
    animate(o, frames, lambda t: (rod_pose(t)[0], align(*rod_pose(t)[:2])))
    o["length"] = LENGTH_POLE
    o["lands_s"] = [27.5, 31.35]

    def push(t):
        _, _, p, d, facing = rod_pose(t)
        inv = zturn(-facing)
        d = inv @ d
        p = inv @ (p - LEAD)
        w = ramp(t, 21, 26.9, 30.72, 35.2)
        v = sin(1.43 * t)
        # A four-point pivot. Leave one sole planted while stepping round it.
        # During the push, both soles stay in the same place on the boat.
        feet = {}
        for side, x, y, j in ((1, 0.212, 0.104, 1), (-1, -0.141, -0.146, 0)):
            a = clamp((t - 23.44 - 0.826 * j) / 0.735)
            b = clamp((t - 32.81 - 0.833 * j) / 0.682)
            phi = mix(mix(rod_pose(19)[4], rod_pose(29)[4], smooth(a)), rod_pose(36)[4], smooth(b))
            yaw = phi - facing
            px, py, _ = zturn(yaw) @ V((x, y, 0))
            h = 0.052 * (sin(pi * a) ** 2 + sin(pi * b) ** 2)
            feet[side] = (px, py, h, 0, 0, yaw)
        return dict(
            hips=(-0.041 - 0.079 * w + 0.021 * v, 0, 0.829 - 0.076 * w + 0.005 * v),
            lean=(0, 0.134 + 0.318 * w + 0.039 * v, 0.055),
            nod=(0, 0.094 - 0.42 * ramp(t, 17, 23, 31, 36), -0.71 + 0.096 * sin(1.7 * t)),
            feet=feet,
            hands={1: hold(p - 0.212 * d, d), -1: hold(p + 0.189 * d, d)},
        )

    worker = human(
        11,
        LEAD,
        pi / 2,
        root,
        name="抵篙",
        dye=DYE[1],
        hat="scarf",
        beard=1,
        role="deck",
        pose=push,
        frames=frames,
        emotion=1,
    )
    animate(worker, frames, lambda t: (None, (0, 0, rod_pose(t)[4])))
    print(
        "Pole at crossbeam",
        [(t, round((rod_pose(t)[1] - rod_pose(t)[2]).length, 3)) for t in (26, 27.5, 29, 31, 32)],
        flush=True,
    )


def haul_points(t, side):
    origin = HAUL.copy()
    origin.x = abs(origin.x) * side
    t0 = t - 0.167 * (side > 0)
    w = ramp(t0, 17, 21, 42.18, 44.8)
    k = (t0 + 0.12) * tau / 2.22
    pull = 0.5 - 0.5 * cos(k)
    val = mix(0.49, pull, w)
    a = origin + V((0.060 * side, -0.48 + 0.29 * val, 0.837 + 0.22 * val))
    b = origin + V((-0.112 * side, -0.286 + 0.26 * val, 1.015 + 0.21 * val))
    return origin, a, b, val


def haulers(root):
    frames = between(15, 46, 4)
    for s in (-1, 1):

        def ropes(t):
            p, a, b, _ = haul_points(t, s)
            return [
                V((s * 0.619, 2.4, 2.397)),
                a,
                b,
                b + V((0.122 * s, 0.107, -0.178)),
                p + V((s * 0.245, 0.254, 0.462)),
                p + V((s * 0.268, 0.218, 0.041)),
                p + V((s * 0.29, 0.364, 0.025)),
            ]

        moving_cord("牵索 · working fall", root, frames, ropes, 0.019, LINE, n=7)

        def haul(t):
            p, a, b, u = haul_points(t, s)
            v = 0.707 - u
            dir = zturn(pi / 2)
            return dict(
                hips=(-0.039 - 0.055 * u, 0.021 * s, 0.719 + 0.099 * u),
                lean=(0.048 * s, 0.47 - 0.56 * u, 0.08 * s),
                nod=(0, 0.255 + 0.103 * v - 0.56 * ramp(t, 35, 38, 42, 44), -0.19 * s),
                feet={-s: (0.168, s * -0.13, 0, 0), s: (-0.213, 0.131 * s, 0, 0)},
                hands={
                    -s: hold(dir @ (a - p), dir @ (a - b)),
                    s: hold(dir @ (b - p), dir @ (a - b)),
                },
            )

        human(
            24 + (s > 0),
            haul_points(0, s)[0],
            -pi / 2,
            root,
            name="绞绳人",
            dye=DYE[0 if s < 0 else 7],
            trim=DYE[7 if s < 0 else 8],
            hat="scarf" if s < 0 else "hair",
            beard=2 if s < 0 else 0,
            role="deck",
            pose=haul,
            frames=frames,
            emotion=1,
        )
        g = Mesh()
        boat.coil(g, (s * 0.864, 3.51, boat.FORE + 0.021), 0.209, 5, 0.015, LINE)
        g.out("回绳", parent=root)


def lookout(root):
    # One planted sole through each half turn. He looks back toward
    # the occupied rail after clearing the span, then faces downstream.
    frames = sorted(set(between(12, 52, 6)+between(22.1,26.28,2)+between(51.76,59.7,2)))
    def pivot(t):
        return 1.566 * ramp(t,52.12,53.24,56.55,57.67)
    def plant(t,side):
        base=V((.174,.186,0)) if side>0 else V((-.151,-.165,0))
        shift=.54 if side<0 else 0
        k=ramp(t,52.1+shift,52.64+shift,57.08-shift,57.62-shift)
        angle=1.566*k-pivot(t)
        v=Matrix.Rotation(angle,3,'Z')@base
        return (v.x,v.y,.056*sin(pi*k),-.057*sin(2*pi*k),0,angle)

    def signal(t):
        u = ramp(t, 15.24, 19.24, 34.5, 36.8)
        d = ramp(t, 24, 26.8, 36.3, 38)
        w = ramp(t, 34, 37.3, 43.4, 47)
        a = t * tau / 2.7
        p = V((0.149 + 0.362 * u, 0.236 + 0.186 * u, 0.779 + 0.501 * u + 0.041 * sin(a)))
        q = V((0.23 + 0.131 * u, -0.25 - 0.110 * u, 0.815 + 0.487 * u - 0.178 * d + 0.035 * cos(a)))
        rot = 0.058 + 0.17 * sin(t * 0.88) + 0.247 * d
        hail = ramp(t,22.86,23.44,23.98,24.61)
        show = ramp(t,23.68,24.43,25.36,25.98)
        turn = ramp(t,52.04,52.98,56.39,57.44)
        wave = ramp(t,52.86,53.62,55.94,56.74)
        beat = sin(7.7*(t-53.52))
        weight = ramp(t,52.04,52.49,52.59,53.0)-ramp(t,52.63,52.99,53.11,53.37)
        p=mix(p,V((.466,.312,1.135)),show)
        q=mix(q,V((.297,-.31,1.739+.063*sin(8.81*t))),hail)
        p=mix(p,V((.008+.136*beat,.469-.044*beat,1.693+.052*cos(7.7*(t-53.52)))),wave)
        q=mix(q,V((.421,-.068,.936)),turn)
        rot=mix(rot,.536+.06*beat,turn)
        finger=mix(V((.786,.37,.08*u-.16*d)),V((.861,.116,-.501)),show)
        return dict(
            hips=(-0.046 - 0.059 * u, -.054*weight, 0.826 - 0.102 * d - 0.059 * w-.029*abs(weight)),
            lean=(.033*wave*beat, 0.116 + 0.404 * d + 0.06 * u + 0.18 * w-.072*turn, rot),
            nod=(0.048, -0.416 * u + 0.184 * d + 0.38 * w, 0.3 + 0.32 * sin(1.1 * t)),
            feet={s:plant(t,s) for s in (-1,1)},
            hands={1: (p,'loose',V((.113+.54*beat,.212,1.))) if wave>.29 else point(p,finger),
                   -1: (q,'loose',V((.356,-.087,1))) if hail>.25 else hand(q)},
        )

    pilot = human(
        6,
        (0.172, 6.598, boat.HEAD),
        pi / 2 + 0.32,
        root,
        name="船头领航",
        dye=DYE[11],
        hat="scarf",
        role="deck",
        beard=0,
        pose=signal,
        frames=frames,
        emotion=2,
    )

    for f in between(51.86,58.,1):
        key(pilot,f,rotation_euler=(0.,0.,pi / 2 + .32+pivot(seconds(f))))
    linear(pilot)

    def wave(t):
        u = ramp(t, 16, 21, 33.5, 37.4)
        k = sin(3.21 * t)
        v = ramp(t, 32.6, 35.4, 40, 43.9)
        return dict(
            hips=(0, 0, 0.847 - 0.17 * v),
            lean=(-0.06, 0.16 + 0.47 * v, -0.18 * u),
            nod=(0, -0.307 * u + 0.35 * v, -0.406 + 0.3 * cos(1.6 * t)),
            hands={
                -1: hand((0.20 + 0.14 * u, -0.28 - 0.17 * u, 0.83 + (0.79 + 0.116 * k) * u)),
                1: hand((0.14 + 0.14 * v, 0.32, 0.89 + 0.20 * u - 0.28 * v)),
            },
        )

    human(
        18,
        (0.559, 4.854, boat.FORE),
        pi / 2 - 0.681,
        root,
        name="唤桥",
        dye=DYE[7],
        hat="cap",
        beard=0,
        role="deck",
        pose=wave,
        frames=frames,
    )


def build(root):
    section("32  船工   •   Deck hands")
    pole(root)
    haulers(root)
    lookout(root)
    sweeps(root)
    tiller(root)


# Four broad-bladed side sweeps. Each pivot and the worker's two grips derive
# from the same function. Blades enter steeply on the aft stroke and feather
# above the surface on the recovery.
OARS = [(-1, 3.096, 0.0), (-1, 5.073, -0.63), (1, 3.30, 0.145), (1, 5.201, -0.518)]
PERIOD = 2.75
BLADE = 2.712


def stroke(t, s, y, lag):
    phase = t * tau / PERIOD + lag
    rake = 0.691 + 0.235 * cos(phase)
    sweep = -0.417 * sin(phase)
    d = V((s * cos(rake) * cos(sweep), sin(sweep) * cos(rake), -sin(rake)))
    w = boat.lines(y)[0]
    pivot = V((s * (w + 0.394), y, boat.at(y) + 0.497))
    foot = V((s * (w - 0.40 + 0.041 * (y - 3)), y, boat.at(y)))
    return pivot, d, foot, phase


def sweeps(root):
    frames = between(0, PERIOD, 2)
    for i, (s, yy, lag) in enumerate(OARS):
        p, _, base, _ = stroke(0, s, yy, lag)
        rot = 0 if s > 0 else pi
        inv = zturn(-rot)
        w = boat.lines(yy)[0]
        g = Mesh()
        g.tube(
            (s * (w - 0.34), yy, p.z - 0.423),
            (s * (w + 0.47), yy, p.z - 0.423),
            0.063,
            FLAX[4],
            n=12,
        )
        g.tube(
            (s * (w + 0.006), yy, p.z - 0.536),
            (s * (w + 0.37), yy, p.z - 0.15),
            0.052,
            POST[2],
            n=10,
        )
        g.tube(p - V((0, 0, 0.514)), p + V((0, 0, 0.057)), 0.053, POST[1], n=12)
        for r in (0.077, 0.099):
            g.hoop(p, (0, 1, 0), r, 0.017, HEMP, n=14)
        g.out(f"橹架 {i + 1}", parent=root)
        g = Mesh()
        g.tube((0, 0, -0.986), (0, 0, 2.538), 0.037, PALE, 0.046, 14, True)
        g.tube((0, 0, -0.99), (0, 0, -0.948), 0.046, HEART, n=12)
        for z in (-0.14, -0.067, 0.024, 0.108, 1.74):
            g.tube((0, 0, z), (0, 0, z + 0.046), 0.05, LINE, n=12)
        blade = []
        for z, hw, hh in (
            (1.702, 0.041, 0.023),
            (1.855, 0.065, 0.03),
            (2.14, 0.148, 0.034),
            (2.59, 0.146, 0.029),
            (BLADE - 0.026, 0.129, 0.016),
            (BLADE, 0.058, 0.011),
        ):
            blade.append([(hw * cos(a), hh * sin(a), z) for a in points(0, tau, 14)[:-1]])
        g.rings(blade, FLAX[1])
        for j in (-1, 1):
            g.cord(
                [
                    (j * hw, 0, zz)
                    for zz, hw in (
                        (1.855, 0.065),
                        (2.14, 0.148),
                        (2.59, 0.146),
                        (BLADE - 0.026, 0.129),
                        (BLADE, 0.058),
                    )
                ],
                0.008,
                HEART,
            )
        o = g.out(f"船橹 {i + 1}  •  sweep", parent=root, p=p)
        o["pivot_local"] = p
        o["tip_z"] = BLADE

        # The feathered blade can cross the Euler branch cut twice on the
        # return. Bake the same direction used for its grips and water impact
        # at every exposure. Follow one continuous quaternion hemisphere.
        o.rotation_mode = "QUATERNION"
        previous = None
        for frame in between(0, PERIOD, 1):
            _, d, _, phase = stroke(seconds(frame), s, yy, lag)
            q = (outward(d).to_matrix() @ zturn(0.87 * smooth(-cos(phase), 0, 1))).to_quaternion()
            if previous is not None and previous.dot(q) < 0:
                q.negate()
            key(o, frame, rotation_quaternion=q)
            previous = q
        linear(o, True)

        def row(t):
            pivot, d, base, phase = stroke(t, s, yy, lag)
            f = inv @ d
            low = inv @ (pivot - base) - f * 0.54
            high = inv @ (pivot - base) - f * 0.737
            yards = 0.065 * sin(phase) * s
            return dict(
                hips=(-0.003, yards, 0.782 + 0.044 * cos(phase)),
                lean=(
                    -0.182 * sin(phase) * s,
                    0.244 - 0.126 * cos(phase) + 0.05 * sin(phase),
                    0.101 * cos(phase) * s,
                ),
                nod=(0, 0.181 + 0.286 * sin(phase + 0.81), 0.456 * s - 0.193 * sin(phase)),
                feet={1: (0.057, 0.174, 0.013 * s, 0), -1: (-0.048, -0.174, -0.012 * s, 0)},
                hands={1: hold(high, f), -1: hold(low, f)},
            )

        human(
            30 + i,
            base,
            rot,
            root,
            name="操橹",
            dye=DYE[[9, 7, 11, 3][i]],
            hat=["scarf", "hair", "cap", "scarf"][i],
            role="deck",
            pose=row,
            frames=frames,
            cycle=True,
            beard=(i + 1) % 3,
        )


def tiller(root):
    stand = V((-0.577, -7.15, boat.STERN))

    def steer(t):
        turn = zturn(boat.helm(t))

        def palm(y):
            handle = V((0, -8.55, 0)) + turn @ V((0, y, 2.846 - 0.315 * (y + 0.23) / 2.17))
            return hold(handle - stand, turn @ V((0, 1, -0.145)))

        x = sin(boat.helm(t))
        return dict(
            hips=(-0.018 - x * 0.41, 0, 0.744 - 0.073 * cos(t * 2) + 0.04 * x),
            feet={1: (0.156, 0.162, 0, 0), -1: (-0.111, -0.158, 0, 0)},
            lean=(-0.08, 0.421 - 0.683 * x, -0.18 + sin(t) * 0.12),
            nod=(0, 0.049, 0.714 + 0.46 * sin(0.72 * t)),
            hands={1: palm(1.65), -1: palm(1.282)},
        )

    human(
        36,
        stand,
        0,
        root,
        name="艄公",
        role="deck",
        dye=DYE[5],
        beard=3,
        hat="scarf",
        pose=steer,
        frames=samples(1, LAST, 7),
    )

    def guard(t):
        w = ramp(t, 29, 36, 41.5, 45)
        return dict(
            hips=(-0.068, 0, 0.817 - 0.126 * w),
            lean=(0, 0.17 + 0.451 * w, -0.11),
            nod=(
                0,
                -0.16 - 0.39 * ramp(t, 20, 29, 36.5, 40) + 0.263 * w,
                0.435 + 0.34 * cos(t * 1.74),
            ),
            feet={1: (0.182, 0.142, 0, 0), -1: (-0.194, -0.145, 0, 0)},
            hands={
                1: hand((0.19 + 0.237 * w, 0.288, 0.86 + 0.413 * w)),
                -1: hand((0.14 + 0.308 * w, -0.237, 0.91 + 0.38 * w)),
            },
        )

    human(
        40,
        (0.904, -7.064, boat.STERN),
        pi / 2 + 0.39,
        root,
        name="照桅",
        role="deck",
        dye=DYE[6],
        beard=1,
        hat="cap",
        pose=guard,
        frames=between(18, 50, 6),
    )
