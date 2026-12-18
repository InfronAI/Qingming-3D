"""World height and contacts on the evaluated, triangulated river grid."""

import bpy
from mathutils import Vector as V
import numpy as np


class Surface:
    def __init__(self, water):
        self.water = water
        nx, ny = self.size = tuple(water["grid"])
        verts = water.data.vertices
        assert len(verts) == nx * ny
        self.x, self.y = verts[0].co.xy
        self.sx = (nx - 1) / (verts[-1].co.x - self.x)
        self.sy = (ny - 1) / (verts[-1].co.y - self.y)
        self.xyz = np.empty((ny, nx, 3), dtype=np.float32)

    def update(self, dg=None):
        dg = dg or bpy.context.evaluated_depsgraph_get()
        mesh = self.water.evaluated_get(dg).data
        mesh.vertices.foreach_get("co", self.xyz.reshape(-1))
        return self

    def z(self, x, y):
        # The quad rows split from the low-left to the high-right vertex.
        u = (np.asarray(x) - self.x) * self.sx
        v = (np.asarray(y) - self.y) * self.sy
        i = u.astype(int)
        j = v.astype(int)
        u, v = u - i, v - j
        h = self.xyz[:, :, 2]
        return (
            (1 - np.maximum(u, v)) * h[j, i]
            + np.maximum(0, u - v) * h[j, i + 1]
            + np.maximum(0, v - u) * h[j + 1, i]
            + np.minimum(u, v) * h[j + 1, i + 1]
        )


def feelers(s):
    sensors = {}
    for o in s.objects:
        if o.name.split(".")[0] == "Quant":
            sensors[o] = (o, np.array([[0, 0, -2.55]]))
        if "bill_span" in o:
            a, b = o["bill_span"]
            points = np.array([v.co[:] for v in o.data.vertices[a:b]])
            sensors[o.parent.parent.parent] = (o, points)
    return sensors


def read(sensor, level):
    part, local = sensor
    m = np.array(part.matrix_world)
    xyz = local @ m[:3, :3].T + m[:3, 3]
    depth = level.z(xyz[:, 0], xyz[:, 1]) - xyz[:, 2]
    i = int(np.argmax(depth))
    return float(depth[i]), V(xyz[i])


def crossing(obj, previous, depth):
    if previous < 0 <= depth:
        return "duck_dip" if obj.name.startswith("Mallard") else "entry"
    if previous >= 0 > depth:
        return "duck_lift" if obj.name.startswith("Mallard") else "drip"
    return None
