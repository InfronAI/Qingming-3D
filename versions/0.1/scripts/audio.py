"""Three original stereo stems, synthesised at 48 kHz. No samples or speech models."""

from pathlib import Path
import json
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
import soundfile as sf

root = Path(__file__).resolve().parents[1]
timeline = json.loads((root / "timeline.json").read_text())
cues = json.loads((root / "assets/movement.json").read_text())
fs = 48000
settings = json.loads((root / "config.json").read_text())
fps = settings["fps"]
N = fs * sum(row[1] for row in timeline)
starts = {}
at = 0
for shot, length, _ in timeline:
    starts[shot] = at
    at += length
out = root / "output" / "audio"
out.mkdir(exist_ok=True, parents=True)
rng = np.random.default_rng(settings["seed"])
U = rng.uniform
tr = np.zeros((3, N, 2), np.float32)
placements = []


def stream(layer):
    # An extra step or a changed boat path cannot change an instrument's timbre
    # or the room impulse response at a later cut.
    global rng, U
    rng = np.random.default_rng([settings["seed"], layer])
    U = rng.uniform


def when(shot, frame):
    return starts[shot] + (frame - 1) / fps


def time(d):
    return np.arange(round(fs * d)) / fs


def noise(t, lo, hi):
    signal = sosfilt(
        butter(3, [lo, hi], btype="bandpass", fs=fs, output="sos"), rng.standard_normal(len(t))
    )
    return signal / (signal.std() + 1e-9)


def add(track, at, wave, vol, pan=0):
    start = round(fs * at)
    before = max(-start, 0)
    start = max(0, start)
    n = min(len(wave) - before, N - start)
    if n <= 0:
        return
    assert -1 <= pan <= 1
    tr[track, start : start + n] += (
        wave[before : before + n, None] * vol * np.sqrt([(1 - pan) * 0.5, (1 + pan) * 0.5])
    )


def sine(f, t, phase=0):
    return np.sin(2 * np.pi * f * t + phase)


def arc(t):
    return np.sin(np.pi * t / (t[-1] + 1 / fs))


def ring(at, f, vol, decay, pan, partials=(1, 2.71, 4.19), track=1, loss=0.47):
    t = time(min(decay * 7, 4))
    a = np.zeros_like(t)
    for j, r in enumerate(partials):
        a += sine(f * r, t) * np.exp(-t * (1 + loss * j) / decay) / (1 + j) ** 0.884
    add(track, at, a * (1 - np.exp(-t * 2870)), vol, pan)


def brush(at, length, vol, pan, low=400, high=5000, track=1):
    t = time(length)
    add(track, at, noise(t, low, high) * arc(t) ** 1.68, vol, pan)


def tick(at, lo, hi, decay, vol, pan, track=1):
    t = time(decay * 7)
    add(track, at, noise(t, lo, hi) * (1 - np.exp(-t * 1940)) * np.exp(-t / decay), vol, pan)


def drops(at, span, count, vol, pan, track=1):
    """A pocket of air pinches off and rises in pitch at the water surface."""
    for _ in range(count):
        f = U(348, 2148)
        d = U(0.039, 0.154)
        t = time(d)
        u = t / d
        shift = U(0.047, 0.23)
        y = sine(f * (1 + shift * u), t) + 0.083 * sine(f * 1.93, t)
        y *= (1 - np.exp(-t * 1370)) * np.exp(-u * 6.4)
        add(track, at + U(0, span), y, vol * U(0.31, 1.13), np.clip(pan + U(-0.151, 0.151), -1, 1))


