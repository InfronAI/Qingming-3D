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
from audio import music
from story import FILM, ACTS, LENGTH, ROOT, RIVER, FPS, source_second

N = LENGTH * SR
CUE_FILE = ROOT / "review/performance.json"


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

    def bridge(self, names):
        # These are the post-fader, pre-master effects of the original
        # river performance. Four runs are interrupted by cutaway shots.
        if isinstance(names, str):
            names = [names]
        run = []
        for slug, (first, last) in RIVER.items():
            start = (first - 1) // FPS
            end = last // FPS
            target = FILM[slug].start
            if (
                run
                and run[-1][1] == start
                and run[-1][2] + start - run[-1][0] == target
            ):
                run[-1][1] = end
            else:
                run.append([start, end, target])
        assert run == [[0, 19, 137], [19, 35, 160], [35, 52, 180], [52, 70, 201]]
        for name in names:
            file = ROOT / "work/mix" / (name + ".wav")
            raw, sr = sf.read(file, dtype="float32", always_2d=True)
            assert sr == SR and raw.shape == (70 * SR, 2)
            for a, b, at in run:
                length = (b - a) * SR
                samples = raw[int(a * SR) : int(b * SR)].copy()
                # Taper the transitions into the continuous five-minute
                # ambience. No changes of pitch or speed at the cutaways.
                h = int(0.083 * SR)
                if a:
                    samples[:h] *= np.sin(np.linspace(0.0, PI / 2, h, dtype="f"))[
                        :, None
                    ]
                if b < 70:
                    samples[-h:] *= np.cos(np.linspace(0.0, PI / 2, h, dtype="f"))[
                        :, None
                    ]
                self.panorama[at * SR : at * SR + length] += samples
            journal = json.loads(file.with_suffix(".json").read_bytes())
            for t, d, name, v in journal["events"]:
                if 0 <= t < 70:
                    self.events.append([round(source_second(t), 4), d, name, v])
        return self


def original_into(reel, composer, gain):
    # Re-orchestrate the seventy's music with fresh note starts on the
    # longer cut, instead of slicing an existing waveform across a breath.
    class Play:
        def __init__(self, name, seed):
            self.rng = np.random.default_rng(seed)

        def add(self, t, samples, level, pan, label):
            at = source_second(t)
            # The flute's pickup anticipates light on the far side of the
            # bridge. It follows the new listening shot, leaving the three
            # knocks in the clear. Preserve the original 360 ms lead-in.
            if label == "笛" and 51.6 < t < 52:
                at = FILM["out"].start + t - 52.0
                level -= 1.6
            reel.add(at, samples, level + gain, pan, label)

        def filter(self, lo, hi):
            reel.passband = (lo, hi)

        def wash(self, length, amount, reflect):
            reel.reverb = (length, amount, reflect)

        def fade(self):
            pass

    previous = music.Bus
    try:
        music.Bus = Play
        composer()
    finally:
        music.Bus = previous


def marks():
    return json.loads(CUE_FILE.read_bytes())["marks"]
