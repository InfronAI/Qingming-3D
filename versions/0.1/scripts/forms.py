"""Smooth spine and ribbon builders for hand-modelled details."""

from core import V, cos, sin, tau


def cubic(a, b, c, d, n):
    a, b, c, d = map(V, (a, b, c, d))
    return [
        a * (1 - t) ** 3 + b * (3 * t * (1 - t) ** 2) + c * (3 * t * t * (1 - t)) + d * (t**3)
        for t in (j / n for j in range(n + 1))
    ]


def frame_path(points, axis=(0, 0, 1)):
    """Parallel transport keeps a bent pipe's cross section from twisting at the elbow."""
    points = [V(p) for p in points]
    u = V(axis)
    rows = []
    for i, p in enumerate(points):
        direction = (points[min(i + 1, len(points) - 1)] - points[max(0, i - 1)]).normalized()
        u = u - direction * direction.dot(u)
        if u.length < 0.0001:
            u = direction.orthogonal()
        u.normalize()
        v = direction.cross(u)
        rows.append((p, u, v))
    return rows


def sweep(g, pts, radius, material, n=8, axis=(0, 0, 1), smooth=True, caps=True):
    frames = frame_path(pts, axis)
    radii = radius if isinstance(radius, (tuple, list)) else [radius] * len(frames)
    assert len(frames) == len(radii)
    circle = [(cos(i * tau / n), sin(i * tau / n)) for i in range(n)]
    g.rings(
        [[p + (u * c + v * s) * r for c, s in circle] for (p, u, v), r in zip(frames, radii)],
        material,
        caps,
        smooth,
    )


def cord(g, a, b, sag, radius, mat, steps=10):
    """A slack cord suspended from two attachment points."""
    a, b = map(V, (a, b))
    pts = [
        a.lerp(b, j / steps) - V((0, 0, 4 * sag * j * (steps - j) / steps**2))
        for j in range(steps + 1)
    ]
    sweep(g, pts, radius, mat, 6)


def hoop(g, center, radius, thickness, mat, n=48, rings=6, axis="Z"):
    x, y, z = center
    ring = []
    for i in range(n + 1):
        ct, st = cos(i * tau / n), sin(i * tau / n)
        row = []
        for j in range(rings):
            r = radius + thickness * cos(j * tau / rings)
            h = thickness * sin(j * tau / rings)
            a, b, c = (
                (r * ct, r * st, h)
                if axis == "Z"
                else (h, r * ct, r * st)
                if axis == "X"
                else (r * st, h, r * ct)
            )
            row.append((x + a, y + b, z + c))
        ring.append(row)
    g.rings(ring[::-1], mat, False)
