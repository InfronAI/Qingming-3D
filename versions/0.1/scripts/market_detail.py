"""Additional tailoring and movement for the lens-height walk on the bridge."""

from palette import *
from forms import sweep, hoop, cubic
from costume import cord, linen, wax, indigo


def brocade(g, point, idx):
    # Embroidered double diamonds form a band that moves with the cloth pleats.
    if idx % 3 == 1:
        return
    color = cord if idx % 2 else linen
    count = 20
    for j in range(count):
        a = tau * j / count
        width = 0.127
        for sign in (-1, 1):
            pts = [
                point(1.024 + sign * h, a + da, 0.0175)
                for da, h in ((-width, 0), (-0.043, 0.012), (0, 0.015), (0.043, 0.012), (width, 0))
            ]
            sweep(g, pts, 0.0018, color, 5)
        if j % 2:
            g.ball(point(1.024, a, 0.017), (0.0043,) * 3, wax, 8, 4)


def comb(g, style, p):
    x, y, z = p
    if style % 4 == 1:
        for j in (-1, 1):
            sweep(
                g,
                cubic(
                    (x + 0.117, y + j * 0.049, z + 0.082),
                    (x + 0.119, y + j * 0.039, z + 0.123),
                    (x + 0.113, y + j * 0.017, z + 0.178),
                    (x + 0.062, y, z + 0.212),
                    10,
                ),
                0.003,
                indigo,
                5,
            )
        g.ball((x + 0.131, y, z + 0.111), (0.004, 0.014, 0.012), cord)
        g.ball((x + 0.135, y, z + 0.11), (0.004, 0.01, 0.008), wax)
    if style % 4 not in (2, 3):
        return
    silk = mat("Hair · warm glint", "422a21", 0.52)
    # Fine grooves follow the bun continuously from its base to the crown.
    for j in range(17):
        pts = []
        for k in range(12):
            a = j * tau / 17 + k * 0.072
            t = -0.714 + 1.954 * k / 11
            pts.append(
                (
                    x - 0.07 + 0.069 * cos(t) * cos(a),
                    y + 0.078 * sin(a) * cos(t),
                    z + 0.181 + 0.079 * sin(t),
                )
            )
        sweep(g, pts, 0.00173, ink if j % 3 else silk, 5)
    if style % 4 == 2:
        g.ball((x - 0.081, y - 0.108, z + 0.175), (0.011, 0.016, 0.012), wax)
        g.ball((x - 0.081, y + 0.113, z + 0.193), (0.009, 0.012, 0.009), cord)
        return
    for s in (-1, 1):
        hoop(g, (x - 0.006, y + s * 0.106, z - 0.042), 0.013, 0.002, cord, 14, 5, "Y")
        g.ball((x - 0.006, y + s * 0.106, z - 0.059), (0.006, 0.005, 0.01), wax)
    for j in range(4):
        a = tau * j / 4 + 0.31
        g.ball(
            (x - 0.077 + 0.026 * cos(a), y - 0.085, z + 0.172 + 0.026 * sin(a)),
            (0.008, 0.008, 0.015),
            linen,
            9,
            6,
            (0, a, 0),
        )


def blink(o, ranges, index):
    o.shape_key_add(name="Open eyes")
    sk = o.shape_key_add(name="Blink", from_mix=False)
    for a, b in ranges:
        for i in range(a, b):
            v = sk.data[i]
            v.co.z = 0.009 + 0.14 * (v.co.z - 0.011)
    for center in range(16 + (index * 43) % 84, S.frame_end + 8, 85 + (index * 31) % 42):
        for k, value in ((-3, 0), (-1, 0.87), (0, 1), (2, 0.18), (4, 0)):
            key(sk, center + k, value=value)


def forearm(o):
    """A flexion pose blended on the forward swing."""
    o.shape_key_add(name="Relax")
    sk = o.shape_key_add(name="Elbow flexion", from_mix=False)
    elbow = V((0.018, 0, -0.336))
    for v in sk.data:
        t = ease((-v.co.z - 0.237) / 0.204)
        v.co = elbow + Matrix.Rotation(-0.344 * t, 3, "Y") @ (v.co - elbow)
    return sk
