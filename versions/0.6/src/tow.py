"""S05 · Four trackers. One towline with changing curvature is driven by the
mast and shoulder positions. The release/landing is a narrative interpolation.
The same gait drives the arms, shoes, short harnesses and rope attachments.
"""

from figure import *
from stride import pair, rhythm
from functools import lru_cache

TEAM = 4
SPEED = 1.142
OFFSETS = (0, 0.107, 0.227, 0.381)
SPACING = (0, 1.634, 3.178, 4.817)
PERIOD = (24, 23, 25, 24)
VARY = (0.043, -0.051, 0.003, -0.077)
WORK = between(-0.125, 18, 2) + between(18.5, 27, 9)
Z = V((0, 0, 1))
R = Matrix.Rotation(pi / 2, 3, "Z")


def advance(t):
    # Integrate a linear deceleration at the end of the pull.
    elapsed = min(t, 14.75)
    return elapsed - max(0, elapsed - 12.25) ** 2 / 5.0


@lru_cache(None)
def tracker(i, t):
    a = advance(t)
    y = -34.911 + SPEED * a + SPACING[i]
    x = 19.895 + VARY[i] - 0.643 * smooth(y, -23.4, -20.9)
    origin = V((x, y, H + 0.001))
    weight = 1 - smooth(t, 13.15 + OFFSETS[i], 15.8 + OFFSETS[i])
    effort = 1 - smooth(t, 12.25, 14.75)
    beat = a * FPS / PERIOD[i] + OFFSETS[i]
    h, dy, c, w = rhythm(beat)
    hips = V((-0.037 * weight, dy * effort, 0.834 + (h - 0.834) * effort - 0.046 * weight))
    lean = 0.089 + (0.656 + 0.075 * w - 0.031 * i) * weight + 0.027 * sin(t + i)
    bend = Euler((0.062 + 0.049 * c * effort, lean, -0.097 - 0.078 * w))
    m = bend.to_matrix()
    loc = hips + m @ V((0.007, 0.184, 0.488))
    # Shoulder pad and the pull loop lead to the common line down the water side.
    anchor = loc + V((-0.118, 0.191, 0.055 - 0.117 * (1 - weight)))
    p = anchor + V((0.219, -0.014, -0.044))
    hands = {
        1: hold(p, (1, 0, -0.119)),
        -1: hand(
            hips
            + V(
                (
                    0.326 * weight + 0.133 + 0.258 * c * effort,
                    -0.247 - 0.081 * weight,
                    -0.092 + 0.143 * (0.5 + 0.5 * c) * effort,
                )
            )
        ),
    }
    feet = pair(beat, SPEED * PERIOD[i] / FPS, 0.117)
    for s, (dx, lat, dz, pitch) in feet.items():
        feet[s] = mix(-0.092 * s, dx, effort), lat, dz * effort, pitch * effort
    head = (
        0.051 * w,
        0.073 + 0.146 * weight + 0.048 * c - 0.213 * ramp(t, 7.42, 8.39, 9.17, 10.57) * (i == 3),
        0.197
        + 0.095 * w
        + 0.884 * smooth(t, 13.5 + i * 0.37, 16.7 + i * 0.37)
        + 0.772 * ramp(t, 7.46, 8.52, 9.17, 10.54) * (i == 3),
    )
    return origin, dict(hips=hips, lean=bend, nod=head, hands=hands, feet=feet), m, anchor, p


