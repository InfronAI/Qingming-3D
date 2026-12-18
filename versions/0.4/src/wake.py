"""Boat/water coupling. The river remains one continuous surface. Displacement
combines quadrature waves (river.py), two moving hull waves, a rudder race and
pairs of free, expanding wavelets at each sweep. The latter stay at the world
coordinates of their respective contacts as the vessel turns away. A foam
field is stored on the same mesh and broken up in the material at shading time.
"""

from fields import *
from paint import mat
from kinetic import *
import deck

CASES = []
for sign, y, lag in deck.OARS:
    pivot, _, _, _ = deck.stroke(0, sign, y, lag)
    ang = acos(clamp((asin(pivot.z / deck.BLADE) - 0.691) / 0.235, -1, 1))
    for entry in (-1, 1):
        t = (entry * ang - lag) * deck.PERIOD / tau
        p, d, _, _ = deck.stroke(t, sign, y, lag)
        CASES.append((t, p + d * deck.BLADE, entry, sign))


def wavelet(t, event):
    hit, tip, kind, side = event
    age = (t - hit) % deck.PERIOD
    xy = root_matrix(t - age) @ tip
    xy.y += 0.296 * age
    xy.x += side * 0.054 * age
    radius = 0.083 + 0.746 * age
    intensity = (1.0 if kind < 0 else 0.762) * ramp(age, 0, 0.147, 1.144, 2.438) * exp(-age * 0.956)
    return (xy.x, xy.y, radius, intensity)


def locator(t):
    x, y, a = course(t)
    vx, vy, _ = course(t + 0.095)
    ux, uy, _ = course(t - 0.095)
    # A weak downstream current. Turning at low speed maintains a small side wash.
    relative = hypot((vx - ux) / 0.19, (vy - uy) / 0.19 - 0.229)
    data = dict(X=x, Y=y, Heading=a, Time=t, Energy=clamp(0.214 + 0.659 * relative, 0.234, 1.102))
    if TYPE == "world":
        from fleet import ferry_track, scull

        p, r = ferry_track(t)
        c, d, _ = scull(t)
        v = V(p) + Euler(r).to_matrix() @ (c - d * c.z / d.z)
        data.update(BoatX=p[0], BoatY=p[1], BoatZ=r[2], ScullX=v.x, ScullY=v.y)
    return data


