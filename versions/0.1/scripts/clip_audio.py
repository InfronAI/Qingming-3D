"""Prepare independent 24-bit prints of the two scenes excerpted from the master."""

import json
from pathlib import Path
import numpy as np
from scipy.signal import resample_poly
import soundfile as sf
from film import count, offset


def bridge(path=Path("output/audio")):
    rate = 48000
    n = count["city"] * rate // 24
    start = offset["city"] * rate
    mix, sr = sf.read(path / "mix.wav", start=start, frames=n, dtype="float64")
    assert sr == rate and mix.shape == (n, 2)
    # Balance this ten-second excerpt without changing any arrival times.
    mix *= 10 ** (np.array([-1.04, -0.54]) / 20)
    mix[:5760] *= np.sin(np.linspace(0, np.pi / 2, 5760))[:, None] ** 2
    mix[-15840:] *= np.cos(np.linspace(0, np.pi / 2, 15840))[:, None] ** 2
    temp = path / "city.partial.wav"
    assert np.max(abs(mix)) < 0.87 and np.isfinite(mix).all()
    sf.write(temp, mix, sr, subtype="PCM_24")
    temp.replace(path / "city.wav")
    print("Bridge", n, "samples")


def copper(path=Path("output/audio")):
    rate, fps = 48000, 24
    samples = count["coin"] * rate // fps
    start = offset["coin"] * rate
    master = float((path / "gain.txt").read_text())

    def stem(name):
        data, sr = sf.read(path / (name + ".wav"), start=start, frames=samples, dtype="float64")
        assert data.shape == (samples, 2) and sr == rate
        return data * master

    # At 1.75 s the cash lands on skin. Lift the room, finger movement and
    # melody while retaining headroom on the short, already prominent attack.
    t = np.arange(samples) / rate
    contact = (43 - 1) / fps

    def smooth(x):
        x = np.clip(x, 0, 1)
        return (3 - 2 * x) * x * x

    hold = smooth((t - contact + 0.035) / 0.030) * smooth((contact + 0.166 - t) / 0.124)
    foley_db = 7.3 - 4.45 * hold
    # Bring the left-leaning plucked phrase toward centre for this short cut.
    # Leave the two hand movements and the cash in their original stereo positions.
    out = (
        stem("ambience") * 10 ** (np.array([6.92, 7.36]) / 20)
        + stem("music") * 10 ** (np.array([7.03, 8.63]) / 20)
        + stem("foley") * 10 ** (foley_db[:, None] / 20)
    )
    # The clip plays independently. Keep sample zero and the last sample silent.
    out[:3840] *= np.sin(np.linspace(0, np.pi / 2, 3840))[:, None] ** 2
    out[-7200:] *= np.cos(np.linspace(0, np.pi / 2, 7200))[:, None] ** 2
    peak = np.max(np.abs(resample_poly(out, 4, 1, axis=0)))
    headroom = float(20 * np.log10(peak))
    levels = 10 * np.log10(np.mean(out**2, axis=0))
    report = dict(
        samples_per_channel=samples,
        rate=rate,
        contact_frame=43,
        contact_sample=int(contact * rate),
        peak_4x_dBTP=headroom,
        rms_dBFS_LR=levels.tolist(),
        peak_sample=int(np.argmax(abs(out)) // 2),
    )
    print(report)
    assert headroom <= -1.45 and np.isfinite(out).all()
    assert 0 <= report["peak_sample"] - report["contact_sample"] < 960
    temp = path / "coin.partial.wav"
    sf.write(temp, out, rate, subtype="PCM_24")
    temp.replace(path / "coin.wav")
    Path("review/coin-balance.json").write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    copper()
    bridge()
