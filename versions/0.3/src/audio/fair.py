"""Foot traffic, small wares, wordless ensemble, distant birds and breeze.
The register and resonances vary between speakers. Nobody recites dialogue.
"""

from .work import *
from cues import CALLS

VOCALS = (
    (589, 1215, 2520),
    (429, 851, 2128),
    (541, 1814, 2463),
    (313, 1857, 2536),
    (774, 1241, 2611),
    (362, 929, 2133),
    (696, 1122, 2473),
    (412, 1376, 2211),
)
MURMUR = [
    (0, -54),
    (5.69, -49.721),
    (6.27, -44.243),
    (9.78, -45.481),
    (10.26, -53.462),
    (13.665, -48.933),
    (14.195, -33.918),
    (17.695, -33.521),
    (18.894, -35.751),
    (19.243, -35.271),
    (21.441, -34.141),
    (22.57, -34.047),
    (23.343, -42.47),
    (26.43, -40.579),
    (27.02, -36.77),
    (27.567, -33.996),
    (29.463, -37.451),
    (30.288, -41.524),
    (32.671, -41.311),
    (35.163, -44.719),
    (38.891, -44.21),
    (40.71, -41.621),
    (42.232, -39.631),
    (43.416, -37.654),
    (46.422, -39.157),
    (47.441, -50.83),
    (50.375, -52.844),
    (52.027, -44.311),
    (53.176, -41.314),
    (56.712, -39.757),
    (57.31, -33.89),
    (59.132, -34.13),
    (60.742, -37.6),
    (61.376, -45.348),
    (64.988, -46.343),
    (66.321, -42.626),
    (69.81, -39.839),
]


def vowel(r, dur, base, register, idx, energy=0.0):
    t = seconds(dur)
    u = t / dur
    rise = r.uniform(0.058, 0.29)
    pitch = base * (
        env(
            u,
            [
                (0, 0.84),
                (0.225, 1.071),
                (0.571, 1 + r.uniform(-0.13, 0.277)),
                (0.746, 1.013),
                (1.0, r.uniform(0.676, 1.069)),
            ],
        )
    )
    pitch *= 1 + grain(r, t, 44) * 0.018 + 0.042 * np.sin(TAU * 7.291 * t + r.uniform(0, TAU))
    phase = freqphase(pitch)
    # Rich, slightly turbulent glottal pulse. Filter with two articulations.
    p = 0.5 + 0.5 * np.sin(phase + 0.19 * np.sin(0.938 * phase))
    voice = np.power(p, 4) - 0.513 * np.power(0.5 + 0.5 * np.sin(phase + 0.811), 8)
    voice = unit(band(voice, 82, 4157, 1))
    voice += noise(r, t, 461, 5041) * (0.18 + energy * 0.064) * (0.834 + 0.334 * np.cos(phase))

    def oral(k):
        f = VOCALS[k]
        a = unit(peak(voice, f[0] * register, 5.46))
        b = unit(peak(voice, f[1] * register, 7.4))
        c = unit(peak(voice, f[2] * register, 9.0))
        return a + 0.612 * b + 0.263 * c

    mix = ease(u, 0.451, 0.946)
    q = oral(idx) * (1 - mix) + oral(r.integers(len(VOCALS))) * mix
    v = q + 0.416 * band(voice, 96, 524)
    shape = window(u, 0, rise, 0.641, 1)
    shape *= 1 + 0.09 * grain(r, t, 27) + 0.036 * np.sin(41.3 * t)
    hiss = noise(r, t, 2366, 5842) * r.uniform(0.091, 0.479)
    return v * shape + hiss * 1.31 * (
        0.741 * window(u, 0, 0.064, 0.153, 0.242) + 0.414 * window(u, 0.652, 0.846, 0.94, 1)
    )


def passing_voices(b):
    # Low, unresolved hubbub from many short, unrelated utterances.
    r = b.rng
    for i in range(10):
        sex = r.uniform(0, 1)
        base = r.uniform(96, 162) + 93 * sex
        register = r.uniform(0.827, 1.047) + 0.184 * sex
        at = r.uniform(-1.52, 0.17)
        pan = r.uniform(-0.96, 0.96)
        while at < LENGTH:
            tone = r.uniform(0.89, 1.141)
            level = r.uniform(-15.157, -6.437)
            for j in range(r.integers(3, 9)):
                dur = r.uniform(0.074, 0.316)
                v = vowel(
                    r, dur, base * tone * r.uniform(0.88, 1.17), register, r.integers(len(VOCALS))
                )
                gain = float(env(at, MURMUR)) + level + r.uniform(-4.3, 1.34)
                b.add(at, v, gain, pan)
                at += dur * r.uniform(0.639, 1.113)
            at += r.uniform(0.2, 1.086)
    b.filter(217, 3086)
    b.wash(1.242, -5.51, 0.88)