def field(water):
    inputs = [(name, "Float", float(v)) for name, v in locator(0).items()]
    for i in range(len(CASES)):
        inputs.extend([(str(i + 1) + k, "Float", 0.0) for k in "XYRA"])
    g = Field("水纹 · Vessel and free wavelets", inputs)
    add, sub, mul, sq, fit, sat, op = g.add, g.sub, g.mul, g.sq, g.fit, g.saturate, g.op

    def bell(x, b):
        return op("EXPONENT", mul(sq(x), -b))

    def product(u, *v):
        a = u
        for m in v:
            a = mul(a, m)
        return a

    def crest(delta, freq, width, angle):
        return mul(bell(delta, width), op("COSINE", fit(delta, freq, angle)))

    T = g.io["Time"]
    E = g.io["Energy"]
    theta = g.io["Heading"]
    wx, wy, current = g.xyz
    c = op("COSINE", theta)
    s = op("SINE", theta)
    dx = sub(wx, g.io["X"])
    dy = sub(wy, g.io["Y"])
    x = add(mul(dx, c), mul(dy, s))
    y = sub(mul(dy, c), mul(dx, s))
    off = op("ABSOLUTE", x)
    d = sub(7.86, y)
    # Refraction by the existing surface, plus two oblique, time-dependent
    # ripples. Vary the separation, phase and height on opposite flanks.
    advected = sub(wy, mul(T, 0.319))
    swell = op("SINE", add(mul(wx, 1.619), mul(advected, 0.82)))
    eddy = op("COSINE", sub(sub(mul(advected, 2.071), mul(wx, 0.719)), mul(T, 0.675)))
    chop = add(mul(current, 2.824), add(mul(swell, 0.071), mul(eddy, 0.043)))
    modulation = fit(add(swell, eddy), 0.158, 0.816)
    # Curved pressure wave around the stem and a slender diverging packet.
    before = fit(y, -1, 7.964)
    stem = sub(before, mul(op("MAXIMUM", 0, sub(sq(off), 0.524)), 0.387))
    front = product(crest(stem, 7.62, 2.23, -0.308), bell(before, 0.092), 0.089)
    fan = fit(d, 0.303, 1.422)
    turbulence = mul(chop, sat(fit(d, 0.113, 0.137)))
    diagonal = add(sub(off, fan), turbulence)
    phase = mul(op("SINE", mul(T, 2.24)), 0.32)
    long = sat(fit(d, 0.679, 0.042))
    strength = product(long, bell(d, 0.00454), modulation)
    outer = product(crest(diagonal, 9.47, 1.147, phase), strength, 0.049)
    flank = sub(off, fit(op("MAXIMUM", 0, sub(d, 8.0)), 0.056, 2.094))
    flank = add(flank, mul(chop, 0.521))
    side = product(crest(flank, 8.98, 0.871, mul(phase, 1.77)), bell(y, 0.0167), 0.031, modulation)
    # Breaking stern waves wrap around the sweep of the steering oar.
    tail = sub(-7.911, y)
    after = mul(sat(fit(tail, 0.949, 0.383)), bell(tail, 0.0093))
    band = add(sub(off, fit(tail, 0.328, 1.217)), mul(chop, 0.941))
    wave = product(crest(band, 8.63, 0.941, mul(phase, -1.377)), after, 0.055, modulation)
    lane = add(x, mul(op("SINE", add(tail, mul(T, 2.161))), 0.351))
    lane = add(lane, mul(chop, 1.613))
    radius = add(add(tail, mul(sq(x), 0.163)), chop)
    ripple = op("SINE", sub(mul(radius, 8.12), mul(T, 5.27)))
    broken = op("COSINE", fit(x, 5.74, mul(T, 3.86)))
    stir = product(add(ripple, mul(broken, 0.561)), bell(lane, 0.741), after, 0.04)
    z = mul(E, add(add(front, side), add(outer, add(wave, stir))))
    foam = mul(
        E,
        add(
            product(bell(stem, 6.1), bell(before, 0.138), 1.22),
            add(
                product(bell(flank, 10.4), bell(y, 0.023), 0.446),
                product(after, bell(lane, 1), 1.232, modulation),
            ),
        ),
    )
    foam = add(foam, product(E, sat(mul(outer, 16)), 0.491))
    foam = add(foam, product(E, bell(band, 12.8), after, 0.844, modulation))
    for i, event in enumerate(CASES):
        a, b, r, amp = [g.io[str(i + 1) + k] for k in "XYRA"]
        dist = op("SQRT", add(sq(sub(wx, a)), sq(sub(wy, b))))
        delta = add(sub(dist, r), mul(chop, 0.236))
        ring = product(crest(delta, 17.12, 15.12, -0.218), amp, 0.053)
        z = add(z, ring)
        foam = add(
            foam, product(amp, add(mul(bell(delta, 28), 0.892), mul(bell(dist, 4.117), 0.526)))
        )
    if "BoatX" in g.sockets:
        # Independent wake of the oncoming ferry. A submerged side scull
        # traces a curved track along the stern and sheds short waves.
        u, v = sub(wx, g.io["BoatX"]), sub(wy, g.io["BoatY"])
        st = op("SINE", g.io["BoatZ"])
        ct = op("COSINE", g.io["BoatZ"])
        x1 = add(mul(u, ct), mul(v, st))
        y1 = sub(mul(v, ct), mul(u, st))
        end = sub(3.76, y1)
        distance = sub(add(op("ABSOLUTE", x1), mul(chop, 0.48)), fit(end, 0.26, 0.781))
        sharp = product(
            crest(distance, 10.2, 1.978, 0.181),
            sat(fit(end, 1.223, -0.051)),
            bell(end, 0.017),
            0.026,
        )
        tail = sub(-3.4, y1)
        recede = product(sat(fit(tail, 0.921, 0.23)), bell(tail, 0.052))
        lane = product(recede, bell(add(x1, chop), 1.717))
        stream = product(lane, op("COSINE", fit(add(tail, chop), 7.31, mul(T, -3.463))), 0.024)
        tip = op("SQRT", add(sq(sub(wx, g.io["ScullX"])), sq(sub(wy, g.io["ScullY"]))))
        swish = mul(crest(tip, 13.5, 1.682, -0.519), 0.023)
        z = add(z, add(sharp, add(stream, swish)))
        froth = add(mul(bell(tip, 4), 0.773), mul(lane, 0.56))
        froth = add(froth, mul(sat(mul(sharp, 28.0)), 0.477))
        foam = add(foam, froth)
    g.finish(g.combine(0.0, 0.0, z), {"wash": foam})
    m = g.bind(water, "行舟 · Wave train")
    g.keys(m, samples(0, LAST + 1, 5), locator)
    for i, event in enumerate(CASES):

        def one(t):
            return {str(i + 1) + k: v for k, v in zip("XYRA", wavelet(t, event))}

        # At the phase boundary reset all data over one frame, at zero strength.
        frames = set(samples(-3, LAST + 4, 4))
        for k in range(-2, int(LENGTH / deck.PERIOD) + 3):
            f = round((event[0] + k * deck.PERIOD) * FPS + 1)
            if -4 <= f <= LAST + 4:
                frames.update(range(f - 2, f + 5))
        g.keys(m, sorted(frames), one)
    water["coupling"] = "S02 bow profile · S05 sweep · analytic waves"
    return m


