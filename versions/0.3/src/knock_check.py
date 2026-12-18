"""Trace the repeated one–pause–two signal from blocking to the PCM print.

This check compares authored times with independently measured attacks in
the final aligned stem. A screen frame is 2,000 samples at 48 kHz. These
positions are relative to the first exposure, not an encoder's preroll.
"""

import ast

import numpy as np
import soundfile as sf

from negatives import read
from production import OUTPUT, REVIEW, ROOT, demand, save, sha
from scoreparts.foley import BEATS
from story import FILM, FPS

CUES = {
    "knock": ("foreshore", None, "GIRL_TAPS"),
    "promise": ("foreshore", None, "PLEDGE"),
    "listen": ("bridgeviews", "listen", "beats"),
    "answer": ("passage", None, "ANSWER"),
    "echo": ("foreshore", None, "HEARD"),
}


def authored(module, func, variable):
    code = (ROOT / "src" / (module + ".py")).read_text()
    scope = ast.parse(code)
    if func:
        scope = next(
            n for n in scope.body if isinstance(n, ast.FunctionDef) and n.name == func
        )
    return next(
        ast.literal_eval(n.value)
        for n in scope.body
        if isinstance(n, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == variable for t in n.targets)
    )


def contrast(x, y):
    return 10.0 * np.log10(
        (np.square(x).mean() + 1.0e-12) / (np.square(y).mean() + 1.0e-12)
    )


def audit():
    score = read(REVIEW / "score.json")
    stem = next(s for s in score["tracks"] if s["name"] == "signal")
    mix = OUTPUT / "Paper-Swallow.wav"
    file = OUTPUT / "stems" / stem["file"]
    demand(sha(mix) == score["mix_sha256"] and sha(file) == stem["sha256"], file)
    results = []
    with sf.SoundFile(file) as part, sf.SoundFile(mix) as whole:
        sr = part.samplerate
        demand(sr == whole.samplerate == 48000 and len(part) == len(whole), mix)
        for slug, names in CUES.items():
            at = authored(*names)
            demand(at == BEATS[slug] and len(at) % 3 == 0, slug)
            for i in range(0, len(at), 3):
                a, b, c = at[i : i + 3]
                demand(b - a > (c - b) * 2 and c > b, slug)
            for i, delta in enumerate(at):
                t = FILM[slug].start + delta
                position = round(sr * t)
                radius = sr // 10
                part.seek(position - radius)
                whole.seek(position - radius)
                x = part.read(radius * 2)
                y = whole.read(radius * 2)
                energy = np.abs(x).max(axis=1)
                peak = float(energy.max())
                edge = int(np.flatnonzero(energy > 0.22 * peak)[0])
                lag = edge - radius
                window = slice(radius, radius + sr // FPS)
                db = contrast(x[window], (y - x)[window])
                demand(abs(lag) < sr // FPS / 2 and db > 0, (slug, i, lag, db))
                results.append(
                    {
                        "shot": slug,
                        "beat": i % 3 + 1,
                        "time": round(t, 5),
                        "frame": round(t * FPS) + 1,
                        "heard_only": slug == "echo",
                        "sample": position + lag,
                        "offset_samples": lag,
                        "attack_ms": round(1000 * lag / sr, 4),
                        "first_frame_db_above_rest": round(float(db), 2),
                    }
                )
    out = {
        "source": score["mix_sha256"],
        "signal": stem["sha256"],
        "sample_rate": sr,
        "max_abs_offset_ms": max(abs(s["attack_ms"]) for s in results),
        "minimum_contrast_db": min(s["first_frame_db_above_rest"] for s in results),
        "beats": results,
    }
    save(REVIEW / "knocks.json", out)
    print(
        "KNOCKS",
        len(results),
        "attacks",
        out["max_abs_offset_ms"],
        "ms",
        out["minimum_contrast_db"],
        "dB",
    )
    return out


if __name__ == "__main__":
    audit()
