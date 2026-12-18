"""A pair of woven polygonal arches over a pier-free channel.

R07 provides the counts, estimates and topology. The crown and bearings below
are a filmed interpretation. Member axes are solved from contact radii.
"""

from form import *
from paint import *

FOOT, RIDGE = 0.82, 5.44
R = B["log"] / 2
T = B["cross_log"] / 2
D = R + T
RAIL = 4.18
N = 34


def solve():
    # Equal lengths on the three-segment system. The four-segment system
    # crosses it twice on each side. The five perpendicular beams sit BETWEEN.
    i = (sqrt(4 * L * L + 3 * (RIDGE - FOOT) ** 2) - L) / 3
    b = (RIDGE - FOOT) / (L - i)

    def at(x):
        low = FOOT + b * (L - x)
        z = low
        for _ in range(18):
            z = low + D * (hypot(1, b) + hypot(1, (z - FOOT) / (L - x)))
        crown = RIDGE + D * 2
        for _ in range(12):
            crown = RIDGE + D * (1 + hypot(1, (crown - z) / x))
        pitch = (crown - z) / x
        return crown - pitch * i + D * (1 + hypot(1, pitch)) - RIDGE, z, crown, low + D * hypot(1, b)

    a, c = 6.0, 8.7
    for _ in range(60):
        m = (a + c) / 2
        if at(m)[0] > 0:
            a = m
        else:
            c = m
    _, z, crown, outer = at(m)
    return (
        ((-L, FOOT), (-m, z), (0, crown), (m, z), (L, FOOT)),
        ((-L, FOOT), (-i, RIDGE), (i, RIDGE), (L, FOOT)),
        ((-m, outer), (-i, RIDGE - D), (0, RIDGE + D), (i, RIDGE - D), (m, outer)),
    )


FOUR, THREE, TIES = solve()


def upper(x):
    def top(nodes):
        for (a, za), (b, zb) in zip(nodes, nodes[1:]):
            if a - 0.0002 <= x <= b + 0.0002:
                return mix(za, zb, (x - a) / (b - a)) + R * hypot(1, (zb - za) / (b - a))
        return 0

    return max(top(FOUR), top(THREE))


def rib(group, xy, idx):
    g = Mesh()
    y = (idx - 10) * B["pitch"]
    for j, ((a, z), (b, w)) in enumerate(zip(xy, xy[1:])):
        p, q = V((a, y, z)), V((b, y, w))
        direction = (q - p).normalized()
        color = FLAX[(idx + 3 * j) % len(FLAX)]
        # A short tenon beyond the bearing lets the tips meet above each crossing.
        p -= direction * (0.07 if j else 0.20)
        q += direction * (0.07 if j < len(xy) - 2 else 0.20)
        g.tube(p, q, R, color, n=16, smooth=True)
        for e, s in ((p, 1), (q, -1)):
            if abs(e.x) < L:
                g.tube(
                    e + 0.124 * s * direction,
                    e + 0.168 * s * direction,
                    R + 0.009,
                    HEART,
                    n=16,
                    smooth=True,
                )
                g.tube(e + 0.169 * s * direction, e + 0.176 * s * direction, R + 0.007, BRONZE, n=16)
    o = g.out(f"{group} 折梁 · rib {idx + 1:02}")
    o["system"] = group
    o["row"] = idx + 1
    o["axis_xz"] = [v for pt in xy for v in pt]
    return o


def boss(g, p, side, d=0.12):
    x, y, z = p
    a = V((0, side, 0))
    p = V(p)
    g.tube(p - 0.012 * a, p + 0.027 * a, d, IRON, n=12)
    g.tube(p + 0.028 * a, p + 0.052 * a, 0.65 * d, BRONZE, n=12)
    g.ball(p + 0.047 * a, (d * 0.42, d * 0.29, d * 0.42), BRASS, 10, 5)