def ambience():
    t = time(N / fs)
    river = np.interp(
        t,
        [0, 4, 6, 10, 11.45, 13, 15, 16, 20, 21.32, 24, 49.5, 54.88, 56.4, 60],
        [0.8, 0.98, 0.87, 1, 0.57, 0.84, 0.89, 0.39, 0.31, 0.089, 0.017, 0.017, 0.012, 0.94, 0.76],
    )
    street = np.interp(
        t,
        [
            0,
            4,
            5,
            8.4,
            10.29,
            11.5,
            13,
            15,
            20.5,
            21.6,
            24,
            27.9,
            29.19,
            32,
            34.5,
            39,
            41,
            49.84,
            50.46,
            54,
            56.31,
            60,
        ],
        [
            0.028,
            0.08,
            0.144,
            0.37,
            0.2,
            0.066,
            0.29,
            0.97,
            1,
            0.431,
            0.204,
            0.276,
            0.121,
            0.16,
            0.81,
            0.731,
            0.98,
            0.986,
            0.179,
            0.117,
            0.325,
            0.064,
        ],
    )
    for pan in (-0.9, 0.9):
        surf = noise(t, 146, 997) * 0.0121 + noise(t, 1970, 5420) * 0.00268
        add(
            0,
            0,
            surf * (0.97 + 0.18 * sine(0.329, t, pan) + 0.14 * sine(0.681, t, pan * 1.8)) * river,
            1,
            pan,
        )
        add(0, 0, noise(t, 215, 693) * street, 0.0104, pan)
        add(0, 0, noise(t, 73, 234) * (0.89 + 0.194 * sine(0.22, t, pan)), 0.0067, pan)
        add(0, 0, noise(t, 2300, 7520) * (0.61 + 0.34 * sine(0.35, t, pan)), 0.00139, pan)
        for _ in range(78):
            a = U(0, 59.91)
            d = U(0.37, 1.81)
            v = U(0.0012, 0.0082) * river[int(a * fs)]
            brush(a, d, v, pan, 279, 1520, 0)
            drops(a, d, rng.integers(2, 8), v * 1.27, pan, 0)
    # Unintelligible market murmur. Each individual keeps a stable pitch and pan
    # through their phrase, with a slight downward inflection at its end.
    for _ in range(393):
        a = U(0, 59)
        p = U(-0.927, 0.927)
        base = U(91, 216)
        formants = U(405, 721), U(1090, 1950)
        n = rng.integers(2, 8)
        volume = U(0.00371, 0.01097)
        for j in range(n):
            d = U(0.085, 0.241)
            t1 = time(d)
            f = base * U(0.93, 1.084) * (1.05 - 0.137 * j / n)
            phase = 2 * np.pi * f * t1 * (1 + U(-0.06, 0.068) * t1 / d)
            a1 = formants[0] * U(0.85, 1.159)
            a2 = formants[1] * U(0.87, 1.15)
            voice = sum(
                np.sin(k * phase)
                * (
                    np.exp(-(((k * f - a1) / 417) ** 2))
                    + 0.356 * np.exp(-(((k * f - a2) / 438) ** 2))
                )
                / k**0.51
                for k in range(1, 14)
            )
            add(0, a, voice * arc(t1) ** 1.55, volume * street[int(a * fs)], p)
            a += d + U(-0.01, 0.04)
            if a >= 60:
                break
    # One bird phrase answers another from the opposite bank.
    for a, p, pitch in [
        (0.19, -0.72, 2240),
        (2.1, -0.58, 2630),
        (4.17, 0.41, 1970),
        (6.18, 0.78, 2251),
        (13.2, -0.63, 1875),
        (16.31, 0.7, 2440),
        (36.81, -0.65, 2060),
        (41.72, 0.54, 2093),
        (56.49, -0.53, 2452),
        (58.27, 0.69, 2131),
    ]:
        for j in range(rng.integers(2, 5)):
            d = U(0.069, 0.164)
            t1 = time(d)
            u = t1 / d
            f = pitch * U(0.883, 1.163)
            y = sine(f * (1 + 0.09 * u - 0.16 * u * u), t1, 0.982 * sine(17, t1)) + 0.116 * sine(
                2 * f, t1
            )
            add(0, a, y * arc(t1) ** 1.6, U(0.0069, 0.0149), p)
            a += d + U(0.041, 0.112)
    # Wind passes through the willows. A few crisp leaves lead the softer mass.
    for a, d, p in [
        (0.34, 1.9, -0.8),
        (3.31, 1.49, 0.76),
        (5.2, 1.53, -0.389),
        (13.67, 1.21, 0.71),
        (15.2, 1.071, 0.81),
        (34.46, 2.5, 0.709),
        (37.67, 1.721, -0.74),
        (43.2, 1.45, 0.733),
        (47.1, 2.421, -0.603),
        (56.05, 1.69, -0.809),
        (57.92, 1.73, 0.64),
    ]:
        brush(a, d, 0.0036, p, 980, 4790, 0)
        for _ in range(29):
            tick(a + U(0, d * 0.79), 2091, 8721, U(0.009, 0.038), 0.0028, p * U(0.5, 1.14), 0)


