"""Check the foot ring or fruit base, fingers, cuff and counter in the carrying shots."""

from pathlib import Path
import sys, bpy, json

sys.path.insert(0, str(Path(__file__).resolve().parent))
from geom import mesh_in_world, pair
from mathutils.bvhtree import BVHTree

s = bpy.context.scene
assert s.name in ("fruit", "soup")
palm = s.objects["Open palm"]
cuff = s.objects["Silk sleeve"]
payload = next(
    o
    for o in s.objects
    if o.parent == palm.parent and o.name.startswith(("Celadon cup", "Fragrant pear"))
)
contacts = []
heights = []
gaps = []
stride = int(sys.argv[-1]) if "--" in sys.argv else 1
for f in range(1, s.frame_end + 1, stride):
    s.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    cargo = mesh_in_world(payload, dg)
    for body in (palm, cuff):
        shape = mesh_in_world(body, dg)
        heights.append((float(shape[0][:, 2].min()) * 1000, f, body.name))
        if pair(shape, cargo):
            contacts.append([body.name, f])
    if f in (1, 12, 31, 43, 56, 72):
        surface = BVHTree.FromObject(palm, dg)
        basis = palm.matrix_world.inverted() @ payload.matrix_world
        vals = [
            surface.find_nearest(basis @ v.co)[3] * 1000
            for v in payload.data.vertices
            if v.co.z < 0.0004
        ]
        if vals:
            gaps.append((min(vals), f))
result = {
    "shot": s.name,
    "frames": len(range(1, s.frame_end + 1, stride)),
    "collisions": contacts,
    "counter_clearance_mm": min(heights),
    "base_gaps_mm": gaps,
}
print("SUPPORT", str(result)[:760])
if stride == 1:
    Path("review", s.name + "-support.json").write_text(json.dumps(result, indent=2))
    assert not contacts
    assert min(heights)[0] > 0
    assert gaps and max(gaps)[0] < 0.2