def structure():
    section("10  贯木拱   •   11 × 4  +  10 × 3")
    for idx in range(21):
        rib(4 if idx % 2 == 0 else 3, FOUR if idx % 2 == 0 else THREE, idx)
    for j, (x, z) in enumerate(TIES):
        g = Mesh()
        g.tube((x, -4.63, z), (x, 4.63, z), T, TEAK[(j + 2) % 6], n=20, smooth=True)
        for s in (-1, 1):
            for d in (4.42, 4.57):
                g.tube((x, s * (d - 0.035), z), (x, s * (d + 0.035), z), T + 0.012, IRON, n=16)
            g.tube((x, s * 4.62, z), (x, s * 4.642, z), T * 0.88, PINE, n=18)
            boss(g, (x, s * 4.645, z), s, 0.092)
        o = g.out(f"贯木 {j + 1:02} · transverse bearing")
        o["tie_xz"] = (x, z)
    section("11  桥台与牵道   •   Abutments")
    for s in (-1, 1):
        g = Mesh()
        for k in range(4):
            for j in range(8):
                y = (j - 3.5) * 1.42
                g.box(
                    (s * (9.99 + 0.03 * k), y, 0.174 + 0.32 * (k - 2)),
                    (1.20, 1.408, 0.31),
                    rng.choice(STONE),
                )
        g.box((s * 10.02, 0, 0.572), (1.52, 10.4, 0.18), STONE[3])
        g.tube((s * 9.71, -4.65, 0.735), (s * 9.71, 4.65, 0.735), 0.205, HEART, n=16)
        # A walking ledge, visible under the bridge in S02.
        for j in range(13):
            y = (j - 6) * 1.1
            g.box((s * 9.00, y, 0.035), (0.98, 1.09, 0.57), STONE[(j + 1) % 6])
            g.box((s * 9.00, y, 0.352), (1.05, 1.092, 0.112), STONE[(j + 4) % 6])
            if abs(y) > 5.4:
                g.box((s * (9.9 + 0.07 * (j % 2)), y, 0.75), (1.18, 1.08, 0.5), rng.choice(STONE))
        for j in range(10):
            y = (j - 4.5) * 1.4
            g.tube((s * 8.58, y, -0.27), (s * 8.58, y, 0.94), 0.056, POST[1], n=9)
        for z in (0.63, 0.865):
            g.box((s * 8.58, 0, z), (0.084, 12.6, 0.064), TEAK[3])
        g.out(("东" if s > 0 else "西") + " · 石座与纤道", bevel=0.009)
    section("12  桥面与垫木   •   Deck")
    g = Mesh()
    # Transverse sleepers and upright bearers, cut back at the ribs.
    for x in points(-9.22, 9.22, 30):
        base = upper(x) - 0.035
        height = deck(x) - 0.26
        if height - base > 0.065:
            g.box((x, 0, height - 0.08), (0.17, 8.94, 0.16), TEAK[int(abs(x) * 6) % 6])
        if height - base > 0.19:
            for y in (-4.1, -2.1, 0, 2.1, 4.1):
                g.box(
                    (x, y, (height - 0.13 + base) / 2),
                    (0.20, 0.21, height - 0.13 - base),
                    rng.choice(POST),
                )
    for s in (-1, 1):
        for j in range(4):
            x = s * (10 + j * 1.62)
            z = deck(x) - 0.33
            for y in (-4.04, -2.0, 0, 2.0, 4.04):
                g.box((x, y, (0.4 + z) / 2), (0.24, 0.26, z - 0.4), rng.choice(POST))
            g.box((x, 0, z), (0.25, 8.80, 0.22), TEAK[j])
        for y in (-3.28, -1.35, 1.35, 3.28):
            g.slab((s * 9.62, y, 0.94), (s * 11.65, y, deck(11.65) - 0.34), 0.20, 0.22, HEART)
    g.out("支木与楞木 · packers")
    g = Mesh()
    for i in range(-73, 73):
        x0 = i * B["approach"] / 73
        x1 = (i + 1) * B["approach"] / 73
        h = (x1 - x0) / 2
        x = x0 + h
        z = deck(x)
        pitch = -atan2(slope(x), 1)
        width = h * 2 * hypot(1, slope(x))
        g.box((x, 0, z - 0.095), (width - 0.004, 8.97, 0.165), rng.choice(TEAK[:4]), (0, pitch, 0))
        for side in (-1, 1):
            g.box(
                (x, 4.48 * side, z - 0.10), (width + 0.001, 0.043, 0.15), FLAX[i % 6], (0, pitch, 0)
            )
    g.out("横铺木板 · 146 boards", bevel=0 if ROUGH else 0.005)
    # A compacted earthen wearing course on the main road. Edges reveal planks.
    g = Mesh()
    rows = []
    for x in points(-B["approach"], B["approach"], 164):
        rows.append(
            [(x, y, deck(x) + 0.003 - 0.009 * (y / 3.93) ** 2) for y in points(-3.93, 3.93, 4)]
        )
    g.shell(rows, GROUND, True, True)
    g.out("覆土行道 · packed earth")
    railings()


