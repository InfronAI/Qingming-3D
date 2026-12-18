from core import *


def grain(m, scale=4, amount=0.28, stretch=(1, 1, 1), bump=0.003):
    nodes = m.node_tree.nodes
    link = m.node_tree.links.new
    b = nodes.get("Principled BSDF")

    def add(kind, x, y):
        n = nodes.new("ShaderNode" + kind)
        n.location = x, y
        return n

    xyz = add("TexCoord", -1100, 160)
    v = add("VectorMath", -920, 160)
    v.operation = "MULTIPLY"
    link(xyz.outputs["Object"], v.inputs[0])
    v.inputs[1].default_value = stretch
    noise = add("TexNoise", -720, 160)
    link(v.outputs[0], noise.inputs[0])
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 3.5
    noise.inputs["Roughness"].default_value = 0.64
    ramp = add("ValToRGB", -480, 190)
    for e, k in zip(ramp.color_ramp.elements, [-1, 1]):
        e.position = 0.5 + 0.25 * k
        e.color = tuple(c * (1 + amount * k) for c in m.diffuse_color[:3]) + (1,)
    link(noise.outputs[0], ramp.inputs[0])
    link(ramp.outputs[0], b.inputs[0])
    if bump:
        n = add("Bump", -400, -100)
        n.inputs["Distance"].default_value = bump
        n.inputs["Strength"].default_value = 0.42
        link(noise.outputs[0], n.inputs["Height"])
        link(n.outputs[0], b.inputs["Normal"])
    return m


timber, wood, oak, bark = [
    grain(mat(k, c, 0.49), 3, 0.45, (1, 8, 7), 0.006)
    for k, c in [
        ("Chestnut", "683321"),
        ("Cedar", "995939"),
        ("Pine", "c48c52"),
        ("Bark", "473129"),
    ]
]
tiles = [
    grain(mat("Kiln" + str(i), c, 0.52), 6, 0.27)
    for i, c in enumerate(["414747", "596163", "6a726c", "374245"])
]
lime = grain(mat("Lime", "ecd5a2"), 3, 0.18)
brick = grain(mat("Granite", "9b9181"), 4, 0.31)
earth = grain(mat("Clay road", "bf9c6a"), 2, 0.38)
wet = grain(mat("Wet moss", "485344", 0.3), 5)
paper = mat("Paper", "ffe6ad")
red = grain(mat("Cinnabar", "b13923"), 3)
gilt = mat("Brass", "e7b65e", 0.3, 0.55)
ink = mat("Ink", "1d181c")
cloths = [
    grain(mat("Dye" + str(i), c, 0.83), 25, 0.13, bump=0.0007)
    for i, c in enumerate(
        [
            "456a72",
            "e0c593",
            "c3623b",
            "789181",
            "7a4340",
            "d69c46",
            "384254",
            "ddd9bf",
            "8e7559",
            "596563",
        ]
    )
]
greens = [
    mat("Spring" + str(i), c)
    for i, c in enumerate(["526238", "93a344", "aebb63", "667a42", "384e32"])
]
