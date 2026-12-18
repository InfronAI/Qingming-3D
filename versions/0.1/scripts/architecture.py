from palette import *
from frontage import lantern, merchant, side_panels, plaque
from forms import hoop, sweep, cubic
from functools import lru_cache


@lru_cache(None)
def roof_mesh(w, d, rise, fine):
    # Rectangular hip roof. Each course follows the lifted corners.
    g = Mesh()
    for side in range(4):

        def point(u, v):
            z = rise * max(0, 1 - v) ** 1.65 + 0.47 * abs(u) ** 5 * v**2
            x = u * (w - d + d * v) / 2 if side % 2 == 0 else u * d * v / 2
            y = -d * v / 2 if side % 2 == 0 else -(w - d + d * v) / 2
            return [(x, y, z), (-y, x, z), (-x, -y, z), (y, -x, z)][side]

        nx = int((w if side % 2 == 0 else d) / 0.23) if fine else 8
        ny = 8 if fine else 4
        for i in range(nx):
            u = 2 * i / nx - 1
            u2 = u + 2 / nx
            for j in range(ny):
                a, b = (j + 0.001) / ny, (j + 1.016) / ny
                p, q, r, s = point(u, a), point(u, b), point(u2, b), point(u2, a)
                g.part([p, q, r, s], [(0, 1, 2, 3)], random.choice(tiles[:3]) if fine else tiles[0])
                if fine:
                    # Restrained taper to prevent the tile rolls merging at the crest.
                    g.tube(
                        p,
                        q,
                        min(0.059, 0.018 + 0.078 * a),
                        tiles[0],
                        min(0.059, 0.018 + 0.078 * b),
                        n=8,
                    )
                    lap = V((0, 0, 0.021))
                    g.tube(V(q) + lap, V(r) + lap, 0.014, tiles[3], n=6)
                    if j == ny - 1:
                        g.tube(q, r, 0.059, tiles[2], n=8)
                        normal = V(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))[side])
                        c = V(q) + V((0, 0, 0.047))
                        g.tube(c, c + normal * 0.145, 0.069, tiles[0], n=10)
                        g.tube(c + normal * 0.13, c + normal * 0.158, 0.077, tiles[3], n=12)
                        g.tube(c + normal * 0.154, c + normal * 0.166, 0.055, tiles[1], n=12)
                        g.tube(c + normal * 0.16, c + normal * 0.172, 0.029, tiles[3], n=8)
            g.beam(point(u, 1), point(u2, 1), 0.15, timber)
            if fine:
                g.beam(point(u, 1), point(u2, 1), 0.125, oak, 0.19)
        for j in range(ny):
            g.tube(point(1, j / ny), point(1, (j + 1) / ny), 0.125, tiles[3])
        tip = V(point(1, 1))
        curl = V((tip.x, tip.y, 0)).normalized()
        sweep(
            g,
            cubic(
                tip,
                tip + curl * 0.29 + V((0, 0, 0.06)),
                tip + curl * 0.42 + V((0, 0, 0.3)),
                tip + curl * 0.4 + V((0, 0, 0.526)),
                9,
            ),
            [0.126 - 0.106 * k / 9 for k in range(10)],
            tiles[3],
            9,
        )
        if fine:
            for k0 in (0.828, 0.89, 0.949):
                g.ball(V(point(1, k0)) + V((0, 0, 0.124)), (0.065, 0.065, 0.102), tiles[1], 10, 6)
    g.box((0, 0, rise), ((w - d) + 0.45, 0.32, 0.37), tiles[0])
    for k in (-1, 1):
        p = V((k * (w - d) / 2, 0, rise))
        sweep(
            g,
            cubic(
                p,
                p + V((k * 0.23, 0, 0.04)),
                p + V((k * 0.48, 0, 0.231)),
                p + V((k * 0.35, 0, 0.561)),
                10,
            ),
            [0.226 - 0.016 * i for i in range(11)],
            tiles[0],
            10,
        )
        if fine:
            g.ball(p + V((k * 0.214, 0, 0.222)), (0.106, 0.142, 0.135), tiles[2], 12, 8)
    return g