def railings():
    section("13  桥边朱栏   •   Railing")
    for s in (-1, 1):
        g = Mesh()
        y = s * RAIL
        for pos in (-4.27, -1.98, 0, 1.98, 4.27):
            if (pos < 0 and s > 0) or (pos > 0 and s < 0) or (pos == 0 and s < 0):
                continue
            e = points(-17.1, 17.1, 68)
            for a, b in zip(e, e[1:]):
                g.slab((a, pos, deck(a) - 0.236), (b, pos, deck(b) - 0.236), 0.23, 0.174, HEART)
        xs = points(-17.1, 17.1, N)
        for x in xs:
            z = deck(x)
            g.box((x, y, z + 0.404), (0.111, 0.119, 0.952), POST[1])
            g.box((x, y, z + 0.091), (0.15, 0.155, 0.18), HEART)
            g.box((x, y, z + 0.862), (0.138, 0.142, 0.084), CARMINE)
            g.lathe((x, y, z + 0.9), [(0, 0.082), (0.059, 0.04), (0.065, 0)][::-1], PINE, 8)
            g.slab((x, y + s * 0.432, z - 0.082), (x, y, z + 0.755), 0.07, 0.086, FLAX[0])
            g.box((x, y + s * 0.165, z - 0.034), (0.095, 0.66, 0.105), TEAK[3])
            boss(g, (x, y + s * 0.493, z - 0.04), s, 0.045)
        for a, b in zip(xs, xs[1:]):
            for h, w, d, m in (
                (0.06, 0.115, 0.12, HEART),
                (0.216, 0.047, 0.046, FLAX[1]),
                (0.38, 0.045, 0.046, FLAX[3]),
                (0.545, 0.048, 0.048, FLAX[1]),
                (0.705, 0.05, 0.07, FLAX[2]),
                (0.81, 0.135, 0.09, CARMINE),
            ):
                g.slab((a, y, deck(a) + h), (b, y, deck(b) + h), w, d, m)
            for h, w, d, m in (
                (-0.258, 0.19, 0.335, FLAX[1]),
                (-0.132, 0.21, 0.064, PINE),
                (-0.462, 0.17, 0.073, HEART),
            ):
                mid = (a + b) / 2
                g.slab((a, 4.43 * s, deck(a) + h), (mid, 4.43 * s, deck(mid) + h), w, d, m)
                g.slab((mid, 4.43 * s, deck(mid) + h), (b, 4.43 * s, deck(b) + h), w, d, m)
        for x, z in TIES:
            h = deck(x) - 0.31
            g.box((x, 4.527 * s, h), (0.45, 0.065, 0.34), HEART, (0, -atan2(slope(x), 1), 0))
            boss(g, (x, 4.56 * s, h), s, 0.137)
        g.out(("上游" if s < 0 else "下游") + " · 倚栏", bevel=0 if ROUGH else 0.006)
