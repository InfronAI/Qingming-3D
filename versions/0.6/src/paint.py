"""Restrained dyes, straw, exposed end grain and worn street surfaces."""

from form import *


def rgba(col, power=1):
    if not isinstance(col, str):
        return tuple(col) + (1,) if len(col) == 3 else tuple(col)
    return tuple(
        (((int(col[i : i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4) * power for i in (0, 2, 4)
    ) + (1,)


def mat(name, col, rough=0.69, metal=0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = rgba(col)
    m.roughness = rough
    m.metallic = metal
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = m.diffuse_color
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if not metal:
        b.inputs["Specular IOR Level"].default_value = 0.33
    return m


def texture(m, stretch=(1, 1, 1), freq=4, contrast=0.25, bump=0.003, detail=2, flax=False):
    if ROUGH or m.get("grain"):
        return m
    m["grain"] = True
    n = m.node_tree.nodes
    link = m.node_tree.links.new
    b = n.get("Principled BSDF")

    def add(k, x, y):
        a = n.new("ShaderNode" + k)
        a.location = x, y
        return a

    coords = add("TexCoord", -1240, 240)
    dims = add("VectorMath", -1010, 260)
    dims.operation = "MULTIPLY"
    dims.inputs[1].default_value = stretch
    link(coords.outputs["Object"], dims.inputs[0])
    noise = add("TexNoise", -790, 260)
    noise.inputs["Scale"].default_value = freq
    noise.inputs["Detail"].default_value = detail
    noise.inputs["Roughness"].default_value = 0.58
    noise.inputs["Distortion"].default_value = 0.21 if flax else 0.09
    link(dims.outputs[0], noise.inputs["Vector"])
    col = add("ValToRGB", -570, 260)
    base = m.diffuse_color[:3]
    for k, e in enumerate(col.color_ramp.elements):
        e.position = 0.23 + 0.5 * k
        e.color = tuple(c * (1 + contrast * (2 * k - 1)) for c in base) + (1,)
    if flax:
        e = col.color_ramp.elements.new(0.43)
        e.color = tuple(c * (1 + 0.14 * contrast) for c in base) + (1,)
    link(noise.outputs[0], col.inputs[0])
    link(col.outputs[0], b.inputs["Base Color"])
    if bump:
        relief = add("Bump", -450, -110)
        relief.inputs["Distance"].default_value = bump
        relief.inputs["Strength"].default_value = 0.42
        link(noise.outputs[0], relief.inputs["Height"])
        link(relief.outputs[0], b.inputs["Normal"])
    return m


def wood(name, col, axis=0):
    stretch = [9, 9, 9]
    stretch[axis] = 0.7
    return texture(mat(name, col, 0.55), stretch, 3.7, 0.48, 0.0048, 3, True)


def family(key, tones, recipe=mat):
    return [recipe(f"{key} {i + 1:02}", tone) for i, tone in enumerate(tones.split())]


FLAX = family("Fir · X", "92633e 845635 794b32 a37049 8e5e40 805132", wood)
TEAK = family(
    "Cypress · Y", "845332 9c6f4b a77a50 744932 673d2a 8b5f3e", lambda key, c: wood(key, c, 1)
)
POST = family("Chestnut · Z", "64452f 755139 624030 906443", lambda key, c: wood(key, c, 2))
PINE = wood("Cut pine", "c2925b")
BAMBOO = wood("Oiled bamboo", "a48148", 2)
PALE = wood("Pale bamboo", "d5ac70", 1)
HEART = wood("Dark heart", "4f3326")
WET = wood("Tarred keel", "3a3027", 1)
BLACK = mat("Lampblack", "252225")
INK = mat("Ink", "32292a")
SHADOW = mat("Deep shop", "1f1a1b")
IRON = mat("Wrought iron", "373532", 0.44, 0.52)
BRONZE = mat("Weathered bronze", "927049", 0.4, 0.62)
BRASS = mat("Brass pin", "d1a156", 0.35, 0.68)
CARMINE = texture(mat("Red lacquer", "963e29", 0.45), freq=7, contrast=0.22)
VERMILION = mat("Seal ink", "be512d")
LIME = texture(mat("Clay and lime", "cfb896"), freq=1.2, contrast=0.17, bump=0.013, detail=4)
STONE = family(
    "Cut stone",
    "928470 a18c74 807869 a59a83 887867 978d79",
    lambda k, c: texture(mat(k, c), freq=2.75, bump=0.011, detail=3),
)
GROUND = texture(mat("Dry earth", "b29871"), freq=1.27, contrast=0.32, bump=0.012, detail=4)
MOSS = mat("Water stain", "4e5240")
BARK = texture(mat("Bark", "554334"), stretch=(5, 5, 0.8), contrast=0.6, bump=0.016, detail=3)
TILE = family(
    "Tile",
    "555957 484d4d 59615f 414446 646963 585b56",
    lambda k, c: texture(mat(k, c, 0.58), freq=8, bump=0.002),
)
PAPER = texture(mat("Hemp paper", "ecd39e"), freq=13, contrast=0.14, bump=0.0006)
HEMP = texture(mat("Hemp", "ad8959"), freq=45, contrast=0.5, bump=0.002)
LINE = texture(mat("Dark hemp", "765032"), freq=36, contrast=0.5, bump=0.0026)
STRAW = family(
    "Straw",
    "b48b50 caa668 a78050 c19d62",
    lambda k, c: texture(mat(k, c), stretch=(1, 10, 6), freq=5, contrast=0.42, bump=0.004),
)
DYE = family(
    "Plant dye",
    "48656a c7ab79 a24d32 748470 723e39 d39a42 344653 e1d4b5 98725b 5d625c 2f5556 af6941 bfc5b3 767f84",
    lambda k, c: texture(mat(k, c, 0.84), stretch=(1, 1, 1.25), freq=33, contrast=0.1, bump=0.00055),
)
