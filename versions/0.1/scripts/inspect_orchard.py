"""Check the fruit stack and the seller's arm against the set."""

from pathlib import Path
import bpy, sys, json

sys.path.insert(0, str(Path(__file__).resolve().parent))
from geom import mesh_in_world, pair

s = bpy.context.scene
assert s.name == "fruit"
s.frame_set(1)
dg = bpy.context.evaluated_depsgraph_get()
fruit = [o for o in s.objects if o.name.startswith("Fragrant pear") and not o.parent]
baskets = [o for o in s.objects if o.name.startswith("Woven basket")]
assert len(fruit) == 26 and len(baskets) == 2
stand = fruit + baskets
geo = {o: mesh_in_world(o, dg) for o in stand}
hits = []
for i, a in enumerate(stand):
    for b in stand[:i]:
        if pair(geo[a], geo[b]):
            hits.append((a.name, b.name))

moving = [
    o
    for o in s.objects
    if o.name.startswith(("Merchant sleeve", "Open palm", "Silk sleeve"))
    or o.name.startswith("Fragrant pear")
    and o.parent
]
contacts = {}
stride = int(sys.argv[-1]) if "--" in sys.argv else 1
for f in range(1, s.frame_end + 1, stride):
    s.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    for o in moving:
        shape = mesh_in_world(o, dg)
        for prop in stand:
            if pair(geo[prop], shape):
                contacts.setdefault(o.name + " / " + prop.name, []).append(f)
result = {
    "shot": "fruit",
    "baskets": len(baskets),
    "pears": len(fruit),
    "stack_collisions": hits,
    "contact_frames": contacts,
}
print("ORCHARD", str(result)[:861])
if stride == 1:
    Path("review/fruit-baskets.json").write_text(json.dumps(result, indent=2))
    assert not hits and not contacts
