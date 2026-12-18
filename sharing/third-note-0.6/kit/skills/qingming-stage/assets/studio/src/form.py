"""Batched editable mesh primitives. Basic ring and box code adapted from 0.1/core.py."""

from plan import *
from math import asin, acos, atan2, sqrt, exp, hypot
from random import Random
from mathutils import Matrix, Vector as V, Euler
import bpy
import numpy as np
import os, sys

S = bpy.context.scene
layer = S.collection
tau = 2 * pi
rng = Random(CONF["seed"])
TYPE = os.environ.get("STAGE", "world")
ROUGH = TYPE == "layout"


def section(name):
    global layer
    layer = bpy.data.collections.get(name)
    if layer is None:
        layer = bpy.data.collections.new(name)
        S.collection.children.link(layer)
    return layer


def obj(name, data=None, p=(0, 0, 0), parent=None, r=(0, 0, 0)):
    o = bpy.data.objects.new(name, data)
    layer.objects.link(o)
    o.parent = parent
    o.location = p
    o.rotation_euler = r
    if data is None:
        o.empty_display_size = 0.28
    return o


def duplicate(o, name=None, p=None, parent=None, r=None, scale=None):
    n = obj(
        name or o.name,
        o.data,
        p if p is not None else o.location,
        parent,
        r if r is not None else o.rotation_euler,
    )
    n.scale = (
        (scale,) * 3
        if isinstance(scale, (float, int))
        else (scale if scale is not None else o.scale)
    )
    return n


def key(o, f, **kwargs):
    for attr, v in kwargs.items():
        setattr(o, attr, v)
        o.keyframe_insert(data_path=attr, frame=f)


def linear(o, cycle=False):
    if not o.animation_data or not o.animation_data.action:
        return
    for c in o.animation_data.action.fcurves:
        if cycle:
            c.modifiers.new("CYCLES")
        for q in c.keyframe_points:
            q.interpolation = "LINEAR"


def animate(o, frames, fn, cycle=False):
    """Bake a parametric action into ordinary Blender channels without runtime handlers."""
    previous = None
    for frame in frames:
        loc, rot, *rest = fn(seconds(frame))
        data = {}
        if loc is not None:
            data["location"] = loc
        if rot is not None:
            rot = Euler(rot) if not isinstance(rot, Euler) else rot.copy()
            if previous is not None:
                rot.make_compatible(previous)
            previous = rot
            data["rotation_euler"] = rot
        if rest:
            data["scale"] = rest[0]
        key(o, frame, **data)
    linear(o, cycle)
    return o


def align(a, b):
    return (V(b) - V(a)).to_track_quat("Z", "Y").to_euler()


def anchor(p, q):
    return (V(p) + V(q)) * 0.5


def axes(x, y, z):
    return Matrix((x, y, z)).transposed()


def points(a, b, n):
    return [mix(a, b, i / n) for i in range(n + 1)]


def sag(a, b, amount, n=12):
    a, b = V(a), V(b)
    return [mix(a, b, u) + V((0, 0, -4 * u * (1 - u) * amount)) for u in points(0, 1, n)]


def circle(r, zc=0, n=24):
    return [(r * cos(t), r * sin(t), zc) for t in points(0, tau, n)[:-1]]


