"""Volume fusion and local-space surface projection used for close-up clay figures."""

from core import *
from forms import sweep
from mathutils.bvhtree import BVHTree


def spline(samples, n=5):
    """Catmull-Rom interpolation over centre, thickness and extra section controls."""
    pts = [samples[0], *samples, samples[-1]]
    for a, b, c, d in zip(pts, pts[1:], pts[2:], pts[3:]):
        for j in range(n):
            t = j / n
            yield tuple(
                q
                + 0.5
                * t
                * ((r - p) + t * (2 * p - 5 * q + 4 * r - s + t * (-p + 3 * q - 3 * r + s)))
                for p, q, r, s in zip(a, b, c, d)
            )
    yield tuple(samples[-1])


def fuse(g, name, parent, spacing=0.00063, iterations=17):
    """Bake a watertight voxel union, leaving an editable smooth mesh and no runtime modifier."""
    assert len(g.mats) == 1
    src = g.out(name + " · volumes")
    tmp = src.data
    mod = src.modifiers.new("Clay union", "REMESH")
    mod.mode = "VOXEL"
    mod.voxel_size = spacing
    mod.use_smooth_shade = True
    sm = src.modifiers.new("Blend transitions", "SMOOTH")
    sm.factor = 0.85
    sm.iterations = iterations
    bpy.context.view_layer.update()
    mesh = bpy.data.meshes.new_from_object(src.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(src, do_unlink=True)
    bpy.data.meshes.remove(tmp)
    mesh.name = name
    if not len(mesh.materials):
        mesh.materials.append(g.mats[0])
    assert mesh.polygons and len(mesh.materials) == 1
    return obj(name, mesh, parent=parent)


def project(o):
    """Return the first hit on the fused shape along a specified outward normal."""
    bpy.context.view_layer.update()
    geom = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get())

    def locate(center, outward=V((0, 0, 1)), lift=0.00004, reach=0.024):
        outward = V(outward).normalized()
        pos, n, _, _ = geom.ray_cast(V(center) + outward * reach, -outward, reach * 1.9)
        if pos is None:
            pos, n, _, _ = geom.find_nearest(V(center))
        return pos + n * lift

    return locate


def fine_line(g, projector, path, width, material, normal=(0, 0, 1)):
    pts = [projector(p, normal, 0.000016) for p in spline(path, 9)]
    radii = [width * (0.085 + 0.915 * sin(i * pi / (len(pts) - 1)) ** 0.7) for i in range(len(pts))]
    sweep(g, pts, radii, material, 7, axis=normal)