roof_data = {}


def roof(parent, p, w, d, rise, fine=True):
    spec = w, d, rise, fine
    if spec not in roof_data:
        o = roof_mesh(*spec).out("Tile roof", p, parent)
        roof_data[spec] = o.data
    else:
        o = obj("Tile roof", roof_data[spec], p, parent)
    return o


def house(p, rot, stories=2, fine=True, idx=0):
    par = obj("Shop" if fine else "Quarter", None, p, r=(0, 0, rot))
    g = Mesh()
    if not fine:
        idx = int(abs(p[0] + p[1]) * 7 + 3 * stories) % 10
        par.scale.z = 0.883 + 0.043 * (idx % 6)
    post = [timber, wood, red, wood, timber][idx % 5]
    plaster = grain_plaster(idx)
    for floor in range(stories):
        z = 3.36 * floor
        g.box((0, 0.45, z + 1.65), (6.56, 4.84, 3.3), plaster if floor else timber)
        g.box((0, 0, z + 0.08), (7, 6, 0.16), wood)
        for dz in (0.25, 2.75, 3.04, 3.26):
            g.box((0, 0, z + dz), (6.87, 5.85, 0.16), post)
        for x in (-3.3, -1.1, 1.1, 3.3):
            for y in (-2.81, 2.81):
                g.tube((x, y, z), (x, y, z + 3.4), 0.126, post, n=10)
                if fine:
                    for j in range(3):
                        g.box(
                            (x, y, z + 2.78 + j * 0.19),
                            (0.37 + j * 0.38, 0.48 + j * 0.42, 0.16),
                            [wood, post, oak][j],
                        )
                    g.box((x, y, z + 0.22), (0.33, 0.33, 0.36), brick)
        for k in (-1, 1):
            for yy in (-1.7, 0.05, 1.76):
                g.box((k * 3.32, yy, z + 1.5), (0.12, 1.64, 2.7), plaster)
                g.box((k * 3.4, yy, z + 1.7), (0.06, 1.2, 1.42), timber)
                side_panels(g, z, k, yy, idx, fine)
                if not floor and fine:
                    for h in [0.24, 0.56]:
                        g.box((k * 3.41, yy, h), (0.16, 1.67, 0.114), post)
        for x in (-2.2, 0, 2.2):
            g.box((x, -2.03, z + 1.5), (2.1, 0.14, 2.81), ink)
            if floor or x or not fine:
                g.box((x, -2.22, z + 0.57), (2.1, 0.15, 1), post)
                g.box(
                    (x, -2.17, z + 1.83), (1.98, 0.11, 1.56), paper if floor and idx % 2 else bark
                )
                if not fine:
                    for j in range(-3, 4):
                        g.box((x + 0.271 * j, -2.267, z + 1.84), (0.063, 0.087, 1.61), wood)
                    for j in (-0.715, 0.715):
                        g.box((x, -2.267, z + 1.84 + j), (2.046, 0.088, 0.087), post)
                if fine:
                    for j in range(-6, 7):
                        g.box((x + 0.155 * j, -2.27, z + 1.83), (0.05, 0.07, 1.74), wood)
                    for j in (-0.85, -0.63, 0.63, 0.85):
                        g.box((x, -2.29, z + 1.83 + j), (2, 0.08, 0.065), wood)
        if floor:
            g.box((0, -3.12, z + 0.97), (6.8, 0.13, 0.14), post)
            for j in range(-15, 16):
                g.box((j * 0.22, -3.12, z + 0.52), (0.075, 0.08, 0.9), post)
        if floor == stories - 1 or fine:
            roof(par, (0, 0, z + 3.36), 8, 7.4, 1.86 if floor == stories - 1 else 1.08, fine)
    if fine:
        merchant(g, par, idx, sign)
    g.out("Joinery", parent=par)
    return par


def grain_plaster(idx):
    name = "Plaster " + str(idx % 5)
    old = bpy.data.materials.get(name)
    if old:
        return old
    return grain(mat(name, ["d7c6a4", "ccad87", "ead7aa", "c1ab86", "dbbf95"][idx % 5]), 3, 0.19)