def harness(i, t):
    _, pose, m, hook, hand = tracker(i, t)

    def local(x, y, z):
        return pose["hips"] + m @ V((x, y, z))

    g = Mesh()
    trace = [
        local(x, y, z)
        for x, y, z in (
            (-0.132, 0.018, 0.188),
            (-0.133, 0.12, 0.365),
            (-0.085, 0.153, 0.486),
            (0, 0.157, 0.522),
            (0.072, 0.152, 0.488),
            (0.143, 0.102, 0.417),
            (0.164, 0.039, 0.324),
            (0.145, -0.076, 0.193),
        )
    ]
    rows = []
    for k in range(len(trace)):
        c = trace[k]
        across = m @ V((0, 0.039, 0.002))
        rows.append([c - across, c + across])
    g.shell(rows, STRAW[1], True)
    for j in (0, 1):
        g.cord([r[j] for r in rows], 0.009, LINE, 6)
    g.cord([trace[1], trace[2], hook, trace[4]], 0.014, LINE, 6)
    g.hoop(hook, (0, 1, -0.12), 0.047, 0.012, BRONZE, 12)
    return g


def link(i, t):
    origin, _, m, hook, grip = tracker(i, t)
    return origin + R @ hook, origin + R @ grip


def cable(t):
    base = link(0, t)[0]
    start = root_matrix(min(14.01, t)) @ V(spar(min(14.01, t), 0.955, 0.126, 0.113))
    u = max(0, t - 14.01)
    gather = smooth(u, 1.53, 9.5)
    flight = min(u, 1.55)
    start.x += 3.01 * flight + 0.691 * flight**2
    start.y += 0.452 * flight
    start.z = max(0.024, start.z - 0.44 * flight - 4.905 * flight**2)
    end = base + V((-0.278, -0.447, -0.305))
    start = mix(start, end, gather)
    points_out = []
    for v in points(0, 1, 46):
        p = mix(start, base, v)
        # Haul in a wet end over the lip, keeping the free length out of the ground.
        p.z -= (
            sin(pi * v)
            * (0.446 + 0.111 * sin(t * 3.11) + 1.078 * smooth(u, 0.14, 1.22))
            * (1 - gather)
        )
        p.x += 0.073 * sin(pi * v) * sin(t * 2.1 + v * 7.1)
        # Recover the end on the upstream side of the landing. The
        # revetment projects into the water beyond the earth profile.
        lip = bank(p.y, 1)
        ground = smooth(p.x, lip - 2.021, lip - 0.819)
        p.z = max(p.z, 0.037 + (H + 0.174) * ground)
        points_out.append(p)
    # At the bank, loop the recovered end against the nearest yoke.
    for k in range(TEAM):
        a, b = link(k, t)
        points_out.append(b)
        if k < TEAM - 1:
            c = link(k + 1, t)[0]
            points_out.extend(sag(b, c, 0.038 + 0.191 * smooth(u, 1, 3), 10)[1:])
    p = points_out[-1]
    for step in (1, 2, 3, 4, 5, 6, 7):
        f = step / 7
        points_out.append(p + V((-0.012 * f, 0.172 * sin(f * 2.24), -0.277 * f * f)))
    return points_out


def coil(t):
    g = Mesh()
    n = 11
    v = smooth(t, 14.18, 23.51)
    r = 0.017 + 0.244 * v
    h = link(0, t)[0]
    track = [
        h + V((-0.118 * k * v, r * sin(tau * k * n), r * (cos(tau * k * n) - 1)))
        for k in points(0, 1, 207)
    ]
    g.cord(track, 0.004 + 0.009 * v, HEMP, 6)
    return g


def build():
    section("43  岸上牵缆   •   Towpath")
    for i in range(TEAM):
        q = human(
            101 + i,
            angle=pi / 2,
            name="牵纤",
            hat=("scarf", "straw", "hair", "scarf")[i],
            beard=(2, 1, 0, 1)[i],
            role="tow",
            dye=DYE[(0, 1, 11, 12)[i]],
            pose=lambda t: tracker(i, t)[1],
            frames=WORK,
            fine=True,
            emotion=1,
        )
        animate(q, WORK, lambda t: (tracker(i, t)[0], None))
        shape_sequence("肩襻 · yoke", q, WORK, lambda t: harness(i, t))
    moving_cord("长纤 · towline", None, WORK, cable, 0.024, LINE, 8)
    shape_sequence("收纤 · coiled line", None, WORK, coil)
