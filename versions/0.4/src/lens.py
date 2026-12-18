"""One continuous simulation. Cameras are native timeline marker cuts."""

from form import *


def motion(id, t, k):
    start, end = CUTS[id]
    x, y, angle = course(t)

    def local(a):
        return V(ship_xyz(t, a))

    def move(a, b):
        return mix(V(a), V(b), k)

    def ref(a, b):
        return local(move(a, b))

    if id == "reach":
        return (
            move((-27, -42.8, 13.12), (-19.6, -24.27, 8.42)),
            ref((0, 1.98, 5.16), (0, 1.7, 5.746)),
            28,
            0,
        )
    if id == "tow":
        return (
            move((11.35, -28.1, 2.789), (12.06, -18.39, 2.585)),
            move((19.32, -25.43, 2.621), (19.32, -20.882, 2.575)),
            45,
            3.6,
        )
    if id == "hull":
        return (
            ref((-7.22, 12.27, 0.72), (-7.913, 5.362, 0.992)),
            ref((-1.234, 6.129, 1.331), (-2.25, 3.331, 1.257)),
            29.4,
            5.7,
        )
    if id == "street":
        return move((-24, 1, 3.46), (-16, 1.60, 3.6)), move((-12, 0, 3.53), (-6, -0.7, 5.81)), 38, 5
    if id == "look":
        return (
            move((-4.25, -8.24, 7.88), (-2.26, -7.75, 7.78)),
            move((0, -4.04, 7.52), (1.2, -4.04, 7.49)),
            50,
            3.5,
        )
    if id == "bow":
        return (
            ref((-7.676, 11.47, 2.56), (-8.761, 7.20, 3.35)),
            ref((-0.461, 5.714, 2.998), (-0.438, 7.389, 3.734)),
            mix(35, 32.6, k),
            5.6,
        )
    if id == "coil":
        eye = move((1.87, -5.541, 9.58), (1.46, -4.97, 9.32))
        # An even angular tilt follows the falling coil from hand to water.
        # Interpolating 3D targets alone favoured the distant end too soon.
        a, b = V((-0.38, -4.29, 7.522)) - eye, V((-1.514, -6.786, 2.51)) - eye
        u = 0.76 * smooth(k, 0.0, 0.91) + 0.24 * clamp(k / 0.91)
        aim = a.normalized().slerp(b.normalized(), u) * mix(a.length, b.length, u)
        return eye, eye + aim, 29.1, 6.3
    if id == "scroll":
        return (
            move((-38.25, -27.41, 18.97), (-39.45, -20.14, 19.62)),
            move((-0.088, -6.977, 3.811), (0.223, -6.35, 3.916)),
            mix(47.21, 49.71, k),
            0,
        )
    if id == "haul":
        return (
            ref((-4.76, -0.42, 3.48), (-4.5, 1.12, 3.69)),
            ref((-0.44, 2.03, 3.17), (-0.48, 2.03, 3.21)),
            44,
            4.25,
        )
    if id == "step":
        return ref((-6.41, -10.58, 4.99), (-5.49, -11.3, 4.41)), local(spar(t, 0.928)), 36, 5.3
    if id == "align":
        return move((-4, -4.61, 14), (-2.5, -5.42, 14.8)), ref((0, 0.9, 2), (0, -1, 2)), 29, 0
    if id == "belly":
        return (
            ref((-0.61, 6.72, 2.41), (-0.565, 6.73, 2.51)),
            ref((0.05, 3.34, 6.01), (-0.19, 2.09, 4.12)),
            20,
            0,
        )
    if id == "out":
        return (
            move((-5.4, 14.6, 1.4), (-8.1, 18.9, 3.2)),
            ref((0, 4.5, 2.02), (-0.18, 4, 2.51)),
            41,
            0,
        )
    if id == "relief":
        return (
            move((3.71, 8.2, 7.92), (0.27, 8.5, 7.96)),
            move((1, 4.06, 7.54), (-2.4, 3.75, 7.46)),
            49,
            3.6,
        )
    if id == "wake":
        return (
            ref((-3.6, -12.91, 1.46), (-5.6, -12.45, 1.59)),
            ref((-0.18, -9.31, 0.51), (-0.26, -9.56, 0.37)),
            40,
            4,
        )
    if id == "part":
        return move((-7.5, 1, 11), (-27, -9, 24)), move((0, 19.4, 2.66), (-0.4, 10.5, 3.36)), 36, 0
    raise KeyError(id)


def cameras():
    section("01  光与机位   •   Cameras")
    for idx, (slug, dur, name, note) in enumerate(EDL):
        start, end = CUTS[slug]
        data = bpy.data.cameras.new(f"{idx + 1:02} · {name}")
        data.clip_start = 0.04
        data.clip_end = 410
        data.display_size = 0.26
        c = obj(f"CAM {idx + 1:02}  {name}   •   {slug}", data)
        prev = None
        for f in samples(start - 2, end + 2, 1):
            t = seconds(f)
            k = (f - start) / (end - start)
            k = 0.77 * k + 0.23 * smooth(k)
            eye, aim, mm, stop = motion(slug, t, k)
            ray = aim - eye
            rot = ray.to_track_quat("-Z", "Y").to_euler()
            if prev:
                rot.make_compatible(prev)
            key(c, f, location=eye, rotation_euler=rot)
            prev = rot
            key(data, f, lens=mm)
            if stop:
                data.dof.use_dof = True
                data.dof.aperture_fstop = stop
                data.dof.aperture_blades = 8
            key(data.dof, f, focus_distance=ray.length)
        linear(c)
        linear(data)
        mark = S.timeline_markers.new(f"{idx + 1:02} · {name}", frame=start)
        mark.camera = c
        if idx == 0:
            S.camera = c
