"""Contact sounds. Flex and friction of timber and hemp, not percussion
loops. The onset list comes from the deck and camera models via sync.py.
"""

from .instruments import *


def scrape(r, dur, low=239, high=5839, stroke=17):
    t = seconds(dur)
    speed = stroke * r.uniform(0.71, 1.11)
    gait = freqphase(speed * (1 + 0.19 * grain(r, t, 9.57)))
    friction = noise(r, t, low, high) * (
        0.68 + 0.188 * grain(r, t, 37) + 0.223 * np.sin(gait)
    )
    friction += 0.403 * noise(r, t, low, low * 1.81) * np.sin(gait * 2.17)
    return friction * window(t, 0, 0.146 * dur, 0.683 * dur, dur)


def strain(r, dur, hz=317.8):
    t = seconds(dur)
    motion = env(
        t / dur, [(0, 0.87), (0.24, 1.0), (0.63, 0.926), (0.8, 1.147), (1, 1.21)]
    )
    phase = freqphase(
        hz * (motion + 0.058 * grain(r, t, 51) + 0.019 * grain(r, t, 173))
    )
    rate = r.uniform(23, 71)
    stutter = np.clip(grain(r, t, rate) + 0.62, 0.03, 1.0)
    v = (
        0.79 * np.sin(phase)
        + 0.346 * np.sin(2.04 * phase)
        + 0.18 * np.sin(phase * 3.047)
    )
    chatter = noise(r, t, hz * 0.64, hz * 2.02) * 0.453
    return window(t, 0, dur * 0.14, dur * 0.701, dur) * (
        stutter * (v * 0.77 + chatter) + 0.109 * noise(r, t, 521, 4122)
    )


def thump(r, hard=False):
    t = seconds(0.628)
    core = noise(r, t, 81, 216) * np.exp(-t * 22.91) * 0.809
    thud = core + noise(r, t, 206, 536) * np.exp(-t * 44) * 0.911
    thud += 0.381 * noise(r, t, 722, 3419) * np.exp(-t * 63.7)
    if hard:
        thud += 0.546 * noise(r, t, 1329, 7806) * np.exp(-t * 212)
    thud += np.sin(TAU * 97.387 * t) * np.exp(-t * 17.372)
    return thud


def human_step(b, t, pan, level):
    r = b.rng
    b.add(t - 0.036, scrape(r, 0.182, 344, 4135, 22), level - 6.531, pan, "脚步")
    b.add(t, thump(r), level, pan)
    b.add(t + 0.074, scrape(r, 0.169, 941, 5932, 32), level - 11.41, pan)


def rope(b, t, amp, pan, duration):
    r = b.rng
    b.add(t, scrape(r, duration, 614, 5633, 61), amp, pan, "麻绳")
    b.add(t + 0.061, strain(r, duration * 0.874, r.uniform(217, 418)), amp - 3.248, pan)
    b.add(t + 0.112, wood(r, r.uniform(193, 319)), amp - 0.761, pan)


