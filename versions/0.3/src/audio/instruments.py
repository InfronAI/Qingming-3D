"""Procedural instruments. Phase-continuous fingers and breath, inharmonic
silk and metal partials and a small bank of wood-box resonances.
"""

from .base import *


def silk(rng, key, dur, art="open", bend=0):
    f0 = note(key)
    t = seconds(dur)
    muted = art == "mute"
    light = art == "chime"
    slow = art == "low"
    beta = 0.000021 if slow else (0.000071 if light else 0.000046)
    place = rng.uniform(0.142, 0.26) if not light else 0.398
    release = 0.106 if muted else (0.535 if slow else 0.374)
    tail = 1 - ease(t, dur - min(0.45 * dur, release), dur)
    slide = 7 * np.exp(-t * 38) + rng.uniform(-3.0, 3.0)
    if bend:
        # Short press just past the bridge. Return via a smaller vibrato.
        slide += bend * window(t, 0.05, dur * 0.36, dur * 0.55, dur * 0.88)
        slide += 5 * np.sin(t * TAU * 5.31) * ease(t, 0.14, 0.369)
    base = freqphase(f0 * 2 ** (slide / 1200))
    y = np.zeros_like(t)
    for i in range(1, min(int(12500 / f0), 19 if not muted else 12) + 1):
        weight = np.sin(i * PI * place) / (i**1.02)
        if light and i > 3:
            weight *= 0.29
        dt = 0.0038 + 0.0028 / i
        rise = 1 - np.exp(-t / dt)
        loss = (1.689 if slow else 2.29) + 0.098 * i + 0.077 * i**1.67
        if light:
            loss *= 0.63
        if muted:
            loss = 11.8 + 1.2 * i
        harm = i * np.sqrt(1 + beta * i * i)
        y += weight * rise * np.exp(-t * loss) * np.sin(harm * base + 0.16 * i)
    y += 0.113 * np.sin(base * 1.0022 + 0.617) * np.exp(-t * 2.37) * ease(t, 0, 0.018)
    dust = noise(rng, t, 1334, 8739) * np.exp(-t * 164) * (0.034 if light else 0.076)
    nail = noise(rng, t, 391, 1917) * np.exp(-t * 63) * 0.093
    body = 0.242 * peak(y, 177, 5) + 0.323 * peak(y, 344, 6) + 0.227 * peak(y, 687, 4)
    if not muted:
        # Sympathetic vibration of the longer open strings.
        response = 0.0
        for key2 in ("G2", "B2", "D3", "G3", "A3", "D4"):
            response += peak(y, note(key2) * 2, 81)
        body += 0.396 * response
    return soften((y + body + (0.43 * nail if light else nail) + dust) * tail, 0.0009, 0.068)


def pipe(rng, notes, air=0.061, alto=False):
    # One breath, with pitch interpolated across the finger transitions.
    # notes: time relative to phrase start, pitch name, strength, attack.
    length = notes[-1][0]
    t = seconds(length)
    hz = np.full_like(t, note(notes[0][1]))
    breath = np.zeros_like(t)
    for i, (start, key, level, attack) in enumerate(notes):
        f = note(key)
        if i:
            prev = note(notes[i - 1][1])
            hz += (f - prev) * ease(t, start - attack * 0.64, start + 0.36 * attack)
        prev_level = notes[i - 1][2] if i else 0.0
        breath += (level - prev_level) * ease(
            t, max(0, start - attack * 0.42), start + attack * 0.58
        )
        if i and level:
            dip = 0.21 if attack < 0.054 else 0.351
            breath *= 1 - dip * np.exp(-(((t - start) / (0.018 + attack * 0.311)) ** 2))
    vib = TAU * (4.764 * t + 0.073 * np.sin(TAU * 0.731 * t))
    pitch = -27 * (1 - ease(t, 0, 0.117)) + 11.5 * np.sin(vib) * ease(t, 0.185, 0.724)
    pitch += (
        grain(rng, t, 13) * 2.17 + grain(rng, t, 59) * 0.688 - 12 * ease(t, length - 0.33, length)
    )
    phase = freqphase(hz * 2 ** (pitch / 1200))
    env_s = breath * (1 + 0.054 * np.sin(vib - 0.71) + 0.025 * grain(rng, t, 19))
    voice = np.sin(phase) + (0.109 if alto else 0.21) * np.sin(phase * 2 + 0.31) * breath
    voice += (0.17 if alto else 0.118) * breath * np.sin(phase * 3 + 0.67)
    voice += 0.046 * breath**2 * np.sin(phase * 4 + 0.127) + 0.036 * breath * np.sin(
        phase * 5 + 0.491
    )
    # Air jet noise is partly modulated by the column pressure.
    wind = noise(rng, t, 1047, 4906) * (1 + 0.379 * np.sin(phase))
    jet = noise(rng, t, 368, 1627)
    initial = noise(rng, t, 1280, 5644) * np.exp(-t * 11)
    return soften(env_s * (voice + air * (wind + 0.744 * jet + 1.36 * initial)), 0.026, 0.161)


