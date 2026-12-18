"""World-space checks of both hands, both cups and the supporting table."""

import sys, bpy, json, numpy as np
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from geom import mesh_in_world, pair
from mathutils.bvhtree import BVHTree

s = bpy.context.scene
assert s.name in ["cups", "toast"]
stride = int(sys.argv[-1]) if "--" in sys.argv else 1
hands = sorted((o for o in s.objects if o.name.startswith("Toast hand")), key=lambda o: o.name)
cups = [next(o for o in h.children if o.name.startswith("Celadon cup")) for h in hands]
skin = [next(o for o in h.children if o.name.startswith("Cup grip")) for h in hands]
fingers = [next(o for o in h.children if o.name.startswith("Fine lines")) for h in hands]
arms = [
    o
    for o in s.objects
    if o.name.startswith(
        ("Friend · lifting sleeve", "Friend · resting sleeve", "Silk sleeve", "Relaxed hand")
    )
]
assert len(arms) == 10
vessels = [
    o
    for o in s.objects
    if o.name.startswith(
        ("Pot", "Serving dish", "Fragrant pear", "Pleated bun", "Chopsticks", "Tea tray")
    )
]
furniture = [o for o in s.objects if o.name.startswith(("Elm table", "Carved chair"))]
clothes = [o for o in s.objects if o.name.startswith(("Festive robe", "Tucked robe"))]
assert len(furniture) == 3 and len(clothes) == 4
collisions = {}
gaps = []
contacts = []
table = []
strike = []
rig = []
frames = list(range(1, s.frame_end + 1, stride))
for f in frames:
    s.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    meshes = {
        o: mesh_in_world(o, dg)
        for o in [*cups, *skin, *fingers, *arms, *vessels, *furniture, *clothes]
    }

    def check(o, p):
        if pair(meshes[o], meshes[p]):
            collisions.setdefault(o.name + " / " + p.name, []).append(f)

    for p in furniture:
        for part in [*clothes, *arms]:
            check(p, part)
    if f == 1:
        for j, x in enumerate(vessels):
            for y in vessels[:j]:
                check(x, y)
    for i, cup in enumerate(cups):
        check(cup, skin[i])
        check(cup, fingers[i])
        check(cup, skin[1 - i])
        for finger in (skin[1 - i], fingers[1 - i]):
            check(finger, skin[i])
        if f in [frames[0], 33, frames[-1]]:
            bvh = BVHTree.FromObject(skin[i], dg)
            transform = skin[i].matrix_world.inverted() @ cup.matrix_world
            pts = [transform @ v.co for v in cup.data.vertices]
            contact = []
            for group in [
                [v for v in pts if v.z < 0.00031],
                *[
                    [v for v in pts if v.y * side > 0.028 and 0.016 < v.z < 0.039]
                    for side in [-1, 1]
                ],
            ]:
                contact.append(1000 * min(bvh.find_nearest(p)[3] for p in group))
            contacts.append((f, i, contact))
    a = meshes[cups[0]][0]
    b = meshes[cups[1]][0]
    x1 = a[:, 0].max()
    x2 = b[:, 0].min()
    gaps.append((float(x2 - x1) * 1000, f))
    if s.name == "cups" and f == 33:
        verts = b[b[:, 0] <= x2 + 0.000001]
        for av in a[a[:, 0] >= x1 - 0.000001]:
            strike.append(float(np.linalg.norm(verts - av, axis=1).min()) * 1000)
    for o in [*skin, *cups, *arms]:
        coords = meshes[o][0]
        m = (np.abs(coords[:, 0]) < 0.439) & (np.abs(coords[:, 1]) < 0.45)
        if m.any():
            table.append((float(coords[m, 2].min()) * 1000, f, o.name))
        for p in vessels:
            check(o, p)
    for o in arms:
        if o.name.startswith("Friend · lifting sleeve"):
            for p in arms:
                if p.name.startswith(("Friend · resting sleeve", "Relaxed hand")):
                    check(o, p)
    for side, hand in enumerate(hands):
        cup = cups[side]
        pos = (hand.matrix_world.translation - cup.matrix_world.translation).length
        rig.append(pos)
# The approach and bounce can be separated by less than a frame. Evaluate
# the actual rim vertices and finger geometry throughout the shutter interval.
impact = []
if s.name == "cups" and stride == 1:
    for k in range(31 * 16, 35 * 16 + 1):
        time = k / 16
        s.frame_set(k // 16, subframe=k % 16 / 16)
        deps = bpy.context.evaluated_depsgraph_get()
        left, right = (mesh_in_world(o, deps) for o in cups)
        sep = float(right[0][:, 0].min() - left[0][:, 0].max()) * 1000
        if sep <= 0 and time != 33:
            assert not pair(left, right), (time, sep)
        first, second = (mesh_in_world(o, deps) for o in skin)
        assert not pair(left, second) and not pair(right, first)
        assert not pair(first, second)
        impact.append((time, sep))
    assert min(impact, key=lambda v: v[1])[0] == 33
    assert all(v > 0 for t, v in impact if t != 33)
    delta = np.diff([v for t, v in impact])
    assert all(delta[:32] < 0) and all(delta[32:] > 0)
out = {
    "shot": s.name,
    "frames": len(frames),
    "closest_rim_mm": min(gaps),
    "corner_vertex_gap_mm": min(strike, default=None),
    "intersections": collisions,
    "counter_height_min_mm": min(table),
    "contacts_mm_foot_thumb_index": contacts,
    "max_drift_m": max(rig),
    "rim_separation_mm": impact,
}
print("TOAST", str(out)[:1600])
if stride == 1:
    Path("review", s.name + "-service.json").write_text(json.dumps(out, indent=2))
    assert not collisions and min(table)[0] >= -0.001
    assert max(rig) < 0.000003
    assert max(max(v[-1]) for v in contacts) < 0.32
    if s.name == "cups":
        assert min(gaps)[1] == 33 and abs(min(gaps)[0]) < 0.002 and min(strike) < 0.002