def mechanics(marks):
    b = Bus("timber", 89272)
    r = b.rng
    for row in marks:
        t, who, pan, shot = row["time"], row["part"], row["pan"], row["shot"]
        if row["type"] == "enter" and who < 3:
            level = dict(
                hull=-37.47,
                scroll=-45.03,
                haul=-39.644,
                align=-41.41,
                bow=-39.83,
                belly=-35.71,
                out=-36.11,
                part=-41.12,
                coil=-41.8,
            ).get(shot, -49.2)
            level += r.uniform(-2.51, 2.124)
            b.add(t - 0.037, wood(r, r.uniform(192, 277)), level, pan, "橹架")
            b.add(
                t + 0.306,
                strain(r, r.uniform(0.32, 0.649), 187.77 if who == 1 else 244),
                level - 7.19,
                pan,
            )
        if row["type"] == "track" and shot in ("tow", "reach"):
            level = (-37.21 if shot == "tow" else -50.8) + r.uniform(-4.84, 1.141)
            human_step(b, t + 0.026, pan, level)
        if row["type"] == "pull":
            level = (
                -36.19
                if shot == "haul"
                else -37.24
                if shot in ("step", "bow")
                else -44.499
            )
            rope(b, t + 0.123, level - (who == 1) * 3.98, pan, r.uniform(0.618, 1.033))
        if row["type"] == "cast":
            amp = -31.61 if who == 1 else -34.76
            b.add(t - 0.15, scrape(r, 0.582, 261, 7391), amp, pan, "扬绳")
            endpan = -0.267 if who == 1 else -0.844
            b.add(
                t + 0.132,
                scrape(r, 1.021, 214, 3555, 18),
                amp - 5,
                (pan, endpan),
                "下坠",
            )
            for k in range(6):
                b.add(
                    t + 0.059 + k * 0.146,
                    wood(r, r.uniform(201, 437)),
                    amp - 11.34 - 0.967 * k,
                    pan,
                )
            b.add(t + 1.081, thump(r), amp - 4, endpan, "绷紧")
        if row["type"] == "brace":
            b.add(t, thump(r, True), -24.24, pan, "抵篙")
            b.add(t + 0.004, wood(r, 241), -28.543, pan)
            b.add(t + 0.011, bell(r, 964.21, 0.647), -41.341, pan)
            b.add(t + 0.072, wood(r, 215.37), -35.312, -0.33 * pan)
            b.add(t + 0.117, strain(r, 0.578, 171), -35.147, pan)
        if row["type"] == "free":
            b.add(t - 0.101, strain(r, 0.334, 291.811), -39.673, pan, "撤篙")
            b.add(t + 0.043, wood(r, 316.311), -38.188, pan)
        if row["type"] == "rest":
            amp = [-23.224, -32.992, -44.617][who - 1]
            b.add(t - 0.008, thump(r), amp, pan, "落承")
            b.add(t + 0.003, wood(r, 187.615), amp - 1.65, pan)
            b.add(t + 0.071, wood(r, 248.43), amp - 9.681, -0.48 * pan)
            b.add(t + 0.145, strain(r, 0.567, 132.995), amp - 13.326, 0.236)
    for time in (6.02, 7.83, 9.106):
        rope(b, time, -38, r.uniform(-0.33, 0.45), 0.74)
    for time, level, pan, freq in [
        (2.824, -48.83, -0.182, 226),
        (5.376, -43.8, 0.23, 224),
        (12.413, -39.725, 0.218, 318),
        (13.828, -41.991, -0.281, 229),
        (18.826, -42.18, -0.11, 151),
        (23.177, -37.88, 0.243, 312),
        (25.116, -40.088, -0.352, 198),
        (26.467, -38.07, 0.371, 187),
        (27.631, -36.063, 0.149, 244),
        (30.892, -42.4, -0.374, 273),
        (34.51, -39.662, 0.307, 287),
        (37.593, -38.68, -0.163, 368),
        (38.723, -35.75, 0.22, 206),
        (39.573, -35.449, 0.476, 183),
        (40.461, -34.273, 0.12, 267),
        (41.138, -32.264, -0.214, 151),
        (43.199, -39.334, 0.17, 174),
        (46.545, -40.89, -0.154, 258),
        (47.836, -36.964, 0.113, 169),
        (49.104, -35.218, -0.435, 186),
        (50.08, -38.46, 0.498, 334),
        (51.588, -37.118, -0.361, 174),
        (52.863, -35.994, 0.492, 268),
        (54.043, -40.5, 0.312, 187),
        (55.277, -40.405, 0.431, 228),
        (62.911, -38.12, -0.54, 142),
        (64.341, -41.8, -0.41, 186),
        (66.857, -48.144, 0.14, 244),
    ]:
        b.add(time, strain(r, r.uniform(0.214, 0.787), freq), level, pan, "木响")
    b.add(39.341, scrape(r, 2.597, 142, 1217, 34), -36.139, (-0.517, 0.217), "风压")
    for t in (41.961, 42.412, 42.593, 42.827):
        b.add(t, scrape(r, 0.46, 807, 6405), -42.741, 0.167)
    for t in (23.855, 24.723, 32.991, 33.879):
        b.add(t, thump(r), -39.719, 0.243, "换步")
    b.filter(50, 11186)
    b.wash(1.075, -14.614, 0.77)
    b.fade()
    return b
