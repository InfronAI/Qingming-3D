"""Rasterise the native Blender puppets at *one* point in time per frame.

The Metal pass has no access to a previous or following frame. It returns
linear light to Blender so that proofs and offline Cycles references share
the same camera, AgX transform and exposure.
"""

from pathlib import Path
import ctypes as C
import os, sys, time, math, hashlib, subprocess
import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SHADERS = HERE / "metal"
BUILD = ROOT / "work/compiled"
DEFAULT = (2160, 1080, 2, 4096, 3072, 1536, 5)
SCREEN = (1200, 600, 1, 2048, 1536, 768, 4)


def link():
    BUILD.mkdir(parents=True, exist_ok=True)
    src = SHADERS / "Frame.mm"
    lib = BUILD / (
        "frame-" + hashlib.sha256(src.read_bytes()).hexdigest()[:12] + ".dylib"
    )
    if not lib.exists():
        tmp = lib.with_suffix(".%d.dylib" % os.getpid())
        subprocess.run(
            [
                "clang++",
                "-std=c++17",
                "-O3",
                "-fobjc-arc",
                "-framework",
                "Metal",
                "-framework",
                "Foundation",
                "-dynamiclib",
                str(src),
                "-o",
                str(tmp),
            ],
            check=True,
        )
        tmp.replace(lib)
    a = C.CDLL(str(lib))
    for name, r, args in [
        ("lastIssue", C.c_char_p, []),
        ("openStage", C.c_void_p, [C.c_char_p] + [C.c_int] * 7),
        ("storage", C.c_void_p, [C.c_void_p, C.c_int, C.c_size_t]),
        ("instant", C.c_int, [C.c_void_p] + [C.c_int] * 3),
        ("closeStage", None, [C.c_void_p]),
    ]:
        f = getattr(a, name)
        f.argtypes = args
        f.restype = r
    return a


def unit(v):
    return np.asarray(v, dtype="f") / np.linalg.norm(v)


def read(data, key, n=3, t="f"):
    v = np.empty(len(data) * n, dtype=t)
    data.foreach_get(key, v)
    return v.reshape(-1, n) if n > 1 else v


def pigment(m):
    out = np.zeros((4, 4), "f")
    out[0, :3] = m.diffuse_color[:3]
    out[0, 3] = m.roughness
    out[2, 0] = m.metallic
    if m.get("grain"):
        nodes = m.node_tree.nodes
        scale = next(n for n in nodes if n.type == "VECT_MATH")
        tex = next(n for n in nodes if n.type == "TEX_NOISE")
        color = next(n for n in nodes if n.type == "VALTORGB").color_ramp
        bump = next((n for n in nodes if n.type == "BUMP"), None)
        out[1, :3] = (
            np.array(scale.inputs[1].default_value[:])
            * tex.inputs["Scale"].default_value
        )
        out[1, 3] = 1 - color.elements[0].color[0] / max(out[0, 0], 0.00001)
        if bump:
            out[2, 1] = bump.inputs["Distance"].default_value
    if m.name.startswith("Bian water") or m.get("river"):
        out[2, 2] = 1.0
    if m.get("glow"):
        out[3, :3] = m["glow"][:3]
    return out


def vertices(dest, mesh, water):
    assert len(mesh.vertices) == len(dest)
    dest[:, :3] = read(mesh.vertices, "co")
    dest[:, 4:7] = read(mesh.vertices, "normal")
    if water and mesh.attributes.get("wash"):
        dest[:, 7] = read(mesh.attributes["wash"].data, "value", 1)


def topology(dest, mesh, offset, actor, palette):
    t = mesh.loop_triangles
    faces = read(t, "polygon_index", 1, "i")
    mats = read(mesh.polygons, "material_index", 1, "i")
    smooth = read(mesh.polygons, "use_smooth", 1, "?")
    lut = np.array(
        [palette.get(m.name, 0) if m else 0 for m in mesh.materials] or [0], "I"
    )
    dest[:, :3] = read(t, "vertices", 3, "i") + offset
    dest[:, 3] = (actor << 16) | (lut[mats] + smooth.astype("I") * 32768)[faces]


