"""One clock for the feature, in 48 kHz stereo. Tails may ring through
an edit. Only a cue's attack is mapped to a new shot.
"""

from pathlib import Path
import json
import numpy as np
import soundfile as sf
from scipy import signal

from audio.base import (
    SR,
    Bus,
    ease,
    window,
    soften,
    unit,
    peak,
    rms,
    noise,
    db,
    band,
    seconds,
    env,
    grain,
    echo_ir,
    freqphase,
    note,
    PI,
    TAU,
)
from story import FILM, ACTS, LENGTH, ROOT, RIVER, FPS, source_second

N = LENGTH * SR


def when(slug, t=0):
    return FILM[slug].start + t


class Reel(Bus):
    def __init__(self, name, seed):
        self.name = name
        self.seed = seed
        self.rng = np.random.default_rng(seed)
        self.panorama = np.zeros((N, 2), np.float32)
        self.events = []
        self.reverb = None
        self.passband = None

    def insert(self, start, signal, pan):
        v = np.asarray(signal, dtype="f")
        at = round(start * SR)
        for channel, direction in enumerate((-1, 1)):
            a = at
            if np.isscalar(pan):
                a += int(max(0, -direction * pan) * 0.00052 * SR)
            i0 = max(0, a)
            i1 = min(a + len(v), N)
            if i0 >= i1:
                continue
            sub = slice(i0 - a, i1 - a)
            amount = pan if np.isscalar(pan) else pan[sub]
            self.panorama[i0:i1, channel] += v[sub] * np.sqrt(
                0.5 + direction * 0.5 * amount
            )

    def at(self, slug, t, samples, level, pan=0.0, label=None):
        self.add(when(slug, t), samples, level, pan, label)

    def level(self, points):
        # Work in blocks to avoid simultaneous 300-second double arrays.
        size = SR * 2
        for a in range(0, N, size):
            t = np.arange(a, min(a + size, N)) / SR
            self.panorama[a : a + size] *= db(env(t, points))[:, None]

    def colour(self, lo, hi):
        filt = signal.butter(2, [lo, hi], btype="bandpass", fs=SR, output="sos")
        for ch in range(2):
            cur = np.zeros((len(filt), 2))
            for i in range(0, N, SR * 7):
                p = self.panorama[i : i + SR * 7, ch]
                p[:], cur = signal.sosfilt(filt, p, zi=cur)

    def bloom(self, length, amount, reflect=1.0):
        # Overlap-add with a decaying bank of early reflections at 16 kHz.
        # The reflected signal uses the same gain at every splice.
        mono = (self.panorama[:, 0] + self.panorama[:, 1]) * 0.5
        low = signal.resample_poly(mono, 1, 3)
        del mono
        low = band(low, 119, 6250, 2, SR // 3).astype("f")
        ref = float(np.mean(np.square(self.panorama), dtype="d")) ** 0.5
        if ref < 1e-9:
            return
        for ch in (0, 1):
            ir = echo_ir(length, self.seed + 1923 + ch, reflect).astype("f")
            wet = signal.oaconvolve(low, ir)[: len(low)]
            wet = signal.resample_poly(wet, 3, 1)[:N]
            wet *= ref * db(amount) / max(1e-9, rms(wet))
            self.panorama[:, ch] += wet
            del wet

    def finish(
        self, *, lo=39.0, hi=13600.0, tail=None, envelope=None, fade=(0.28, 1.35)
    ):
        if envelope:
            self.level(envelope)
        if self.passband:
            lo, hi = self.passband
        self.colour(lo, hi)
        if tail or self.reverb:
            self.bloom(*(tail or self.reverb))
        self.fade(*fade)
        return self