def step(e, at, pan, gain):
    ground = e["surface"]
    weight = 0.884 + 0.023 * (int(e["actor"].split("_")[-1]) % 11)
    gain *= weight * (1 if e["shoe"] else 0.91) * U(0.78, 1.22)
    if ground == "timber":
        ring(at, 131 / weight, 0.0358 * gain, 0.057, pan, (1, 1.967, 3.336, 5.619))
        ring(at + 0.0069, 354 / weight, 0.016 * gain, 0.0291, pan, (1, 1.53, 2.889))
        tick(at, 137, 1110, 0.043, 0.023 * gain, pan)
    else:
        hard = ground == "stone"
        tick(at, 74, 316, 0.036, 0.041 * gain, pan)
        tick(
            at + 0.004,
            586,
            5180 if hard else 2603,
            0.0228,
            0.018 * gain if hard else 0.011 * gain,
            pan,
        )
        if hard:
            ring(at, 423 / weight, 0.0182 * gain, 0.0356, pan, (1, 1.769, 2.351))
        else:
            for j in range(3):
                tick(at + U(0.01, 0.059), 433, 2716, 0.012, 0.009 * gain, pan)
    brush(at - 0.074, 0.123, 0.0071 * gain, pan, 615, 2730)
    tick(at + U(0.052, 0.078), 132, 877, 0.035, 0.0211 * gain, pan)
    if gain > 0.48:
        brush(at + 0.064, 0.194, 0.0037 * gain, pan, 1281, 6396)


def quack(at, pan, hen):
    # Short nasal formants over a noisy, descending reed excitation.
    for j in range(2 if hen else 1):
        d = 0.18 if hen else 0.211
        t = time(d)
        u = t / d
        f = (362 if hen else 255) * (1 - 0.12 * j)
        vib = 1 + 0.169 * np.sin(np.pi * u) - 0.395 * u + 0.0176 * sine(29, t)
        theta = np.cumsum(2 * np.pi * f * vib / fs)
        y = sum(
            np.sin(k * theta)
            * (
                0.553 * np.exp(-(((k * f - 711) / 368) ** 2))
                + 0.31 * np.exp(-(((k * f - 1345) / 504) ** 2))
                + 0.078
            )
            for k in range(1, 8)
        )
        y = (y * (0.938 + 0.209 * noise(t, 65, 290)) + noise(t, 458, 1781) * 0.337) * arc(t) ** 1.17
        add(0, at + 0.256 * j, y, 0.0143 / (1 + 0.339 * j), pan)


def follow_motion():
    for e in cues:
        d = e["distance"]
        pan = 0.86 * e["pan"]
        # Exact frame plus the short transit from the visible action to the camera.
        at = e["time"] + min(0.032, d / 343)
        v = (1 / (1 + (d / 4.6) ** 1.81)) * (0.454 if e["behind"] else 1)
        kind = e["kind"]
        if kind == "step":
            step(e, at, pan, v)
        elif kind == "duck_call":
            quack(at, pan, "hen" in e["actor"])
        elif kind == "duck_dip":
            drops(at, 0.283, 14, 0.0165, pan)
            brush(at - 0.13, 0.36, 0.0089, pan, 317, 3181)
        elif kind == "duck_lift":
            drops(at + 0.026, 0.149, 5, 0.0091, pan)
        elif d > 22:
            continue
        elif kind == "entry":
            v *= 1.537
            tick(at, 112, 798, 0.148, 0.078 * v, pan)
            tick(at, 839, 5310, 0.071, 0.045 * v, pan)
            drops(at, 0.42, 12, 0.052 * v, pan)
        elif kind == "push":
            brush(at - 0.214, 0.56, 0.053 * v, pan, 116, 901)
            brush(at - 0.072, 0.372, 0.028 * v, pan, 541, 3461)
            drops(at, 0.307, 7, 0.043 * v, pan)
        elif kind == "drip":
            tick(at, 245, 2240, 0.086, 0.042 * v, pan)
            drops(at, 0.481, 17, 0.0482 * v, pan)
        elif kind == "hull":
            brush(at - 0.399, 0.856, 0.042 * v, pan, 85, 274)
            t = time(0.398)
            f = 192 + U(-34, 23)
            y = sine(f, t, 6 * sine(3.15, t)) + 0.188 * sine(f * 2.28, t, 4 * sine(3.48, t))
            add(1, at - 0.285, y * arc(t) ** 2 * (1 + 0.14 * noise(t, 70, 126)), 0.063 * v, pan)
            drops(at - 0.511, 0.981, 43, 0.032 * v, pan)
        placements.append([kind, e["shot"], e["frame"], round(at, 7), round(v, 4), round(pan, 4)])


