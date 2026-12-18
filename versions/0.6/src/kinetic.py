"""Editable deformations. Absolute keys interpolate between mesh samples.
Everything in the saved project plays without loading external Python."""

from form import *


def shape_sequence(name, parent, frames, model, cycle=False, location=(0, 0, 0)):
    first = model(seconds(frames[0]))
    if len(frames) == 1:
        return first.out(name, location, parent)
    ob = first.out(name, location, parent)
    base = ob.shape_key_add(name="Rest", from_mix=False)
    ks = ob.data.shape_keys
    ks.use_relative = False
    for i, f in enumerate(frames):
        if i:
            sample = model(seconds(f))
            if len(sample.verts) != len(first.verts):
                raise ValueError(f"{name}, topology changed at frame {f}")
            sk = ob.shape_key_add(name=f"{f:04d}", from_mix=False)
            sk.data.foreach_set("co", np.array(sample.verts, np.float32).ravel())
        else:
            sk = base
        sk.interpolation = "KEY_LINEAR"
        key(ks, f, eval_time=sk.frame)
    linear(ks, cycle)
    return ob


def moving_cord(name, parent, frames, points, width, material, n=6, cycle=False):
    def model(t):
        g = Mesh()
        g.cord(points(t), width, material, n)
        return g

    return shape_sequence(name, parent, frames, model, cycle)


def axle(o, frames, fn, cycle=False):
    """Rotate and foreshorten a local unit-length strut on Z between sockets."""

    def at(t):
        a, b = fn(t)
        a, b = V(a), V(b)
        return (a, align(a, b), (1, 1, (b - a).length))

    animate(o, frames, at, cycle)
    return o


def root_matrix(t):
    p, r = hull_pose(t)
    return Matrix.Translation(V(p)) @ Euler(r).to_matrix().to_4x4()


def bob(o, point, angle=0, shift=0, strength=1):
    point = V(point)

    def pose(t):
        k = 2 * pi * t / 7.5 + shift
        return point + V((0.028 * sin(k), 0.053 * cos(k), 0.025 * sin(2 * k - 0.4))) * strength, (
            0.007 * cos(2 * k) * strength,
            0.013 * sin(k + 0.6) * strength,
            angle + 0.004 * sin(k),
        )

    return animate(o, between(0, 7.5, 4), pose, True)
