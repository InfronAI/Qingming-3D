"""Seat a shoe on the evaluated planks, curb stones or towpath at build time."""

from functools import lru_cache

import bpy
from mathutils.bvhtree import BVHTree
from core import S, V, Euler, sin, cos, atan2


@lru_cache(maxsize=None)
def floor_tree(name):
    # The structures have identity transforms. Evaluate bevels before taking a step.
    obj = S.objects[name]
    dg = bpy.context.evaluated_depsgraph_get()
    assert obj.matrix_world.is_identity
    return BVHTree.FromObject(obj, dg)


def path(x, y):
    if S.name == "creek":
        return "Village bridge"
    if S.name in ("gate", "street", "shop"):
        return "Road"
    if y > 50:
        return "Quays · stone arch"
    return "Woven arch" if abs(y) < 3.15 else "Quays"


class Footing:
    def __init__(self, shoe, angle, scale, ground):
        self.angle, self.scale, self.ground = angle, scale, ground
        self.vertices = [v.co.copy() * scale for v in shoe.data.vertices]
        self.contact = [p for p in self.vertices if p.z < 0.031 * scale]
        self.faces = [p.vertices[:] for p in shoe.data.polygons]
        self.previous = {}

    def pose(self, p, side, pitch, tilt, height):
        # Include the lateral foot offset. A seller facing the river can have one
        # foot 10 cm higher than the other on the springing of the bridge.
        key = (side, *(round(v, 6) for v in (p.x, p.y, p.z, pitch, tilt, height)))
        if key in self.previous:
            return self.previous[key]
        h = self.ground
        dx, dy = -sin(self.angle), cos(self.angle)
        x, y = p.x + dx * side * self.scale, p.y + dy * side * self.scale
        rise = h(x + 0.02 * dx, y + 0.02 * dy) - h(x - 0.02 * dx, y - 0.02 * dy)
        roll = atan2(rise * cos(pitch), 0.04)
        matrix = Euler((roll, -pitch + tilt, self.angle)).to_matrix()
        tree = floor_tree(path(x, y))
        down = V((0, 0, -1))
        start = V((x, y, h(x, y) + 0.184))
        limit = -1e8
        for v in self.contact:
            offset = matrix @ v
            hit = tree.ray_cast(start + offset, down, 0.39)[0]
            if hit:
                limit = max(limit, hit.z - offset.z)
        assert limit > -1e5, (S.name, x, y)
        limit += 0.00009
        if height < 0.026:
            # A cleat can rise between sample rays. Find the separating height
            # for the full shoe instead of pushing the foot through its edge.
            pts = [matrix @ v for v in self.vertices]

            def intersects(z):
                t = V((x, y, z))
                foot = BVHTree.FromPolygons([t + q for q in pts], self.faces)
                return bool(tree.overlap(foot))

            if intersects(limit):
                a, b = limit, limit + 0.056
                assert not intersects(b), (x, y, b)
                for j in range(12):
                    m = (a + b) * 0.5
                    if intersects(m):
                        a = m
                    else:
                        b = m
                limit = b + 0.00008
        result = (roll, limit + height * self.scale)
        self.previous[key] = result
        return result