def sparkle(water):
    m = water.data.materials[0]
    n = m.node_tree.nodes
    link = m.node_tree.links.new
    bs = n["Principled BSDF"]

    def add(kind, x, y):
        u = n.new("ShaderNode" + kind)
        u.location = x, y
        return u

    tag = add("Attribute", -1118, 906)
    tag.attribute_name = "wash"
    tc = add("TexCoord", -1663, 1334)
    drift = add("Mapping", -1430, 1334)
    link(tc.outputs["Object"], drift.inputs["Vector"])
    drift.inputs["Scale"].default_value = (1.11, 1.59, 1.78)
    for f in (-2, LAST + 3):
        t = seconds(f)
        drift.inputs["Location"].default_value = (0.054 * t, -0.311 * t, 0.291 * t)
        drift.inputs["Location"].keyframe_insert("default_value", frame=f)
    noise = add("TexNoise", -1184, 1341)
    link(drift.outputs[0], noise.inputs["Vector"])
    noise.inputs["Scale"].default_value = 9.272
    noise.inputs["Detail"].default_value = 3.7
    noise.inputs["Roughness"].default_value = 0.702
    shape = add("Math", -943, 1347)
    shape.operation = "MULTIPLY"
    link(noise.outputs[0], shape.inputs[0])
    link(tag.outputs["Fac"], shape.inputs[1])
    ramp_node = add("ValToRGB", -752, 1218)
    link(shape.outputs[0], ramp_node.inputs[0])
    cr = ramp_node.color_ramp
    cr.elements[0].position = 0.123
    cr.elements[1].position = 0.714
    cr.elements.new(0.236).color = (0.11, 0.11, 0.11, 1)
    cr.elements.new(0.42).color = (0.297, 0.297, 0.297, 1)
    cr.elements.new(0.559).color = (0.792, 0.792, 0.792, 1)
    base = bs.inputs["Base Color"].links[0].from_socket
    mix_color = add("MixRGB", -251, 730)
    link(ramp_node.outputs[0], mix_color.inputs[0])
    link(base, mix_color.inputs[1])
    mix_color.inputs[2].default_value = (0.596, 0.712, 0.633, 1)
    link(mix_color.outputs[0], bs.inputs["Base Color"])
    relief = add("Bump", -119, -295)
    link(shape.outputs[0], relief.inputs["Height"])
    link(bs.inputs["Normal"].links[0].from_socket, relief.inputs["Normal"])
    relief.inputs["Strength"].default_value = 0.78
    relief.inputs["Distance"].default_value = 0.041
    link(relief.outputs[0], bs.inputs["Normal"])
    linear(m.node_tree)


def spray(boat):
    drop = mat("River spray", "c1cec0", 0.133)
    dew = mat("Scatter", "63938b", 0.095)
    # Small, ballistic splashes. Select the launch point on the wetted blade at
    # each impact. Flight time and maximum height follow constant gravity.
    for i, (sign, y, lag) in enumerate(deck.OARS):
        rng = Random(9417 + i)
        droplets = []
        for h in range(42):
            hit, tip, kind, side = CASES[i * 2 + (h % 2)]
            age = rng.uniform(0.033, 0.298) if kind < 0 else -rng.uniform(0.0, 0.121)
            p, d, _, _ = deck.stroke(hit + age, sign, y, lag)
            start = (
                p
                - d * (p.z / d.z)
                + V((rng.uniform(-0.081, 0.087), rng.uniform(-0.109, 0.093), 0.012))
            )
            v = V(
                (
                    sign * rng.uniform(-0.741, 1.102),
                    rng.uniform(-0.534, 1.061) * kind - 0.781,
                    rng.uniform(0.733, 2.193),
                )
            )
            rad = rng.uniform(0.005, 0.021)
            droplets.append((hit + age, start, v, rad, drop if h % 4 else dew))

        def cloud(t):
            g = Mesh()
            for hit, start, v, r, m in droplets:
                dt = (t - hit) % deck.PERIOD
                time = min(dt, 0.52)
                c = start + v * time - V((0, 0, 4.905 * time**2))
                size = r * max(0.01, smooth(c.z, -0.026, 0.055))
                if c.z <= -0.04:
                    c.z = -0.126
                g.ball(
                    c,
                    (size * 0.734, size * 0.8, size * (1.08 + 0.31 * abs(v.z - time * 9.81))),
                    m,
                    6,
                    4,
                )
            return g

        shape_sequence(f"橹花 {i + 1} · splash", boat, between(0, deck.PERIOD, 1), cloud, True)


def build(water, boat):
    section("23  余波   •   Wake and spray")
    field(water)
    sparkle(water)
    spray(boat)