def bow(rng, key, dur, shift=0):
    t = seconds(dur)
    freq = note(key)
    dynamics = window(t, 0, min(0.424, dur * 0.17), dur * 0.712, dur)
    dynamics *= 1 + 0.091 * np.cos(7.15 * t) + 0.046 * grain(rng, t, 9.4)
    attack = -43 * np.exp(-t * 18.7) + shift * ease(t, 0.042, dur * 0.436)
    attack += grain(rng, t, 11.3) * 3.44 + 5.45 * np.sin(TAU * 4.68 * t) * ease(t, 0.258, 0.56)
    phase = freqphase(freq * 2 ** (attack / 1200))
    v = np.zeros_like(t)
    for h in range(1, 15):
        detune = (0.39 + 0.14 * np.sin(t * 3.68)) * h**0.41
        v += (
            h**-1.23
            * np.sin(h * phase + detune + rng.uniform(-0.3, 0.36))
            * (1 + 0.068 * grain(rng, t, 3.37))
        )
    rosin = noise(rng, t, 722, 4638)
    body = 0.22 * peak(v, 187, 3.84) + 0.426 * peak(v, 367, 3.74) + 0.31 * peak(v, 671, 3.15)
    return dynamics * (v * 0.646 + 0.092 * rosin + body)


def struck(rng, length, freq, partials, fall, noise_band=(370.0, 6300.0), snap=0.14, glide=0.0):
    t = seconds(length)
    v = noise(rng, t, *noise_band) * snap * np.exp(-t * 144.0)
    phase = TAU * freq * (t + 0.037 * glide * (1 - np.exp(-t / 0.037)))
    for ratio, amount, decay in partials:
        v += amount * np.sin(phase * ratio + rng.uniform(-0.161, 0.461)) * np.exp(-t * fall * decay)
    return soften(v, 0.001, 0.083)


def wood(rng, tone, hard=False):
    return struck(
        rng,
        0.401,
        tone,
        [
            (1, 1, 1),
            (1.588, 0.689, 0.971),
            (2.961, 0.338, 1.8),
            (5.473, 0.21, 1.47),
            (6.13, 0.142, 3.41),
        ],
        39 if hard else 26,
        (679, 8101),
        0.337 if hard else 0.271,
        0.011,
    )


def bell(rng, tone, dur=1.361):
    return struck(
        rng,
        dur,
        tone,
        [
            (1, 0.86, 1),
            (1.004, 0.571, 1.409),
            (2.683, 0.391, 1.67),
            (2.702, 0.361, 1.842),
            (4.712, 0.167, 2.67),
            (6.138, 0.102, 3.632),
        ],
        3.19,
        (1123, 9471),
        0.092,
    )


def drum(rng, hz=84):
    v = struck(
        rng,
        1.424,
        hz,
        [
            (1, 1, 1),
            (1.557, 0.547, 1.372),
            (1.837, 0.381, 1.441),
            (2.743, 0.25, 1.907),
            (3.145, 0.091, 2.177),
        ],
        5.569,
        (128, 1692),
        0.329,
        0.541,
    )
    t = np.arange(len(v)) / SR
    return v + 0.183 * noise(rng, t, 87, 274) * np.exp(-t * 17.67)