def porcelain(at, vol, pan, base=1327):
    # Two pieces of thin ceramic with close but unequal modes. Keep the
    # leading transient short, followed by a light beating of the two rims.
    for dt, ratio, k, side in [(0, 1, 1, -0.144), (0.00142, 1.021, 0.836, 0.153)]:
        ring(
            at + dt,
            base * ratio,
            vol * k,
            0.207 * ratio,
            pan + side,
            (1, 1.913, 3.218, 4.854),
            loss=0.351,
        )
        ring(at + dt, base * ratio * 2.473, vol * k * 0.31, 0.119, pan + side, (1, 1.465, 1.884))
        tick(at + dt, 1268, 8410, 0.00783, vol * 0.269, pan + side)


def cloth(at, d, vol, pan):
    t = time(d)
    rub = (0.67 + 0.095 * sine(13.96, t) + 0.079 * noise(t, 11, 29)) * arc(t) ** 1.48
    grain = noise(t, 1230, 6190) * 0.352 + noise(t, 296, 1740)
    add(1, at, grain * rub, vol, pan)


def foley():
    stream(1)
    follow_motion()
    stream(2)
    # Shop activity at different depths. These continue below the wide shots.
    for at, pan, vol in [
        (16.065, -0.65, 0.014),
        (17.361, 0.65, 0.012),
        (19.751, -0.43, 0.011),
        (22.971, -0.607, 0.007),
        (35.453, 0.626, 0.018),
        (36.319, -0.41, 0.009),
        (38.153, 0.63, 0.011),
        (45.41, -0.503, 0.012),
        (48.296, 0.61, 0.018),
        (50.098, -0.52, 0.011),
        (51.048, 0.73, 0.009),
    ]:
        porcelain(at, vol, pan, U(820, 1450))
    for a, side, hits in [
        (15.66, -0.52, 3),
        (18.426, 0.64, 2),
        (23.12, 0.522, 2),
        (35.89, -0.336, 4),
        (40.7, 0.6, 2),
        (46.79, -0.69, 3),
        (48.06, 0.44, 3),
    ]:
        for j in range(hits):
            ring(a, 233 + U(-14, 14), 0.0166, 0.044, side, (1, 1.72, 3.151))
            tick(a, 436, 2590, 0.018, 0.016, side)
            a += U(0.198, 0.271)
    # Pear and wicker. Let a little rustle travel with the presenting hand.
    cloth(21.04, 0.693, 0.018, -0.427)
    cloth(21.69, 0.932, 0.015, 0.062)
    for _ in range(14):
        tick(21.084 + U(0, 0.481), 602, 4322, 0.014, 0.0139, -0.535)
    tick(21.156, 110, 494, 0.066, 0.036, -0.413)
    brush(22.453, 0.272, 0.0093, 0.176, 2241, 8882)
    # Six releases in the rubbing animation. The board responds to the fine fall
    # with a diffuse grain, not six pitched knocks.
    for j, frame in enumerate([4, 11, 18, 26, 33, 40]):
        a = when("flour", frame)
        pan = -0.384 + 0.148 * j
        cloth(a - 0.128, 0.225, (0.015, 0.011, 0.016, 0.013, 0.0112, 0.007)[j], pan)
        brush(a + 0.066, 0.269, 0.0094, pan, 2177, 7250)
        for _ in range(22):
            tick(a + U(0.11, 0.293), 1852, 8938, 0.004, 0.00271, pan + U(-0.142, 0.142))
    # Lid separates from the rim, a brief vent, then the two sticks pinch.
    a = when("steam", 1)
    tick(a, 127, 972, 0.0673, 0.038, -0.232)
    ring(a + 0.001, 282, 0.047, 0.074, -0.082, (1, 1.477, 2.868, 4.025))
    ring(a + 0.0018, 816, 0.016, 0.012, -0.112, (1, 1.97, 3.212))
    for j in range(11):
        tick(a + U(0.002, 0.259), 476, 2240, 0.022, 0.0092, -0.364)
    cloth(a + 0.02, 0.401, 0.016, -0.641)
    t = time(1.89)
    escape = (1 - np.exp(-t * 6.57)) ** 2 * np.exp(-1.364 * t) * np.minimum(1, (1.89 - t) / 0.32)
    escape *= 0.919 + 0.117 * sine(2.81, t) + 0.053 * sine(5.91, t)
    add(1, a + 0.033, (noise(t, 1716, 7100) + 0.48 * noise(t, 740, 1820)) * escape, 0.021, 0.039)
    pinch = when("steam", 17)
    tick(pinch, 548, 2480, 0.0179, 0.032, 0.272)
    ring(pinch + 0.00074, 674, 0.033, 0.039, 0.26, (1, 1.617, 3.66))
    brush(pinch + 0.052, 0.327, 0.0119, 0.164, 569, 5822)
    # Bronze lands on skin. The resonances are damped by the heel of the hand.
    cloth(28.123, 0.743, 0.0138, -0.473)
    cloth(28.859, 0.719, 0.0096, 0.53)
    release = when("coin", 40.65)
    tick(release, 1748, 7250, 0.0132, 0.0132, -0.071)
    hit = when("coin", 43)
    ring(hit, 2365, 0.0632, 0.0295, 0.112, (1, 1.663, 2.749, 3.512))
    ring(hit + 0.0013, 479, 0.046, 0.025, 0.1, (1, 2.17, 3.218))
    tick(hit, 312, 2784, 0.016, 0.059, 0.095)
    tick(hit + 0.002, 112, 352, 0.028, 0.092, 0.106)
    cloth(hit + 0.296, 0.713, 0.0097, 0.522)
    # Tea moving over the counter, then warm room tone and two separate sleeves.
    porcelain(31.061, 0.026, 0.4, 968)
    cloth(31.042, 0.793, 0.015, 0.481)
    brush(31.919, 0.972, 0.0072, -0.221, 263, 1167)
    for t, p in [
        (50.237, -0.421),
        (50.448, 0.33),
        (51.144, -0.267),
        (51.642, 0.254),
        (52.485, -0.414),
        (52.647, 0.309),
        (53.423, 0.262),
        (54.514, -0.313),
        (54.657, 0.422),
    ]:
        cloth(t, U(0.46, 0.832), U(0.0077, 0.0134), p)
    tick(50.65, 71, 367, 0.099, 0.026, -0.39)
    hit = when("cups", 33)
    porcelain(hit, 0.0552, 0, 1176)
    tick(hit + 0.0172, 166, 421, 0.079, 0.015, 0)
    brush(hit + 0.067, 0.352, 0.0048, 0.121, 325, 1300)


