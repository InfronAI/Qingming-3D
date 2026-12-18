"""48 kHz acoustic sketches. Levels refer to the loudest 120 ms of an
isolated event, in dBFS, before the common mastering gain. No sample packs.
"""

import math
import numpy as np
from scipy import signal
from plan import LENGTH

SR = 48000
N = round(SR * LENGTH)
PI = np.pi
TAU = 2 * PI


def seconds(duration):
    return np.arange(round(duration * SR), dtype=np.float64) / SR


def db(v):
    return np.power(10.0, np.asarray(v) * 0.05)


def rms(x):
    return float(np.sqrt(np.mean(x * x) + 1.0e-17))


def strongest(x):
    # Ignore very brief transients when matching recorded levels.
    block = min(len(x), round(SR * 0.12))
    split = block * (len(x) // block)
    return float(np.sqrt(np.mean(x[:split].reshape((-1, block)) ** 2, axis=1).max() + 1.0e-17))


def unit(x):
    return x / rms(x)


def ease(t, a, b):
    u = np.clip((t - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def window(t, start, attack, release, stop):
    return ease(t, start, attack) * (1 - ease(t, release, stop))


def soften(x, a=0.002, b=0.029):
    y = x.copy()
    i = min(len(y), max(2, round(a * SR)))
    j = min(len(y), max(2, round(b * SR)))
    y[:i] *= np.sin(np.linspace(0, PI / 2, i)) ** 2
    y[-j:] *= np.cos(np.linspace(0, PI / 2, j)) ** 2
    return y


def env(t, knots):
    return np.interp(t, *zip(*knots))


def freqphase(hz):
    return np.cumsum(hz, dtype=float) * (TAU / SR)


def band(x, low=50, high=8500, n=2, rate=SR):
    if low is None:
        sos = signal.butter(n, high, "lowpass", fs=rate, output="sos")
    elif high is None:
        sos = signal.butter(n, low, "highpass", fs=rate, output="sos")
    else:
        sos = signal.butter(n, (low, high), "bandpass", fs=rate, output="sos")
    return signal.sosfilt(sos, x)


def peak(x, hz, q, rate=SR):
    return signal.lfilter(*signal.iirpeak(hz, q, fs=rate), x)


def noise(rng, t, low, high):
    return unit(band(rng.normal(size=len(t)), low, high))


def grain(rng, t, rate):
    n = max(4, math.ceil(t[-1] * rate) + 2)
    return np.interp(t, np.arange(n) / rate, rng.normal(size=n))


def note(txt):
    # Standard concert pitch. Only G, A, B, D and E plus a handful of
    # ornamental neighbouring tones occur in the composed phrases.
    letter = txt[0]
    octave = int(txt[-1])
    midi = (octave + 1) * 12 + dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)[letter]
    midi += txt.count("#") - txt.count("b")
    return 440 * 2 ** ((midi - 69) / 12)


def echo_ir(length, seed, reflect=1.0):
    # Decaying timber and bank reflections. Work at 16 kHz for the diffuse
    # return only. The direct path always stays at the original sample rate.
    rng = np.random.default_rng(seed)
    rate = SR // 3
    t = np.arange(round(rate * length)) / rate
    first = np.zeros_like(t)
    for dt, gain in [
        (0.017, 0.51),
        (0.034, 0.39),
        (0.061, 0.32),
        (0.127, 0.276),
        (0.158, 0.172),
        (0.213, 0.119),
    ]:
        f = round((dt + rng.uniform(-0.003, 0.003)) * rate * reflect)
        if f < len(t):
            first[f] = gain * rng.choice([-1, 1])
    cloud = band(rng.normal(size=len(t)), 155, 4910, 2, rate)
    cloud *= np.exp(-6.9078 * t / length) * ease(t, 0.036 * reflect, 0.098 * reflect)
    cloud /= np.linalg.norm(cloud) + 1.0e-9
    return first + 0.844 * cloud


class Bus:
    def __init__(self, name, seed):
        self.name = name
        self.seed = seed
        self.rng = np.random.default_rng(seed)
        self.panorama = np.zeros((N, 2), dtype=np.float32)
        self.events = []

    def insert(self, start, signal, pan):
        # Equal-power panning with a short time-of-arrival difference.
        at = round(start * SR)
        v = signal.astype(np.float32, copy=False)
        for ch, s in enumerate((-1, 1)):
            a = at + int(max(0, -s * pan) * 0.00054 * SR) if np.isscalar(pan) else at
            i0, i1 = max(0, a), min(a + len(v), N)
            if i0 >= i1:
                continue
            slim = slice(i0 - a, i1 - a)
            amount = pan if np.isscalar(pan) else pan[slim]
            self.panorama[i0:i1, ch] += v[slim] * np.sqrt(0.5 + s * 0.5 * amount)

    def add(self, time, samples, level, pan=0.0, label=None):
        v = soften(samples, 0.0007, 0.007)
        value = strongest(v)
        if value < 1.0e-7:
            raise ValueError(f"{self.name} silent event at {time}")
        if isinstance(pan, tuple):
            pan = np.linspace(*pan, len(samples), dtype=np.float32)
        self.insert(time, v * (db(level) / value), pan)
        if label:
            self.events.append(
                [round(float(time), 4), round(len(v) / SR, 4), label, round(float(level), 2)]
            )

    def wash(self, length, amount, reflect=1.0):
        direct = self.panorama
        mono = signal.resample_poly(direct[:, 0] + direct[:, 1], 1, 3)
        mono = band(mono, 118, 6230, 2, SR // 3)
        ref = rms(direct)
        for ch in (0, 1):
            ir = echo_ir(length, self.seed + 24 + ch, reflect)
            wet = signal.oaconvolve(mono.astype("f"), ir.astype("f"))[: len(mono)]
            wet = signal.resample_poly(wet, 3, 1)[:N]
            direct[:, ch] += wet * (ref * db(amount) / rms(wet))

    def filter(self, low, high):
        for ch in (0, 1):
            self.panorama[:, ch] = band(self.panorama[:, ch], low, high)

    def level(self, points):
        n = round(SR * 0.5)
        for a in range(0, N, n):
            t = np.arange(a, min(a + n, N)) / SR
            self.panorama[a : a + n] *= db(env(t, points))[:, None]

    def fade(self, start=0.19, end=1.25):
        i, j = round(start * SR), round(end * SR)
        self.panorama[:i] *= (np.sin(np.linspace(0, PI / 2, i)) ** 2)[:, None]
        self.panorama[-j:] *= (np.cos(np.linspace(0, PI / 2, j)) ** 2)[:, None]