def shouts():
    b = Bus("calls", 72318)
    r = b.rng
    passing_voices(b)
    # Short breaths of effort, answering calls at the rail.
    for actor, lines in CALLS.items():
        base, position, level = {
            104: (131, -0.584, -39.173),
            59: (171, 0.075, -38.108),
            61: (231, 0.451, -39.349),
            6: (148, -0.49, -36.54),
            18: (187, 0.11, -39.616),
            11: (156, 0.138, -40.156),
            92: (155, 0.043, -37.617),
            93: (197, -0.624, -40.214),
            24: (121, -0.411, -38.163),
            25: (157, 0.156, -41.72),
            40: (134, -0.085, -39.532),
            86: (202, -0.273, -39.543),
            83: (157, 0.351, -41.456),
        }[actor]
        register = 0.936 + (base - 137) / 503
        for at, dur, effort in lines:
            foo = actor in (24, 25, 11, 104)
            k = r.choice((0, 4, 6)) if not foo else r.choice((1, 5, 7))
            v = vowel(
                r, dur, base * (1 + 0.31 * effort) * r.uniform(0.97, 1.12), register, k, effort
            )
            air = noise(r, seconds(dur), 336, 1912) * np.hanning(len(v))
            v = band(v * (0.79 if not foo else 0.51) + air * (0.717 if foo else 0.39), 148, 3816)
            b.add(
                at + 0.012 + r.uniform(-0.01, 0.024),
                v,
                level - 3.467 + 5.4 * (effort - 0.74),
                position,
                "应声 " + str(actor),
            )
    b.wash(1.486, -10.242, 1.287)
    b.fade()
    return b


def vendors(marks):
    b = Bus("fair", 51472)
    r = b.rng
    for m in marks:
        if m["type"] != "hoof":
            continue
        at = m["time"] + 0.029
        volume = -37.148 + np.interp(at, [12, 14, 18.5, 19.43], [-16, -4, 3, -9])
        pan = m["pan"]
        b.add(at, wood(r, 214 + r.uniform(-14, 28), True), volume, pan, "驴蹄")
        b.add(at, thump(r), volume - 1.714, pan)
        b.add(at + 0.021, scrape(r, 0.173, 274, 2879), volume - 5.83, pan)
        if m["part"] == 2:
            b.add(at + 0.102, bell(r, 1611.761, 0.47), volume - 12.21, pan + 0.043, "鞍铃")
    for a, n, incr in [
        (13.629, 9, 0.474),
        (18.737, 7, 0.456),
        (27.314, 5, 0.527),
        (30.82, 7, 0.419),
        (42.415, 6, 0.456),
        (56.411, 10, 0.453),
        (66.741, 5, 0.511),
    ]:
        for j in range(3):
            start = a + r.uniform(-0.221, 0.241)
            lane = r.uniform(-0.848, 0.86)
            speed = r.uniform(0.881, 1.133)
            for k in range(n):
                t = start + k * speed * incr + r.uniform(-0.033, 0.037)
                gain = float(env(t, MURMUR)) - r.uniform(4.241, 11.47)
                human_step(b, t, lane * 0.83 + 0.163 * np.sin(k * 1.78), gain)
    # Porcelain foot rings, a pair of bamboo trays and a pole creak.
    for t, pan, amp in (
        (1.517, -0.25, -50.498),
        (7.316, 0.76, -44.079),
        (14.33, -0.723, -34.27),
        (16.349, 0.691, -37.731),
        (17.702, -0.687, -35.176),
        (20.073, -0.81, -42.8),
        (31.71, -0.652, -43.8),
        (43.36, -0.431, -44.761),
        (57.654, 0.623, -37.246),
        (58.739, -0.727, -39.276),
        (60.141, 0.816, -36.32),
        (67.673, 0.611, -46.842),
    ):
        core = r.uniform(1121.0, 2111.0)
        for i, s in enumerate((0, 0.12, 0.286)):
            at = t + s + r.uniform(-0.019, 0.023)
            v = bell(r, core * (1 + 0.023 * i), 0.327)
            b.add(at, v, amp - r.uniform(3.37, 9.367), pan, "瓷器")
            b.add(at - 0.022, wood(r, 342.617, True), amp - 5.641, pan)
    for t, pan in (
        (14.628, 0.32),
        (15.698, 0.481),
        (16.917, 0.616),
        (18.098, 0.723),
        (58.39, -0.347),
    ):
        b.add(t, strain(r, 0.269, r.uniform(376, 513)), -42.492, pan, "担响")
        b.add(t + 0.153, scrape(r, 0.353), -39.679, pan)
    b.filter(61, 10428)
    b.wash(0.934, -12.579, 0.684)
    b.fade()
    return b