glyph_cache = {}
font = None


def sign(par, label, p, size):
    global font
    if (label, size) in glyph_cache:
        return obj(label, glyph_cache[label, size], p, par, (pi / 2, 0, 0))
    if not font:
        path = ROOT / "assets" / "Market.otf"
        if not path.exists():
            raise FileNotFoundError(path)
        font = bpy.data.fonts.load(str(path))
    data = bpy.data.curves.new(label, "FONT")
    data.body = label
    data.font = font
    data.align_x = "CENTER"
    data.align_y = "CENTER"
    data.size = size * 2.76
    data.extrude = 0.007
    data.materials.append(gilt)
    o = obj(label, data, p, par, (pi / 2, 0, 0))
    bpy.context.view_layer.update()
    mesh = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o, do_unlink=True)
    glyph_cache[label, size] = mesh
    return obj(label, mesh, p, par, (pi / 2, 0, 0))


def pagoda(p, scale=1):
    parent = obj("River pagoda", None, p, r=(0, 0, 0.28))
    parent.scale = (scale,) * 3
    g = Mesh()
    for i in range(5):
        w = 7 - i * 0.84
        z = i * 2.56
        g.box((0, 0, z + 1.26), (w, w, 2.52), lime)
        for k in (-1, 1):
            for j in range(-2, 3):
                x = j * w * 0.245
                g.box((x, k * w / 2, z + 1.26), (0.17, 0.24, 2.55), red)
                g.box((k * w / 2, x, z + 1.26), (0.24, 0.17, 2.55), red)
                if abs(j) < 2:
                    g.box((x + 0.25, k * w / 2, z + 1.36), (0.42, 0.12, 1.26), bark)
                    g.box((k * w / 2, x + 0.25, z + 1.36), (0.12, 0.42, 1.26), bark)
        for k in (-1, 1):
            rail = w * 0.5 + 0.528
            for v in (0.15, 0.82):
                if i > 0:
                    g.box((0, k * rail, z + v), (2 * rail + 0.075, 0.1, 0.12), timber)
                    g.box((k * rail, 0, z + v), (0.1, 2 * rail + 0.075, 0.12), timber)
            if i:
                for j in range(-9, 10):
                    g.box((j * rail / 9, k * rail, z + 0.412), (0.073, 0.092, 0.874), red)
                    g.box((k * rail, j * rail / 9, z + 0.412), (0.092, 0.073, 0.874), red)
            for j in range(-4, 5):
                for dz, width in [(2.08, 0.26), (2.24, 0.48), (2.41, 0.63)]:
                    g.box(
                        (j * w * 0.121, k * (w * 0.5 + 0.12), z + dz),
                        (width, width + 0.26, 0.158),
                        oak if dz == 2.24 else timber,
                    )
                    g.box(
                        (k * (w * 0.5 + 0.12), j * w * 0.121, z + dz),
                        (width + 0.26, width, 0.158),
                        oak if dz == 2.24 else timber,
                    )
            for side in (-1, 1):
                x, y = k * (rail + 0.832), side * (rail + 0.832)
                g.tube((x, y, z + 2.978), (x, y, z + 2.28), 0.013, bark)
                g.lathe(
                    (x, y, z + 2.37),
                    [(0.123, -0.115), (0.097, -0.059), (0.061, 0.06), (0.014, 0.088)],
                    gilt,
                    10,
                )
        g.box((0, 0, z + 0.062), (w + 1.2, w + 1.2, 0.152), timber)
        roof(parent, (0, 0, z + 2.49), w + 2.6, w + 2.6, 1.9 if i < 4 else 3, True)
    g.lathe((0, 0, 15.68), [(0.4, 0), (0.16, 0.4), (0.28, 0.6), (0.04, 2.35)], gilt)
    for i in range(7):
        radius = 0.32 - 0.032 * i
        g.lathe(
            (0, 0, 16.26 + 0.196 * i),
            [(radius, -0.04), (radius, 0.06), (radius * 0.6, 0.094)],
            gilt,
            14,
        )
    g.out("Tower", parent=parent)