def score():
    """D pentatonic. Elastic plucked responses, air-tone melody and sparse wood."""
    stream(3)
    scale = [0, 2, 4, 7, 9]

    def hz(k):
        return 146.8324 * 2 ** (k // 5 + scale[k % 5] / 12)

    rng_music = np.random.default_rng(5203)

    def pluck(at, k, v, pan, soft=False, bend=0):
        f = hz(k) * 2 ** (U(-2.14, 2.14) / 1200)
        t = time(3.584 if soft else 2.47)
        a = np.zeros_like(t)
        harmonic = U(0.532, 0.901) if soft else U(0.251, 0.47)
        tension = U(0.000061, 0.000144)
        # Pressing the far side of the bridge raises pitch and releases it again.
        press = 0.0291 * bend * np.exp(-(((t - 0.329) / 0.154) ** 2))
        tail = 0.00214 * sine(5.43, t) * (1 - np.exp(-t * 3.117))
        phase = np.cumsum((1 + press + 0.00814 * np.exp(-t * 29) + tail) * 2 * np.pi * f / fs)
        for j in range(1, 18):
            partial = f * j
            if partial > 16500:
                break
            # The body responds most strongly around two low-mid modes. Each
            # string has a short transverse attack and a slower second polarisation.
            chest = (
                0.815
                + 0.247 * np.exp(-(((partial - 312) / 95) ** 2))
                + 0.158 * np.exp(-(((partial - 577) / 179) ** 2))
            )
            drive = np.sin(harmonic * j) / j ** (1.126 if soft else 0.901)
            rate = (1.72 + 0.353 * j + 0.0239 * j * j) * (0.768 if soft else 1.11)
            attack = 0.672 * np.exp(-rate * t) + 0.328 * np.exp(-rate * 0.486 * t)
            phi = j * phase * np.sqrt(1 + tension * j * j)
            detune = rng_music.uniform(0.73, 1.815)
            y = np.sin(phi + 0.397 * j) + 0.191 * np.sin(phi + t * detune * 2 * np.pi + 0.63)
            a += drive * chest * attack * y
        a += 0.104 * noise(t, 875, 6830) * np.exp(-144 * t)
        a += 0.105 * sine(211, t) * np.exp(-21 * t) + 0.064 * sine(419, t) * np.exp(-39 * t)
        add(
            2,
            at,
            a * (1 - np.exp(-t * (488 if soft else 1280))),
            v * (0.718 if soft else 0.913),
            pan * 0.493,
        )

    def reed(at, k, d, v, lead):
        f = hz(k)
        t = time(d)
        gliss = (
            ((hz(lead) / f) - 1) * np.exp(-t * U(25, 37))
            if lead is not None
            else -0.052 * np.exp(-t * 29)
        )
        vib = 0.00637 * sine(5.31, t, U(-1.3, 1.3)) * (1 - np.exp(-t * 2.824))
        ornament = 0
        if k in (8, 10, 12) and d > 1.211:
            ornament = (hz(k + 1) / f - 1) * np.exp(-(((t - 0.412) / 0.035) ** 2))
        rate = f * (
            1
            + gliss
            + vib
            + 0.00162 * noise(t, 1.36, 9.07)
            + ornament
            - 0.019 * np.exp(-(((d - t) / 0.114) ** 2))
        )
        phase = np.cumsum(rate * (2 * np.pi / fs))
        air = noise(t, 1208, 6177)
        amp = 0.93 + 0.073 * sine(4.924, t) + 0.024 * noise(t, 12.4, 38)
        a = (
            np.sin(phase)
            + 0.261 * np.sin(phase * 2 + 0.176)
            + 0.154 * np.sin(phase * 3 + 0.44)
            + 0.021 * np.sin(4 * phase)
        ) * amp
        a += air * (0.061 + 0.166 * np.exp(-25 * t))
        smooth = lambda x: (1 - np.cos(np.clip(x, 0, 1) * np.pi)) * 0.5
        add(
            2,
            at,
            a * smooth(t / min(0.137, d * 0.3)) * smooth((d - t) / min(0.254, d * 0.35)),
            v * 1.03,
            0.231,
        )
        if d > 1.14:
            brush(at - 0.064, 0.162, 0.0036, 0.281, 1381, 5426, 2)

    bass = [0, 3, 4, 2, 0, 3, 1, 4, 3, 0, 2, 4, 0, 3, 4, 1, 2, 4, 3, 0]
    phrases = [
        [(0, 5), (3, 6), (4, 7), (7, 9)],
        [(0, 8), (4, 6), (6, 5)],
        [(0, 4), (2, 5), (3, 6), (5, 4)],
        [(0, 3), (3, 2), (5, 0)],
        [(0, 6), (1, 7), (3, 8), (6, 5)],
        [(0, 5), (2, 7), (4, 8), (5, 9), (7, 10)],
        [(0, 9), (3, 8), (4, 6), (6, 7)],
        [(1, 6), (2, 5), (5, 3), (7, 5)],
        [(0, 7), (2, 6), (5, 8)],
        [(1, 5), (4, 3)],
        [(2, 4), (4, 5), (6, 7)],
        [(0, 8), (3, 5), (6, 6)],
        [(0, 7), (2, 8), (5, 9), (7, 8)],
        [(0, 6), (3, 7), (4, 9), (6, 10)],
        [(0, 11), (2, 10), (3, 8), (5, 9), (7, 10)],
        [(0, 8), (3, 7), (4, 6), (6, 8)],
        [(0, 6), (2, 5), (5, 3), (7, 4)],
        [(0, 5), (3, 6), (5, 8)],
        [(3, 7), (5, 8), (6, 9)],
    ]
    for i, b in enumerate(bass):
        origin = 3 * i + 0.077 + 0.021 * np.sin(i * 1.856)
        level = [
            0.78,
            0.91,
            1,
            0.818,
            0.94,
            1,
            0.948,
            0.767,
            0.651,
            0.419,
            0.54,
            0.777,
            0.872,
            0.921,
            1,
            0.899,
            0.829,
            0.617,
            0.539,
            0.928,
        ][i]
        if i != 18:
            pluck(origin, b, 0.161 * level, -0.262, True)
        if i in (0, 4, 6, 10, 12, 14, 16, 19):
            pluck(origin + 0.015, b - 5, 0.126 * level, -0.113, True)
        if i < 19:
            if i not in (9, 18):
                pluck(origin + 1.492 + U(-0.014, 0.021), b + 3, 0.086 * level, 0.18, True)
            for j, (pos, k) in enumerate(phrases[i]):
                a = origin + 0.375 * pos + U(0.017, 0.052) + 0.021 * np.sin(pos * 1.71)
                if (i, j) in [(1, 1), (5, 2), (12, 1), (14, 3), (18, 1)]:
                    pluck(a - 0.094, k - 1, 0.067 * level, -0.502)
                pluck(a, k, U(0.106, 0.153) * level, U(-0.51, -0.211), bend=0.8 if j == 0 else 0)
        else:
            for j, k in enumerate([3, 5, 8, 10]):
                pluck(origin + j * 0.121, k, 0.116, (-0.286 + 0.174 * j), True)
            pluck(58.233, 5, 0.068, -0.271, True)
    line = [
        (3.08, 8, 1.141),
        (4.14, 9, 0.465),
        (4.541, 10, 2.195),
        (7.144, 9, 0.711),
        (7.8, 8, 1.43),
        (10.565, 6, 0.813),
        (11.287, 5, 2.746),
        (15.02, 8, 1.395),
        (16.5, 9, 0.757),
        (17.195, 10, 2.083),
        (19.50, 8, 0.776),
        (20.194, 7, 0.813),
        (20.939, 6, 1.716),
        (32.306, 5, 1.086),
        (33.286, 8, 1.765),
        (35.272, 7, 0.838),
        (36.047, 6, 1.374),
        (37.51, 5, 1.363),
        (39.1, 10, 2.331),
        (41.346, 11, 0.737),
        (42.013, 12, 1.381),
        (43.461, 10, 1.519),
        (45.021, 9, 2.312),
        (47.234, 8, 0.798),
        (47.966, 6, 1.548),
        (50.056, 5, 1.532),
        (55.41, 8, 0.884),
        (56.217, 9, 0.804),
        (56.943, 10, 2.366),
    ]
    last, prev = None, 0.0
    for a, k, d in line:
        lead = last if last is not None and a - prev < 0.136 else None
        reed(a, k, d, U(0.053, 0.0637) * (0.769 if 20.8 < a < 35 or 50 < a < 54 else 1), lead)
        last = k
        prev = a + d
    for onset, n in [(15.06, 4), (36.06, 9)]:
        for i in range(n):
            a = onset + i * 1.5 + U(-0.013, 0.014)
            ring(a, 82, 0.029, 0.112, -0.117, (1, 1.65, 2.518), 2)
            if i % 3:
                ring(a + 0.768, 473, 0.0127, 0.037, -0.281, (1, 1.448, 2.317), 2)
                tick(a + 0.764, 615, 3151, 0.0151, 0.0081, -0.281, 2)


def master():
    """Print the reflection into each stem, preserving linear reconstruction in the edit."""
    stream(4)
    t = time(N / fs)
    # Give the transient of the bronze coin, the lid and both lips their own space.
    for shot, f, depth in [("steam", 1, 0.147), ("coin", 43, 0.363), ("cups", 33, 0.402)]:
        q = when(shot, f)
        tr[2] *= (1 - depth * np.exp(-(((t - q) / 0.411) ** 2)))[:, None]
        tr[0] *= (1 - 0.389 * np.exp(-(((t - q) / 0.287) ** 2)))[:, None]
    # Gently lift the room tone between close actions while retaining the rests.
    quiet = np.interp(
        t,
        [
            0,
            20.76,
            21.72,
            24,
            25.86,
            27.93,
            29.3,
            30.94,
            32.89,
            35.07,
            49.79,
            50.26,
            52.6,
            55.51,
            55.98,
            60,
        ],
        [1, 1, 1.1, 1.13, 1.09, 1.188, 1.28, 1.27, 1.13, 1, 1, 1.12, 1.19, 1.195, 1, 1],
    )
    tr[0] *= quiet[:, None]
    # Early reflections are audible under both arches and inside the inn.
    walls = np.interp(
        t,
        [
            0,
            9.2,
            10.94,
            11.71,
            12.7,
            20,
            21.6,
            27.89,
            30.7,
            33.4,
            35,
            39,
            40.4,
            41.33,
            42.2,
            43.4,
            49.86,
            50.29,
            55.93,
            56.54,
            60,
        ],
        [
            0.08,
            0.14,
            0.92,
            1,
            0.08,
            0.095,
            0.37,
            0.42,
            0.137,
            0.49,
            0.103,
            0.16,
            0.57,
            0.94,
            0.827,
            0.114,
            0.16,
            0.711,
            0.71,
            0.082,
            0.087,
        ],
    )
    diffuse = butter(2, 3927, fs=fs, output="sos")
    for i, name in enumerate(("ambience", "foley", "music")):
        dry = tr[i].copy()
        for c in (0, 1):
            source = dry[:, 1 - c]
            if i != 2:
                echo = sosfilt(diffuse, source * walls)
                for d, v in [(0.0153, 0.118), (0.036, 0.083), (0.0631, 0.062), (0.0956, 0.0421)]:
                    k = round(fs * (d + c * 0.00229))
                    tr[i, k:, c] += echo[:-k] * v
            q = time([0.781, 0.882, 1.927][i])
            impulse = noise(q, 191, 5140) * np.exp(-7 * q / q[-1]) * (q > 0.0238)
            impulse *= [0.082, 0.124, 0.158][i] / np.linalg.norm(impulse)
            tr[i, :, c] += fftconvolve(source, impulse.astype(np.float32))[:N]
        tr[i] = sosfilt(butter(2, 39, "highpass", fs=fs, output="sos"), tr[i], axis=0)
        tr[i, : fs // 4] *= np.sin(np.linspace(0, np.pi / 2, fs // 4))[:, None] ** 2
        tr[i, -fs:] *= np.sin(np.linspace(np.pi / 2, 0, fs))[:, None] ** 2
        assert np.isfinite(tr[i]).all() and np.max(np.abs(tr[i])) < 0.99
        sf.write(out / (name + ".wav"), tr[i], fs, subtype="PCM_24")
    mix = tr.sum(0)
    peak = max(np.max(np.abs(resample_poly(channel, 4, 1))) for channel in mix.T)
    gain = min(10 ** (-1.77 / 20) / peak, 0.105 / np.std(mix))
    mix *= gain
    (out / "gain.txt").write_text(str(float(gain)))
    sf.write(out / "mix.wav", mix, fs, subtype="PCM_24")
    params = {
        "sample_rate": fs,
        "samples_per_channel": N,
        "gain": float(gain),
        "events_total": len(placements),
        "motion_events": {
            k: sum(p[0] == k for p in placements) for k in sorted(set(p[0] for p in placements))
        },
        "actions": [
            {"shot": s, "frame": f, "seconds": when(s, f), "sample": round(when(s, f) * fs)}
            for s, f in [
                *[("flour", k) for k in [4, 11, 18, 26, 33, 40]],
                ("steam", 1),
                ("steam", 17),
                ("coin", 43),
                ("cups", 33),
            ]
        ],
    }
    (root / "review" / "audio-cues.json").write_text(json.dumps(params, indent=2))
    print(
        "Mix",
        gain,
        "RMS",
        np.std(mix, axis=0),
        "True peak",
        20 * np.log10(gain * peak),
        "Motion cues",
        len(placements),
    )


if __name__ == "__main__":
    ambience()
    foley()
    score()
    master()
