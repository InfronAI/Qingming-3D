"""The people at the rail and two rescue lines, inspired by S02, R04 and V01."""

from figure import *
from arch import RAIL
import junk

LINES = [(-0.372, 27.145, 0.625), (-5.21, 28.08, -0.32)]


def stance(x, side, y=3.78):
    # Face the water. Lateral local coordinates map onto the sloping street.
    feet = {
        j: (
            0.052 * j,
            j * 0.145,
            deck(x - j * 0.145 * side) - deck(x),
            0,
            atan2(-side * slope(x - j * 0.145 * side), 1),
        )
        for j in (-1, 1)
    }
    return (x, y * side, deck(x)), side * pi / 2, feet


def railing(x, s, dy):
    return hold((0.402, dy, deck(x - s * dy) - deck(x) + 0.821), (0, 1.0, -s * slope(x - s * dy)))


def opinion(idx, x, side, style, lead=0.0, featured=False):
    p, r, feet = stance(x, side)
    start = 16.24 + lead if side < 0 else 45.12 + lead
    finish = 41 + lead if side < 0 else 57.69 + lead

    def action(t):
        active = ramp(t, start, start + 2.12, finish, finish + 1.85)
        m = sin(t * 1.4 + idx)
        beat = sin(t * 3.2 + 0.42 * idx)
        point_at = ramp(t, start + 1.02, start + 1.88, finish - 1.2, finish - 0.19)
        w = active
        b = -0.315 if style % 3 == 1 else 0.21
        v = 1 if b < 0 else -1
        h = {v: railing(x, side, 0.175 * v)}
        if style % 3 == 2:
            h[-v] = railing(x, side, -v * 0.206)
        elif style % 3 == 0:
            h[-v] = hand(
                (0.324 + 0.247 * w, (0.247 + 0.158 * w) * (-v), 1.014 + (0.485 + 0.122 * beat) * w)
            )
        else:
            h[-v] = point(
                (
                    0.317 + (0.438 + 0.046 * beat) * point_at,
                    b + 0.082 * m * w,
                    1.069 + (0.062 + 0.078 * beat) * w,
                ),
                (0.76, -0.451, -0.58 + 0.12 * m),
            )
        if idx==86:
            # Reply to the hand raised below. Keep her other hand on the rail.
            wave = ramp(t,56.06,56.981,58.25,59.17)
            beat_2 = sin((t-57.02)*9.69)
            h[1]=(mix(h[1][0],V((.491,.367+.156*beat_2,1.585+.069*cos(9.69*(t-57.02)))),wave),
                  'loose',V((.311,.519*beat_2,1.)) if wave>.25 else None)
        if idx==59:
            mark=ramp(t,19.51,20.32,21.25,22.07)
            h[-1]=point(mix(h[-1][0],V((.709,-.294,1.321)),mark),
                 mix(V(h[-1][2]),V((.891,.111,-.148)),mark))
        return dict(
            hips=(-0.035 + 0.049 * w, 0, 0.813 - 0.038 * w + 0.007 * m),
            lean=(0.038 * m, 0.265 + w * (0.41 + 0.091 * m), 0.104 * m),
            nod=(0.035 * beat, 0.094 + 0.642 * active + 0.088 * beat, 0.482 * m - 0.302 * w),
            hands=h,
            feet=feet,
        )

    frames = between(start - 1, finish + 3, 5 if featured else 13)
    if idx in (86,59):
        frames=sorted(set(frames+(between(56.,59.78,2) if idx==86 else between(19.,22.75,2))))
    hats = ("cap", "scarf", "hair", "bun", "straw", "cap")
    return human(
        idx,
        p,
        r,
        name="探身" if side < 0 else "目送",
        hat={
            59: "cap",
            60: "straw",
            61: "double",
            62: "scarf",
            83: "straw",
            85: "cap",
            86: "bun",
        }.get(idx, hats[idx % 6]),
        beard={59: 2, 60: 0, 61: 0, 62: 1, 83: 1, 85: 1, 86: 0}.get(idx),
        role="robe" if idx % 4 == 0 else "street",
        dye=DYE[{60: 2, 61: 12, 62: 0, 86: 11, 84: 3, 85: 9}.get(idx, (idx * 5) % 14)],
        pose=action,
        emotion=1,
        frames=frames,
        fine=featured or abs(x) < 2.4,
    )


def toss(t, x, release, drift):
    u = t - release
    notice = ramp(u, -7, -4.1, 14.2, 16.4)
    ready = ramp(u, -1.23, -0.29, -0.27, 0.21)
    cast = ramp(u, -0.28, 0.125, 0.31, 1.04)
    recoil = ramp(u, 4.893, 6.121, 9.016, 9.746)
    swing = sin(5.3 * (u - 10)) * recoil
    lean = 0.31 + 0.208 * notice + 0.175 * cast - 0.22 * ready - 0.142 * recoil + 0.045 * swing
    h = V((-0.021 + 0.054 * cast, 0, 0.819 - 0.044 * notice - 0.03 * cast + 0.01 * swing))
    # Local +X points upstream. Lateral -Y points west.
    center = V(
        (
            0.466 + 0.088 * notice - 0.24 * ready + 0.203 * cast - 0.096 * recoil + 0.059 * swing,
            -0.150 - 0.095 * ready + 0.051 * cast,
            1.021 + 0.056 * notice + 0.298 * ready + 0.158 * cast + 0.049 * swing,
        )
    )
    global_hand = V((x + center.y, -3.78 - center.x, deck(x) + center.z))
    return center, global_hand, h, lean, notice, swing


