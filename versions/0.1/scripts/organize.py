"""Group parent hierarchies in the Outliner and open every shot in camera view."""

from core import bpy, S, C


def category(o):
    while o.parent:
        o = o.parent
    if o.type in {"CAMERA", "LIGHT"} or "focus" in o.name.lower() or o.name == "Rim":
        return "01 · Camera & light"
    for prefix, label in [
        (("Woven", "Village bridge", "City wall", "Quays", "Road", "Clay"), "02 · Structures"),
        (("Shop", "Quarter", "River pagoda", "東門"), "03 · Buildings"),
        (("Sampan", "Current", "Ripple ·"), "04 · River & boats"),
        (("Willow", "Grove", "Swift", "Mallard"), "05 · Trees & birds"),
        (
            (
                "pedestrian",
                "Friend",
                "Elbow",
                "Shoulder",
                "Lower sleeve",
                "Upper sleeve",
                "Pear vendor",
            ),
            "06 · People",
        ),
        (("Giver", "Receiver", "Toast hand", "Tea bearer", "Seller", "Baker"), "07 · Hands"),
        (("Grain", "Particle", "Vapour"), "08 · Effects"),
        (("Cash", "Pleated bun", "Steamer lid"), "09 · Hero props"),
    ]:
        if o.name.startswith(prefix):
            return label
    return "10 · Set dressing"


def organize():
    groups = {}
    for o in list(S.collection.objects):
        label = category(o)
        if label not in groups:
            groups[label] = bpy.data.collections.new(label)
            S.collection.children.link(groups[label])
        groups[label].objects.link(o)
        S.collection.objects.unlink(o)
    S["random_seed"] = C["seed"]
    S["film"] = "汴水一日"
    S["build_command"] = "./build " + S.name
    S.timeline_markers.new("End · " + S.name, frame=S.frame_end)
    if bpy.context.screen:
        for area in bpy.context.screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
                area.spaces.active.overlay.show_overlays = False
                area.spaces.active.shading.color_type = "MATERIAL"
