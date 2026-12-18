"""Verify decoded sound against the stems, WAV prints and synchronised events."""

from pathlib import Path
import json
import re
import subprocess
import sys

import numpy as np
from scipy import signal
import soundfile as sf

from film import offset, count, clip_count, checksum

audio = Path("output/audio")
sr = 48000
samples = sum(count.values()) * (sr // 24)


def read(file):
    a, rate = sf.read(audio / file, dtype="float64")
    assert rate == sr and a.shape == (samples, 2)
    assert abs(a).max() < 0.99999 and np.isfinite(a).all()
    return a


def meter(path, a):
    proc = subprocess.run(
        [
            "ffmpeg",
            "-nostats",
            "-hide_banner",
            "-xerror",
            "-i",
            path,
            "-map",
            "0:a:0",
            "-af",
            "ebur128=peak=true",
            "-f",
            "null",
            "-",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    summary = proc.stderr.rsplit("Summary:", 1)[-1]

    def metric(field):
        return float(re.search(r"^\s*" + field + r":\s+([-0-9.]+)", summary, re.M)[1])

    lufs, lra, true_peak = metric("I"), metric("LRA"), metric("Peak")
    levels = 10 * np.log10(np.mean(a.astype("float64") ** 2, axis=0))
    balance = float(levels[1] - levels[0])
    assert abs(balance) < 0.5 and true_peak <= -1 and -19 < lufs < -16
    assert np.max(np.abs(a[:480])) < 0.01 and np.max(np.abs(a[-480:])) < 0.01
    return {
        "integrated_LUFS": lufs,
        "loudness_range_LU": lra if len(a) >= 6 * sr else None,
        "true_peak_dBTP": true_peak,
        "rms_dBFS_LR": levels.tolist(),
        "right_minus_left_dB": balance,
    }


def correlation(a, b):
    return float(np.sum(a * b) / (np.linalg.norm(a) * np.linalg.norm(b)))


def transient_ms(a):
    # The cup continues to resonate after impact. Measure the short bright attack
    # independently of the absolute peak of the waveform or the music underneath.
    block = a.reshape(-1, sr // 1000, 2)
    change = np.diff(block, axis=1)
    return int(np.argmax(np.mean(change**2, axis=(1, 2)))) - 80


def events(foley, mix, decoded):
    out = {}
    for event, shot, frame in [
        ("lid", "steam", 1),
        ("bamboo", "steam", 17),
        ("cash", "coin", 43),
        ("toast", "cups", 33),
    ]:
        i = (offset[shot] * 24 + frame - 1) * (sr // 24)
        span = slice(i - 3840, i + 7680)
        fx, reference, actual = foley[span], mix[span], decoded[span]
        corr = correlation(actual, reference)
        lag = int(
            np.argmax(
                signal.correlate(np.mean(actual, axis=1), np.mean(reference, axis=1), method="fft")
            )
        ) - (len(reference) - 1)
        peak = (np.argmax(abs(fx).max(axis=1)) - 3840) / (sr / 1000)
        attack, heard = transient_ms(fx), transient_ms(actual)
        assert 0 <= attack <= 20 and 0 <= heard <= 21, (event, attack, heard)
        assert 0 <= peak < 1000 / 24 and corr > 0.97 and abs(lag) <= 1, (event, peak, corr, lag)
        out[event] = {
            "shot": shot,
            "frame": frame,
            "seconds": i / sr,
            "sample": i,
            "foley_transient_ms": attack,
            "decoded_transient_ms": heard,
            "peak_offset_ms": float(peak),
            "decoded_correlation": corr,
            "decoded_lag_samples": lag,
        }
    return out


def check_master(movie):
    mix, foley = read("mix.wav"), read("foley.wav")
    gain = float((audio / "gain.txt").read_text())
    error = float(np.max(abs((read("ambience.wav") + read("music.wav") + foley) * gain - mix)))
    assert error < 0.00001, error
    wave = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-xerror", "-i", movie, "-map", "0:a:0", "-f", "f32le", "-"]
    )
    decoded = np.frombuffer(wave, dtype="<f4").reshape(-1, 2)
    assert 0 <= len(decoded) - samples < 1024 and np.isfinite(decoded).all()
    padding = len(decoded) - samples
    decoded = decoded[:samples]
    corr = correlation(decoded, mix)
    assert corr > 0.99, corr
    report = {
        "source_sha256": checksum(audio / "mix.wav"),
        "stems_max_error": error,
        "mix_correl": corr,
        "aac_samples": len(decoded),
        "encoder_padding": padding,
        "mix": meter(audio / "mix.wav", mix),
        "decoded": meter(movie, decoded),
        "events": events(foley, mix, decoded),
    }
    print(json.dumps(report, indent=2))
    Path("review", movie.stem + "-audio.json").write_text(json.dumps(report, indent=2))


def clip_events(shot):
    if shot == "coin":
        yield "cash", 43.0, 0
    if shot == "ducks":
        cues = json.loads(Path("assets/water-cues.json").read_text())
        for q in cues:
            if q["kind"] != "wake":
                yield q["kind"], q["frame"], q["distance"] / 343
    if shot == "city":
        yield "under_bridge", 120.0, 0
        yield "beyond_bridge", 175.0, 0


def check_clip(movie, shot):
    source = audio / (shot + ".wav")
    a, rate = sf.read(source, dtype="float64")
    n = clip_count[shot] * (sr // 24)
    assert rate == sr and a.shape == (n, 2) and sf.info(source).subtype == "PCM_24"
    wave = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-xerror", "-i", movie, "-map", "0:a:0", "-f", "f32le", "-"]
    )
    decoded = np.frombuffer(wave, dtype="<f4").reshape(-1, 2)
    assert 0 <= len(decoded) - n < 1024 and np.isfinite(decoded).all()
    padding = len(decoded) - n
    decoded = decoded[:n]
    corr = correlation(a, decoded)
    assert corr > 0.99, corr
    points = []
    for name, f, delay in clip_events(shot):
        i = round(((f - 1) / 24 + delay) * sr)
        src, dst = (x[i - 3840 : i + 7680] for x in (a, decoded))
        lag = int(
            np.argmax(signal.correlate(dst.mean(axis=1), src.mean(axis=1), method="fft"))
            - (len(src) - 1)
        )
        local = correlation(src, dst)
        event = dict(
            action=name,
            frame=f,
            propagation_ms=1000 * delay,
            sample=i,
            lag_samples=lag,
            correlation=local,
        )
        if name == "cash":
            event["decoded_transient_ms"] = transient_ms(dst)
            assert 0 <= event["decoded_transient_ms"] < 21
        assert abs(lag) <= 1 and local > 0.98, event
        points.append(event)
    report = dict(
        shot=shot,
        source_sha256=checksum(source),
        aac_samples=n,
        encoder_padding=padding,
        mix_correl=corr,
        mix=meter(source, a),
        decoded=meter(movie, decoded),
        events=points,
    )
    Path("review", movie.stem + "-audio.json").write_text(json.dumps(report, indent=2))
    print("Stereo verified", movie, report["decoded"], "correlation", corr, "windows", len(points))


def check(movie):
    shot = movie.stem.removesuffix("-preview").removesuffix("-draft")
    if shot in {"ducks", "city", "coin"}:
        check_clip(movie, shot)
    else:
        check_master(movie)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("Supply at least one MP4.")
    for filename in sys.argv[1:]:
        check(Path(filename))