def paid(t, release):
    u = t - release
    fall = clamp((u + 0.026) / 1.13) ** 2
    recover = smooth(u, 4.966, 9.537)
    return fall * (1 - recover)


def line_model(t, x, release, drift):
    center, top, *_ = toss(t, x, release, drift)
    u = t - release
    extend = paid(t, release)
    # A loop unrolls from the thrown end and settles below the rail. The
    # remaining turns at the wrist shorten as the free length increases.
    g = Mesh()
    radius = 0.146 - 0.071 * extend
    turns = 1.05 + 4.75 * (1 - extend)
    tail = []
    for q in points(0, 1, 120):
        a = -q * tau * turns
        tail.append(
            top
            + V((radius * sin(a), -0.075 * q - 0.018 * sin(a), radius * (cos(a) - 1) - 0.107 * q))
        )
    g.cord(tail, 0.017, LINE, n=6)
    z0 = deck(x) + 1.065
    depth = 0.507 + (z0 - 1.00) * extend
    breeze = 0.21 * sin(3.1 * u) + 0.107 * sin(5.1 * u + 0.4)
    out = 0.052 + smooth(u, -0.22, 0.07) * (0.531 + 0.866 * exp(-max(0, u - 0.55) * 0.5)) * (
        1 - smooth(u, 7.3, 9.41)
    )
    end = top + V((extend * (drift + breeze), -out - 0.146 * extend, -depth))
    pts = []
    for q in points(0, 1, 40):
        a = mix(top, end, q)
        a.y -= 0.148 * sin(pi * q) * extend + 0.227 * min(1, q * 5) * ramp(
            u, -0.225, 0.05, 8.12, 9.721
        )
        a.x += 0.073 * sin(5.44 * q + u * 1.77) * extend * sin(pi * q)
        pts.append(a)
    g.cord(pts, 0.0185, HEMP, n=7)
    end = pts[-1]
    g.tube(end + V((0, 0, 0.069)), end - V((0, 0, 0.028)), 0.043, LINE, n=10)
    # Knotted eye at the end of the dropped line.
    ring = end - V((0, 0, 0.161))
    g.cord(
        [ring + V((0.072 * sin(a), 0.032 * sin(a), 0.15 * cos(a))) for a in points(0, tau, 20)],
        0.018,
        HEMP,
        n=7,
    )
    return g


def ropes():
    section("42  抛索   •   Lines from the bridge")
    for i, (x, release, drift) in enumerate(LINES):
        p, r, feet = stance(x, -1)

        def at(t):
            palm, top, hips, lean, w, swing = toss(t, x, release, drift)
            return dict(
                hips=hips,
                lean=(0.065, lean, -0.151),
                nod=(0, 0.08 + 0.696 * w + 0.068 * swing, -0.18 + 0.18 * sin(t)),
                feet=feet,
                hands={1: railing(x, -1, 0.165), -1: hold(palm, (0, 0, -1))},
            )

        frames = sorted(
            set(between(release - 8, release + 17, 6) + between(release - 1.28, release + 1.33, 2))
        )
        human(
            92 + i,
            p,
            r,
            name="递绳",
            role="street",
            pose=at,
            frames=frames,
            dye=DYE[5 + i * 5],
            hat="scarf",
            beard=i,
            fine=True,
            emotion=1,
        )
        o = shape_sequence(
            f"垂绳 {i + 1} · running coil", None, frames, lambda t: line_model(t, x, release, drift)
        )
        o["release"] = release
        o["onset"] = release - 0.28


def onlookers():
    section("41  倚栏   •   Onlookers")
    for i, x in enumerate(
        (-7.85, -6.49, -4.17, -3.264, -1.53, 0.583, 1.531, 2.631, 3.644, 4.61, 5.522, 7.18, 8.316)
    ):
        if i in (5, 6, 7, 8):
            opinion(54 + i, x, -1, [1, 2, 0, 2][i - 5], 0.34 * (i - 4), True)
        else:
            opinion(140 + i, x, -1, i, 0.62 * (i % 5), i == 4)
    for i, x in enumerate((-6.8, -5.31, -3.236, -2.19, -0.783, 0.174, 1.314, 2.42, 4.16, 6.49)):
        opinion(80 + i, x, 1, 1 if i in (3, 4) else i, 0.403 * (i % 4), i in (3, 5, 6))
    ropes()
