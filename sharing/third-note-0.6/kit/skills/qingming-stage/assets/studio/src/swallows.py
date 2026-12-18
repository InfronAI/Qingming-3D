"""Two small swallows skim the foreground water and reappear beyond the
bridge. This is a film motif, not a species attribution for the painting.
Coordinates are metres, +Y is the beak. Wings have a leading edge, folded
primaries, delayed wrist, independent bank and a pale ventral patch.
"""

from kinetic import *
from paint import mat, BLACK

BACK = mat("Swallow · mantle", "23303a", 0.424)
FEATHER = mat("Swallow · flight feathers", "343539", 0.509)
THROAT = mat("Swallow · rufous", "92401e")
BREAST = mat("Swallow · flank", "edd6b7")

UPSTREAM = [
    (-1, -7.5, -71, 4.62),
    (0, -4.88, -62, 2.08),
    (1.32, -1.174, -50.78, 0.56),
    (2.69, -1.461, -38.02, 1.12),
    (3.88, -2.471, -27.31, 2.144),
    (5.1, -4.14, -16.004, 3.418),
    (6.5, -5.74, -7.28, 10.73),
    (7.1, -6.29, -3.65, 14.51),
]
DOWNSTREAM = [
    (63.5, 28.26, 12.412, 10.77),
    (65, 16.714, 12.769, 5.82),
    (66, 10.016, 11.86, 3.281),
    (67, 2.076, 10.391, 2.401),
    (68, -5.751, 12.302, 1.371),
    (69, -10.334, 19.97, 1.819),
    (70, -10.419, 28.853, 4.113),
    (71, -6.187, 35.374, 6.479),
]


def path(data, t, idx):
    u = t - 0.228 * idx
    p = V(curve(data, u))
    if idx:
        p += V((1.07 * cos(1.56 * u), -0.435 * sin(1.572 * u), 0.418 + 0.282 * sin(1.263 * u)))
    return p


def position(data, t, idx):
    pos = path(data, t, idx)
    p0 = path(data, t - 0.077, idx)
    p1 = path(data, t + 0.077, idx)
    vel = (p1 - p0) / 0.154
    acc = (p0 + p1 - 2 * pos) / (0.077**2)
    direction = vel.normalized()
    right = direction.cross(V((0, 0, 1))).normalized()
    lift = right.cross(direction)
    bank = clamp(atan2(acc.dot(right), max(4, acc.dot(lift) + 9.81)), -1.04, 1.04)
    orientation = axes(right, direction, lift) @ Matrix.Rotation(bank, 3, "Y")
    return pos, orientation.to_euler()


def wings(t, k):
    g = Mesh()
    phi = t * tau * (5.227 + 0.234 * k) + 0.47 * sin(5.047 * t) + k * 0.887
    stroke = 0.16 + 0.84 * ramp(sin(t * 4.301 + 1.9 * k), -0.977, -0.121, 1.07, 1.3)
    for s in (-1, 1):

        def section(u):
            flap = stroke * (sin(phi - 0.719 * u) * 0.778 + 0.184)
            dihedral = 0.172 + 0.046 * s * stroke
            angle = dihedral + flap
            dy = -0.016 * u - 0.064 * u**3 - 0.019 * stroke * cos(phi - 0.371 * u) * u
            fold = 1 - 0.21 * max(0, cos(phi - 0.81)) * stroke
            p = V(
                (
                    s * (0.011 + 0.181 * u * cos(angle) * fold),
                    0.028 + dy,
                    0.006 + 0.181 * u * sin(angle) * fold,
                )
            )
            return p

        rows = []
        for u in points(0, 1, 13):
            c = section(u)
            chord = 0.062 * (1 - u**1.762) + 0.0027
            tip = V((0, -chord, 0.176 * stroke * cos(phi - 0.759 * u) * chord))
            rows.append(
                [c + v * tip + V((0, 0, 0.071 * chord * sin(v * pi))) for v in (0, 0.2, 0.611, 1)]
            )
        g.shell(rows, BACK, True, reverse=s > 0)
        for j in range(7):
            i = 4 + j
            a, b = rows[i][2], rows[i + 1][2]
            tip = rows[i + 1][-1] + V((s * 0.011, -0.005, 0.001))
            g.shard(a, b, tip, rows[i][-1], FEATHER)
        yaw = 0.051 + 0.012 * cos(0.667 * phi)
        g.shard(
            (0, -0.028, 0),
            (0.015 * s, -0.027, 0),
            (s * yaw, -0.158, 0.001),
            (s * 0.008, -0.082, 0.002),
            BACK,
        )
    g.ball((0, 0, 0), (0.021, 0.061, 0.018), BACK, 12, 7)
    g.ball((0, 0.007, -0.009), (0.018, 0.043, 0.013), BREAST, 10, 7)
    g.ball((0, 0.047, 0.008), (0.019, 0.021, 0.017), BACK, 10, 7)
    g.ball((0, 0.052, -0.004), (0.017, 0.017, 0.009), THROAT, 8, 5)
    g.tube((0, 0.053, 0.008), (0, 0.085, 0.007), 0.008, BLACK, 0.0007, n=6)
    return g


def build():
    section("59  燕影   •   Flight")
    for n, (data, start, end) in enumerate(((UPSTREAM, 0, 6.81), (DOWNSTREAM, 64.144, 70.079))):
        for i in (0, 1):
            keys = between(start, end, 1)
            ob = shape_sequence(f"燕 {1 + n * 2 + i} · swallow", None, keys, lambda t: wings(t, i))
            animate(ob, keys, lambda t: position(data, t, i))
            for f, visible in (
                (keys[0] - 1, False),
                (keys[0], True),
                (keys[-1], True),
                (keys[-1] + 1, False),
            ):
                key(ob, f, hide_render=not visible, hide_viewport=not visible)