def atmosphere():
    b = Bus("air", 8373)
    r = b.rng
    # Independent layers for low river wind, willow hiss and canopy rustle.
    breeze = [
        (0, -40.731),
        (5.648, -42.01),
        (6.221, -38.74),
        (9.817, -40.18),
        (10.33, -47.338),
        (14, -45.767),
        (19, -43.91),
        (26, -44.73),
        (29.74, -44.343),
        (30.66, -41.27),
        (36.409, -44.045),
        (42.14, -43.113),
        (46.811, -43.943),
        (47.328, -54.649),
        (51.421, -55.137),
        (52.644, -43.23),
        (56.43, -42.315),
        (60.43, -41.538),
        (61.339, -48.24),
        (64.717, -46.751),
        (65.418, -39.911),
        (69.723, -39.487),
    ]
    for i, (lo, hi, pan, level) in enumerate(
        (
            (73, 238, 0.193, -3.9),
            (162, 697, -0.678, -4.71),
            (462, 1733, 0.589, -10.457),
            (1371, 6761, -0.873, -15.481),
            (1576, 5093, 0.623, -15.187),
        )
    ):
        for start in range(0, int(LENGTH), 12):
            t = seconds(14.0)
            gain = env(t + start, breeze) + level + grain(r, t, 0.784) * 2.378 + grain(r, t, 3.71)
            wind = noise(r, t, lo, hi) * db(gain)
            if start:
                wind *= np.sin(PI / 2 * np.clip(t * 0.5, 0, 1))
            wind *= np.cos(PI / 2 * np.clip((t - 12) * 0.5, 0, 1))
            b.insert(start, wind, pan)

    def songbird(at, base, dur, pan, level, n):
        for k in range(n):
            d = dur * r.uniform(0.47, 1.04)
            t = seconds(d)
            u = t / d
            knots = (
                [(0, 1.331), (0.249, 1.473), (0.772, 1.059), (1, 0.95)]
                if k % 2
                else [(0, 0.918), (0.164, 0.973), (0.676, 1.354), (1, 1.174)]
            )
            f = base * r.uniform(0.903, 1.127) * (env(u, knots) + 0.019 * np.sin(TAU * 74.0 * t))
            ph = freqphase(f)
            c = np.sin(ph) + 0.224 * np.sin(2 * ph + 0.148)
            c *= np.sin(PI * u) ** 1.381
            c *= 1 + 0.073 * np.sin(TAU * 43.117 * t)
            b.add(at, c, level + r.uniform(-3, 0.213), pan, "鸟")
            at += d + r.uniform(0.042, 0.187)

    for args in [
        (0.421, 2453, 0.134, -0.664, -46.37, 3),
        (1.391, 3261, 0.106, 0.767, -47.328, 2),
        (2.408, 2921, 0.119, 0.557, -45.46, 2),
        (3.884, 2773, 0.091, -0.519, -44.47, 2),
        (6.165, 2093, 0.177, 0.591, -49.581, 3),
        (8.971, 3262, 0.261, -0.911, -47.453, 1),
        (14.131, 2914, 0.114, -0.868, -51.717, 2),
        (17.442, 1974, 0.187, 0.817, -49.16, 3),
        (32.41, 2179, 0.213, -0.681, -48.144, 1),
        (44.341, 2317, 0.195, 0.611, -49.537, 2),
        (53.832, 2721, 0.113, 0.843, -45.417, 3),
        (59.493, 1932, 0.127, 0.581, -47.78, 2),
        (65.749, 2393, 0.162, 0.822, -45.73, 2),
        (66.798, 2913, 0.078, 0.568, -43.834, 3),
        (67.431, 2771, 0.117, -0.332, -44.182, 3),
        (68.75, 2251, 0.166, -0.694, -47.27, 1),
    ]:
        songbird(*args)
    for at in (2.339, 2.607, 66.813, 67.176):
        t = seconds(0.82)
        v = noise(r, t, 388, 3519) * (1 + 0.217 * np.sin(TAU * t * 5.27)) * np.hanning(len(t))
        b.add(at, v, -47.426, (0.672, -0.594), "掠水")
    b.filter(58, 13001)
    b.wash(1.388, -18.133, 1.466)
    b.fade(0.631, 1.559)
    return b