class Mesh:
    def __init__(self):
        self.verts = []
        self.faces = []
        self.ids = []
        self.mats = []
        self.smooth = []

    def part(self, v, faces, m, smooth=False):
        i = len(self.verts)
        self.verts.extend(v)
        if m not in self.mats:
            self.mats.append(m)
        idx = self.mats.index(m)
        for f in faces:
            self.faces.append(tuple(i + j for j in f))
            self.ids.append(idx)
            self.smooth.append(smooth)

    def box(self, p, d, m, r=None):
        x, y, z = (v * 0.5 for v in d)
        vs = [(i, j, k) for k in (-z, z) for i, j in ((-x, -y), (x, -y), (x, y), (-x, y))]
        if r is not None:
            M = Euler(r).to_matrix() if isinstance(r, tuple) else r
            vs = [M @ V(v) for v in vs]
        self.part(
            [V(p) + V(v) for v in vs],
            [(3, 2, 1, 0), (4, 5, 6, 7)]
            + [(i, (i + 1) % 4, 4 + (i + 1) % 4, i + 4) for i in range(4)],
            m,
        )

    def beam(self, a, b, w, m, d=None):
        a, b = V(a), V(b)
        self.box(
            (a + b) / 2, (w, d or w, (b - a).length), m, (b - a).to_track_quat("Z", "Y").to_matrix()
        )

    def rings(self, rows, m, closed=True, smooth=True):
        n = len(rows[0])
        l = len(rows)
        self.part(
            [v for row in rows for v in row],
            [
                (j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)
                for j in range(l - 1)
                for i in range(n)
            ]
            + ([tuple(reversed(range(n))), tuple(range((l - 1) * n, l * n))] if closed else []),
            m,
            smooth,
        )

    def tube(self, a, b, r, m, r2=None, n=8, smooth=False):
        a, b = V(a), V(b)
        q = (b - a).to_track_quat("Z", "Y")
        self.rings(
            [
                [p + q @ V((rad * cos(t * tau / n), rad * sin(t * tau / n), 0)) for t in range(n)]
                for p, rad in ((a, r), (b, r if r2 is None else r2))
            ],
            m,
            True,
            smooth,
        )

    def lathe(self, p, profile, m, n=20, smooth=True, closed=True):
        self.rings(
            [
                [
                    (p[0] + r * cos(i * tau / n), p[1] + r * sin(i * tau / n), p[2] + z)
                    for i in range(n)
                ]
                for r, z in profile
            ],
            m,
            closed,
            smooth,
        )

    def ball(self, p, d, m, n=12, l=8, r=None, smooth=True):
        M = (
            Euler(r).to_matrix()
            if (r and isinstance(r, tuple))
            else (r if r is not None else Matrix.Identity(3))
        )
        self.rings(
            [
                [
                    V(p)
                    + M
                    @ V(
                        (
                            d[0] * cos(t) * cos(i * tau / n),
                            d[1] * cos(t) * sin(i * tau / n),
                            d[2] * sin(t),
                        )
                    )
                    for i in range(n)
                ]
                for t in [(j / l - 0.5) * 3.13 for j in range(l + 1)]
            ],
            m,
            True,
            smooth,
        )

    def out(self, name, p=(0, 0, 0), parent=None, r=(0, 0, 0), bevel=0):
        data = bpy.data.meshes.new(name)
        data.from_pydata(self.verts, [], self.faces)
        for m in self.mats:
            data.materials.append(m)
        data.polygons.foreach_set("material_index", self.ids)
        data.polygons.foreach_set("use_smooth", self.smooth)
        data.update()
        o = obj(name, data, p, parent, r)
        if bevel:
            mod = o.modifiers.new("Soft edge", "BEVEL")
            mod.width = bevel
            mod.segments = 2
        return o

    def cord(self, pts, r, m, n=6, smooth=True, closed=False):
        """Round section on a parallel-transport frame. Optional taper and cyclic path."""
        pts = [V(p) for p in pts]
        if len(pts) < 2:
            return
        radii = [r] * len(pts) if isinstance(r, (float, int)) else r
        if closed:
            if (pts[0] - pts[-1]).length < 0.000001:
                pts = pts[:-1]
                radii = radii[:-1]
        vs = []
        sides = [(cos(tau * j / n), sin(tau * j / n)) for j in range(n)]
        for i, p in enumerate(pts):
            before = pts[i - 1] if (i or closed) else p
            after = pts[(i + 1) % len(pts)] if (i < len(pts) - 1 or closed) else p
            d = (after - before).normalized()
            if i == 0:
                hint = V((1, 0, 0)) if abs(d.x) < 0.86 else V((0, 1, 0))
                u = d.cross(hint).normalized()
            else:
                u = (u - d * u.dot(d)).normalized()
                if u.length < 0.001:
                    u = d.orthogonal().normalized()
            v = d.cross(u)
            vs.append([p + (u * c + v * s) * radii[i] for c, s in sides])
        if closed:
            vs.append(vs[0])
        self.rings(vs, m, not closed, smooth)

    def shell(self, rows, m, smooth=False, reverse=False):
        rows = [list(row) for row in rows]
        n = len(rows[0])
        f = [
            (j * n + i, j * n + i + 1, j * n + i + 1 + n, j * n + i + n)
            for j in range(len(rows) - 1)
            for i in range(n - 1)
        ]
        self.part(
            [p for row in rows for p in row], [t[::-1] for t in f] if reverse else f, m, smooth
        )

    def hoop(self, p, axis, r, rope, m, n=24, sides=6):
        a = V(axis).to_track_quat("Z", "Y")
        self.cord([V(p) + a @ V(q) for q in circle(r, n=n)], rope, m, n=sides, closed=True)

    def slab(self, a, b, w, h, m):
        # Plank with horizontal lower face in cross section, following a grade.
        along = (V(b) - V(a)).normalized()
        wide = V((0, 0, 1)).cross(along).normalized()
        self.box(anchor(a, b), ((V(b) - V(a)).length, w, h), m, axes(along, wide, along.cross(wide)))

    def shard(self, a, b, c, d, m):
        self.part([a, b, c, d], [(0, 1, 2, 3)], m)
