"""World-space BVH checks for evaluated Blender meshes."""

import numpy as np
from mathutils.bvhtree import BVHTree


def mesh_in_world(o, deps):
    ob = o.evaluated_get(deps)
    poly = ob.data
    m = ob.matrix_world
    coords = np.empty((len(poly.vertices), 3), dtype=np.float32)
    poly.vertices.foreach_get("co", coords.ravel())
    transform = np.array(m, dtype=np.float32)
    coords = coords @ transform[:3, :3].T + transform[:3, 3]
    return coords, poly


def accel(geo, bounds=None):
    coords, poly = geo
    if bounds is None:
        return BVHTree.FromPolygons(coords.tolist(), [p.vertices[:] for p in poly.polygons])
    lo, hi = bounds
    inside = ((coords > lo - 0.002) & (coords < hi + 0.002)).all(axis=1)
    tris = np.empty((len(poly.loop_triangles), 3), dtype=np.int32)
    poly.loop_triangles.foreach_get("vertices", tris.ravel())
    # Include long triangles whose three vertices may all be outside the intersection box.
    tri_mask = inside[tris].any(axis=1)
    possible = np.ones(len(tris), dtype=bool)
    for dim in range(3):
        coord = coords[:, dim][tris]
        possible &= (coord.max(axis=1) >= lo[dim]) & (coord.min(axis=1) <= hi[dim])
    tris = tris[tri_mask | possible]
    if not len(tris):
        return None
    ids, small = np.unique(tris, return_inverse=True)
    return BVHTree.FromPolygons(
        coords[ids].tolist(), small.reshape(-1, 3).tolist(), all_triangles=True
    )


def pair(a, b):
    lo = np.maximum(a[0].min(axis=0), b[0].min(axis=0))
    hi = np.minimum(a[0].max(axis=0), b[0].max(axis=0))
    if (lo > hi).any():
        return False
    ta, tb = accel(a, (lo, hi)), accel(b, (lo, hi))
    return bool(ta and tb and ta.overlap(tb))
