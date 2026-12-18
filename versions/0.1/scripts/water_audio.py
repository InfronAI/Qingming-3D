"""A five-second stereo detail of the inlet. Share the river, omit the score."""

from pathlib import Path
import json

import numpy as np
from scipy.signal import butter, sosfilt, resample_poly
import soundfile as sf

import audio as a


def bead(time, pan, second):
    # Air trapped under the bead sounds for a moment as it resurfaces.
    t = a.time(0.123)
    f = 1237 if second else 1031
    v = a.sine(f * (1 + 1.5 * t), t) + 0.16 * a.sine(1.91 * f, t)
    a.add(1, time + 0.002, v * (1 - np.exp(-1271 * t)) * np.exp(-t * 43), 0.0214, pan)
    a.tick(time, 619, 4870, 0.011, 0.0145, pan)


def make():
    events = json.loads(Path("assets/water-cues.json").read_text())
    fs = a.fs
    n = fs * 5
    a.ambience()
    bed = a.tr[0, :n].copy()
    a.tr[:] = 0
    a.stream(571)
    for q in events:
        pan = 0.806 * q["pan"]
        time = (q["frame"] - 1) / a.fps + q["distance"] / 343
        hen = "hen" in q["bird"]
        action = q["kind"]
        if action == "call":
            a.quack(time, pan, hen)
        elif action == "wake":
            strength = a.U(0.0013, 0.0031) * (2.2 / q["distance"])
            a.brush(time - 0.183, 0.354, strength, pan, 481, 3852)
            a.drops(time - 0.147, 0.27, 3, strength * 1.23, pan)
        elif action == "duck_dip":
            a.brush(time - 0.044, 0.246, 0.0061, pan, 316, 2154)
            a.tick(time, 165, 1507, 0.041, 0.0114, pan)
            a.drops(time, 0.149, 12, 0.0147, pan)
        elif action == "duck_lift":
            a.brush(time - 0.088, 0.277, 0.0053, pan)
            a.drops(time, 0.122, 7, 0.0131, pan)
        elif action == "bead":
            bead(time, pan, hen)
        else:
            raise ValueError(action)

    # Reflections from the two abutments return at slightly different times.
    close = a.tr[0, :n] * 1.44 + a.tr[1, :n]
    mix = 0.405 * bed + close
    reflected = sosfilt(butter(2, 3250, fs=fs, output="sos"), close, axis=0)
    for c in range(2):
        for delay, g in [(0.019, 0.149), (0.032, 0.076), (0.056, 0.042)]:
            k = round((delay + c * 0.0037) * fs)
            mix[k:, c] += g * reflected[:-k, 1 - c]
    mix = sosfilt(butter(2, 49, fs=fs, btype="highpass", output="sos"), mix, axis=0)
    mix[:4800] *= np.sin(np.linspace(0, np.pi / 2, 4800))[:, None] ** 2
    mix[-14400:] *= np.cos(np.linspace(0, np.pi / 2, 14400))[:, None] ** 2
    mix *= np.array([0.969, 1.033])
    peak = np.max(np.abs(resample_poly(mix, 4, 1, axis=0)))
    gain = min(10 ** (-1.87 / 20) / peak, 0.081 / np.std(mix))
    mix *= gain
    assert mix.shape == (240000, 2) and np.isfinite(mix).all()
    sf.write(a.out / "ducks.wav", mix, fs, subtype="PCM_24")
    print("INLET", len(events), gain, np.std(mix, axis=0), 20 * np.log10(gain * peak))


if __name__ == "__main__":
    make()
