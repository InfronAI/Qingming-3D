"""Water radiating from the banks, hull, broad blades and rudder.
Write independent noise layers and clusters of damped, rising bubble modes.
"""

from .base import *


def bubble(rng, f0, intensity=1.0, length=0.093):
    tau0 = rng.uniform(0.0047, 0.0183) * (731 / f0) ** 0.37
    t = seconds(length)
    slope = rng.uniform(0.059, 0.273)
    phase = TAU * f0 * (t * (1 + slope) - 0.027 * slope * (1 - np.exp(-t / 0.027)))
    air = (
        np.sin(phase)
        + 0.194 * np.sin(1.99 * phase + 0.68)
        + 0.094 * np.sin(2.98 * phase + 0.91)
    )
    return intensity * air * np.exp(-t / tau0) * ease(t, 0, 0.0017)


def spray(rng, duration, amount, base):
    n = round(duration * SR)
    v = np.zeros(n)
    times = np.minimum(rng.exponential(duration * 0.216, size=amount), duration - 0.03)
    for a in times:
        f = np.exp(rng.uniform(np.log(base), np.log(base * 7.14)))
        level = rng.uniform(0.082, 1.0) * (f / base) ** -0.437
        b = bubble(rng, f, level)
        i = int(a * SR)
        hi = min(n, i + len(b))
        v[i:hi] += b[: hi - i]
    return unit(v)


def ripples(rng, duration, clusters):
    n = round(duration * SR)
    x = np.zeros(n)
    for a in rng.uniform(0.004, duration - 0.123, clusters):
        f = rng.uniform(313, 1418)
        gain = rng.uniform(0.14, 0.951)
        for j in range(rng.integers(2, 10)):
            i = round((a + rng.uniform(0.001, 0.084)) * SR)
            p = bubble(rng, f * rng.uniform(0.661, 2.26), gain, 0.119)
            x[i : min(n, i + len(p))] += p[: n - i]
    return unit(x)


def paddle(rng, enter):
    t = seconds(0.928 if enter else 0.788)
    broad = noise(rng, t, 88, 371)
    mid = noise(rng, t, 294, 1392)
    foam = noise(rng, t, 1552, 8810)
    if enter:
        drum = np.sin(TAU * (56.7 * t + 1.048 * (1 - np.exp(-t * 77))))
        knock = (broad * 0.63 + drum * 0.632) * ease(t, 0, 0.011) * np.exp(-t * 24)
        wet = (broad * 0.543 + mid * 0.623) * ease(t, 0, 0.021) * np.exp(-t * 5.108)
        trail = (0.323 * foam + 0.347 * mid) * ease(t, 0, 0.085) * np.exp(-t * 4.114)
        gurgle = spray(rng, len(t) / SR, 29, 217)
        drops = ripples(rng, len(t) / SR, 13)
        return (
            knock
            + 0.587 * wet
            + 0.752 * trail
            + 0.202 * gurgle
            + 0.128 * drops * np.exp(-t * 2.54)
        )
    snd = (0.37 * mid + 0.231 * broad) * ease(t, 0, 0.046) * np.exp(-t * 9.241)
    snd += foam * 0.193 * ease(t, 0, 0.15) * np.exp(-t * 3.451)
    droplets = ripples(rng, len(t) / SR, 7)
    return snd + 0.079 * spray(rng, len(t) / SR, 23, 673) + 0.067 * droplets


