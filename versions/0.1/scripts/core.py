import bpy, math, json, random, sys
from pathlib import Path
from math import sin, cos, pi, sqrt, atan2, radians, exp
from mathutils import Vector as V, Euler, Matrix

ROOT = Path(__file__).resolve().parents[1]
C = json.loads((ROOT / "config.json").read_text())
S = bpy.context.scene
fps = C["fps"]
tau = pi * 2


def street_clock():
    """Return local frame offset and common action length on the two-part flythrough."""
    if S.name in ("gate", "street"):
        lengths = {
            s: seconds * fps for s, seconds, _ in json.loads((ROOT / "timeline.json").read_text())
        }
        return (lengths["gate"] if S.name == "street" else 0, lengths["gate"] + lengths["street"])
    return 0, S.frame_end


def h(x):
    return C["bank"] + C["rise"] * max(0, 1 - (2 * x / C["span"]) ** 2)


def ease(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a + (b - a) * t


def obj(name, data=None, p=(0, 0, 0), parent=None, r=(0, 0, 0)):
    o = bpy.data.objects.new(name, data)
    S.collection.objects.link(o)
    o.parent = parent
    o.location = p
    o.rotation_euler = r
    return o


def key(o, f, **kw):
    for k, v in kw.items():
        setattr(o, k, v)
        o.keyframe_insert(data_path=k, frame=f)


def mat(name, col, rough=0.65, metal=0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    rgb = tuple((int(col[i : i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)) + (1,)
    m.diffuse_color = rgb
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = rgb
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m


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
        M = Euler(r).to_matrix() if r else Matrix.Identity(3)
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