def shadow(u, i, sun, target, extent, res):
    sun = unit(sun)
    across = unit(np.cross([0, 0, 1], sun))
    down = np.cross(across, sun)
    r = u[16 + 3 * i : 19 + 3 * i]
    r[:, :3] = np.stack([across / extent, down / extent, -sun / 240.0])
    r[:, 3] = 0.5 - r[:, :3] @ target
    r[:2, 3] = np.round(r[:2, 3] * res) / res
    u[i + 40] = (*sun, extent)


class Stage:
    def __init__(self, scene, params=DEFAULT):
        self.s = scene
        self.params = params[:7]
        self.passes = params[7] if len(params) > 7 else 1
        params = self.params
        w, h, *_ = params
        self.lib = link()
        self.p = self.lib.openStage((SHADERS / "River.metal").read_bytes(), *params)
        if not self.p:
            raise ValueError(self.lib.lastIssue().decode())
        self.uni = self.storage(4, (64, 4), reuse=True)
        self.pixels = self.storage(5, (w * h * 4,), reuse=True)
        self.image = bpy.data.images.new(
            "Single instant", w, h, float_buffer=True, alpha=True
        )
        self.image.colorspace_settings.name = "Linear Rec.709"
        self.prepare()

    def close(self):
        if self.p:
            self.lib.closeStage(self.p)
            self.p = None
            bpy.data.images.remove(self.image)

    def storage(self, i, shape, kind="f", reuse=False):
        count = int(np.prod(shape))
        ptr = self.lib.storage(self.p, i, 0 if reuse else count * 4)
        if not ptr:
            raise ValueError(self.lib.lastIssue().decode())
        return (
            np.ctypeslib.as_array((C.c_float * count).from_address(ptr))
            .view(kind)
            .reshape(shape)
        )

    def prepare(self):
        graph = bpy.context.evaluated_depsgraph_get()
        scene = self.s
        materials = list(bpy.data.materials)
        palette = {m.name: i for i, m in enumerate(materials, 1)}
        assert len(palette) < 32767
        self.pig = self.storage(3, (len(materials) + 1, 4, 4))
        self.pig[0, 0] = (0.17, 0.12, 0.075, 0.66)
        for i, m in enumerate(materials, 1):
            self.pig[i] = pigment(m)
        self.actors = []
        self.moving = []
        fixed = {}
        objects = []
        nv = nf = 0
        for ob in scene.objects:
            if ob.type not in ("MESH", "FONT", "CURVE", "SURFACE"):
                continue
            if ob.hide_render and not ob.animation_data:
                continue
            if all(c.hide_render for c in ob.users_collection):
                continue
            ev = ob.evaluated_get(graph)
            temporary = ev.type != "MESH"
            m = ev.to_mesh() if temporary else ev.data
            if m is None or not len(m.polygons):
                continue
            water = any(
                x and (x.name.startswith("Bian water") or x.get("river"))
                for x in m.materials
            )
            moving = bool(getattr(ob.data, "shape_keys", None)) or any(
                md.type == "NODES" for md in ob.modifiers
            )
            m.calc_loop_triangles()
            count = len(m.loop_triangles)
            key = (
                ob.as_pointer()
                if moving or ob.modifiers or temporary
                else ob.data.as_pointer()
            )
            if key not in fixed:
                fixed[key] = nv
                nv += len(m.vertices)
            objects.append((water, ob, m, fixed[key], count, moving, temporary))
            nf += count
        assert 0 < len(objects) < 65535
        self.vertex = self.storage(0, (nv, 8))
        self.vertex[:, 3] = 1
        self.vertex[:, 7] = 0
        self.faces = self.storage(1, (nf, 4), "I")
        self.xform = self.storage(2, (len(objects), 3, 4))
        seen = set()
        tri = 0
        self.nsolid = 0
        for water, ob, m, start, count, moving, temporary in sorted(
            objects, key=lambda x: x[0]
        ):
            v = self.vertex[start : start + len(m.vertices)]
            if start not in seen:
                vertices(v, m, water)
                seen.add(start)
            topology(self.faces[tri : tri + count], m, start, len(self.actors), palette)
            if moving:
                self.moving.append((ob, v, water))
            self.actors.append(ob)
            tri += count
            if not water:
                self.nsolid = tri
            if temporary:
                ob.evaluated_get(graph).to_mesh_clear()
        assert tri == nf
        print(
            "Set",
            len(objects),
            "objects",
            nv,
            "vertices",
            nf,
            "triangles",
            len(self.moving),
            "deformable",
            flush=True,
        )

    def optics(self, sample):
        w, h, ss, key, near, res, nsky = self.params
        scene = self.s
        cam = scene.camera
        lens = cam.data
        matrix = np.array(cam.matrix_world.normalized(), dtype="f")
        eye = matrix[:3, 3]
        axis = -matrix[:3, 2]
        distance = float(cam.get("distance", lens.dof.focus_distance))
        distance = max(0.1, min(100.0, distance))
        target = eye + axis * distance
        cone = 2 * lens.lens / lens.sensor_width
        focal = lens.lens * 0.001
        ap = (
            focal * cone * w / (4 * lens.dof.aperture_fstop * (1 - focal / distance))
            if lens.dof.use_dof
            else 0.0
        )
        sun = next(
            (
                o
                for o in scene.objects
                if o.type == "LIGHT" and o.data.type == "SUN" and not o.hide_render
            ),
            None,
        )
        light = (
            unit(np.array(sun.matrix_world.col[2][:3])) if sun else unit([-18, -12, 21])
        )
        intensity = sun.data.energy if sun else 5.1
        tint = tuple(sun.data.color) if sun else (1, 0.83, 0.63)
        u = self.uni
        u.fill(0)
        count = self.passes
        count_inv = 1.0 / count
        u[12] = (sample, count, count_inv, 0.0)
        radius = sun.data.angle * 0.5 if sun else 0.051
        if count > 1:
            # These samples share the exact evaluated surface and shutter
            # instant. A stratified film cell, lens disk and solar disk keep
            # fine cords and defocused highlights stable on lateral tracks.
            a = (sample + 0.5) * count_inv
            angle = 2.39996322973 * sample + 0.021
            r = radius * math.sqrt(a) * 0.955
            sun_x = unit(np.cross([0.0, 0.0, 1.0], light))
            sun_y = np.cross(sun_x, light)
            light = unit(
                light + r * (math.cos(angle) * sun_x + math.sin(angle) * sun_y)
            )
            radius *= 0.44
            u[13, 0] = (a - 0.5) * 2 / (ss * w)
            rho = sum(((sample >> j) & 1) * (0.5 ** (j + 1)) for j in range(10))
            u[13, 1] = (rho - 0.5 + 0.5 / count) * 2 / (ss * h)
            if ap:
                # Gather the remaining circle of confusion in image space.
                v = 2.39996322973 * (sample + 1) + 2.0
                lens_radius = (
                    focal * 0.5 / lens.dof.aperture_fstop * math.sqrt(1 - a) * 0.53
                )
                dx = math.cos(v) * lens_radius
                dy = math.sin(v) * lens_radius
                eye = eye + matrix[:3, 0] * dx + matrix[:3, 1] * dy
                u[13, 0] += dx * cone / distance
                u[13, 1] += dy * cone * 2 / distance
                ap *= 0.85
        u[0] = (*eye, lens.clip_start)
        u[1] = (*matrix[:3, 0], cone)
        u[2] = (
            *matrix[:3, 1],
            (scene.frame_current - 1) / scene.render.fps
            + float(scene.get("offset", 0)),
        )
        u[3] = (*axis, distance)
        u[4] = (*light, intensity)
        u[5] = (*tint, float(scene.get("gain", 1.0)))
        u[6] = (*scene.get("skylight", (1.0, 1.0, 1.0)), ap)
        u[7] = (*scene.get("horizon", (0.97, 0.96, 0.85)), 0.936)
        u[8] = (w, h, ss, nsky)
        u[9] = (int(scene.get("reflection", True)), 1, 0.99, float(cam.get("limit", 9)))
        u[10] = (radius, 0.058, 0.61, float(scene.get("bounce", 1.0)))
        u[11] = (scene.get("mist_start", 13.0), scene.get("mist_depth", 175.0), 0, 0)
        size = max(0.63, float(cam.get("pool", 2 * distance / cone)))
        shadow(u, 0, light, target, min(174, max(20, size * 3.4)), key)
        shadow(u, 1, light, target, size * 1.42, near)
        for i in range(nsky):
            # Four upper and two lower directions at full quality. Sample
            # the whole sphere, including sunlight returned from the quay.
            upper = max(1, nsky - 2)
            group = upper if i < upper else nsky - upper
            j = i if i < upper else i - upper
            k = sample * group + j
            angle = 0.69 + 2.39996322973 * k + float(i >= upper) * 0.79
            z = (j + (sample * 0.754877666 + 0.57) % 1) / group
            if i >= upper:
                z = -(0.29 + 0.71 * z)
            d = math.sqrt(1 - z * z)
            shadow(
                u,
                2 + i,
                (d * math.cos(angle), d * math.sin(angle), z),
                target,
                max(3.4, size * 1.84),
                res,
            )

    def expose(self, frame, path=None, bits=8):
        t0 = time.perf_counter()
        self.s.frame_set(frame)
        graph = bpy.context.evaluated_depsgraph_get()
        actors = {o: o.evaluated_get(graph) for o in self.actors}
        for ob, verts, water in self.moving:
            if not ob.hide_render:
                vertices(verts, actors[ob].data, water)
        self.xform[:] = np.array(
            [ob.matrix_world for ob in actors.values()], dtype="f"
        )[:, :3]
        for idx, ob in enumerate(self.actors):
            if ob.hide_render:
                self.xform[idx] = 0
        t1 = time.perf_counter()
        for sample in range(self.passes):
            self.optics(sample)
            if not self.lib.instant(
                self.p, self.nsolid, len(self.faces), int(self.uni[9, 0])
            ):
                raise ValueError(self.lib.lastIssue().decode())
        t2 = time.perf_counter()
        if path:
            self.save(path, bits)
        t3 = time.perf_counter()
        print(
            "FRAME",
            frame,
            *(round(x, 3) for x in (t1 - t0, t2 - t1, t3 - t2, t3 - t0)),
            flush=True,
        )
        return t3 - t0

    def save(self, path, bits=8):
        s = self.s
        self.image.pixels.foreach_set(self.pixels)
        s.render.image_settings.file_format = "PNG"
        s.render.image_settings.color_mode = "RGB"
        s.render.image_settings.color_depth = str(bits)
        s.render.image_settings.compression = 8 if bits == 16 else 32
        self.image.save_render(str(Path(path).resolve()), scene=s)


if __name__ == "__main__":
    t = time.perf_counter()
    scene = bpy.context.scene
    name, cfg, *frames = sys.argv[sys.argv.index("--") + 1 :]
    params = (
        DEFAULT
        if cfg == "full"
        else SCREEN
        if cfg == "proof"
        else tuple(map(int, cfg.split(",")))
    )
    scene.frame_set(int(frames[0]))
    set_ = Stage(scene, params)
    print("READY", round(time.perf_counter() - t, 2), flush=True)
    try:
        for f in map(int, frames):
            set_.expose(
                f,
                ROOT / f"work/lab/{name}-{f}.png",
                int(os.environ.get("PROOF_BITS", "8")),
            )
    finally:
        set_.close()