def water(marks):
    b = Bus("water", 63337)
    r = b.rng
    # Relative level of the waterline. Off screen behind the fair and
    # directly below the near-water shots, with a small crest at the rudder.
    channel = [
        (0, -40.7),
        (4.8, -38.1),
        (5.9, -39.7),
        (6.19, -43.3),
        (9.67, -43),
        (10.06, -34),
        (10.786, -32.67),
        (13.7, -33.13),
        (14.34, -53.2),
        (18.33, -54.14),
        (19.6, -47.34),
        (22.646, -45.7),
        (23.46, -39),
        (27.6, -40.68),
        (29.46, -43.61),
        (30.31, -43.46),
        (34.686, -42.7),
        (35.11, -40.67),
        (38.84, -42),
        (39.33, -42.07),
        (42.69, -40.877),
        (43.29, -43.13),
        (46.753, -41.816),
        (47.43, -36.7),
        (50.69, -35.416),
        (51.986, -37.52),
        (52.323, -33.621),
        (55.433, -35.43),
        (56.81, -36.16),
        (57.384, -45.4),
        (60.74, -43.724),
        (61.17, -34.19),
        (62.91, -33.18),
        (64.79, -32.84),
        (65.271, -36.427),
        (69.59, -41.2),
    ]
    for k, (lo, hi, rate, amp, pan) in enumerate(
        [
            (72, 223, 1.164, -2.0, 0.094),
            (137, 632, 1.983, -3.691, -0.711),
            (297, 1327, 2.674, -5.907, 0.67),
            (451, 3227, 3.198, -12.531, -0.622),
            (1351, 4851, 4.772, -13.981, 0.777),
            (3701, 10717, 6.04, -20.722, -0.228),
        ]
    ):
        # Long, independently modulated sources. The high frequencies hear
        # less of the inside of the bridge than the two lower layers.
        for a in range(0, int(LENGTH), 9):
            t = seconds(10)
            level = env(a + t, channel) + amp - 3.37
            level += grain(r, t, rate) * 1.964 + grain(r, t, rate * 0.412) * 2.418
            level += 1.239 * np.sin(t * 7.31 + k * 2.52)
            level -= (
                max(0, k - 1) * 1.691 * window(a + t, 46.913, 47.611, 51.312, 52.169)
            )
            layer = noise(r, t, lo, hi) * db(level)
            if a:
                layer *= np.sin(PI / 2 * np.clip(t, 0, 1))
            layer *= np.cos(PI / 2 * np.clip(t - 9, 0, 1))
            b.insert(a, layer, pan)
    for pan in (-0.608, 0.713):
        for a in range(0, int(LENGTH), 6):
            t = seconds(6.7)
            v = ripples(r, len(t) / SR, r.integers(181, 258))
            layer = v * db(env(a + t, channel) - r.uniform(13.52, 16.12))
            if a:
                layer *= np.sin(PI / 2 * np.clip(t / 0.7, 0, 1))
            layer *= np.cos(PI / 2 * np.clip((t - 6) / 0.7, 0, 1))
            b.insert(a, layer, pan)
    # Shallow waves and small, changing bands of aerated water. Stochastic
    # transients are kept quiet compared with discrete oar contacts.
    for i in range(78):
        at = r.uniform(0, LENGTH)
        t = seconds(r.uniform(0.441, 1.23))
        count = r.integers(23, 59)
        wash = noise(r, t, 161, 1197) * window(t, 0, 0.167, 0.322, t[-1]) * 0.7
        wash += 0.216 * spray(r, len(t) / SR, count, r.uniform(356, 811))
        wash += 0.353 * noise(r, t, 721, 4721) * window(t, 0.02, 0.205, 0.361, t[-1])
        b.add(
            at,
            wash,
            float(env(at, channel)) + r.uniform(-12.87, -6.12),
            r.uniform(-0.87, 0.87),
        )
    by_shot = dict(
        reach=-39.5,
        tow=-46,
        hull=-32.94,
        street=-59,
        look=-46,
        bow=-37.3,
        coil=-38.22,
        scroll=-39.82,
        haul=-37.2,
        step=-41.6,
        align=-38.471,
        belly=-36.86,
        out=-34.991,
        relief=-46.91,
        wake=-44.67,
        part=-37.24,
    )
    for m in marks:
        if m["type"] not in ("enter", "exit"):
            continue
        front = m["type"] == "enter"
        level = by_shot[m["shot"]] + r.uniform(-1.427, 0.96)
        level -= np.clip(np.log2(max(0.1, m["distance"] / 8)) * 2.571, -2.89, 4.42)
        level -= 2.831 * (m["part"] >= 3)
        if not front:
            level -= 5.82
        pan = m["pan"] * 0.942
        b.add(
            m["time"] - 0.027, paddle(r, front), level, pan, "入水" if front else "出水"
        )
    # The current meets the rudder. Bow is in the distance at this cut.
    for i in range(8):
        at = 60.897 + 0.462 * i + r.uniform(-0.084, 0.117)
        t = seconds(r.uniform(0.742, 1.552))
        env0 = window(t, 0, r.uniform(0.131, 0.239), 0.497, t[-1])
        wash = (
            noise(r, t, 227, 674) * 0.731
            + noise(r, t, 636, 2664) * 0.549
            + noise(r, t, 2867, 7499) * 0.35
        )
        wash *= env0 * (0.812 + 0.169 * grain(r, t, 11.76))
        wash += 0.197 * spray(r, len(t) / SR, 97, 192) + 0.133 * ripples(
            r, len(t) / SR, 46
        )
        b.add(at, wash, r.uniform(-39.219, -35.243), (-0.268, 0.842), "舵流")
    b.filter(57, 13933)
    b.wash(0.791, -18.53, 0.68)
    b.fade(0.573, 1.2)
    return b
