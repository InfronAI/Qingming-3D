"""Check every released speaking turn on a single loudspeaker.

Compare decoded centre-channel speech with the same isolated line, including
directional EQ, after folding both channels down. Test the actual edited
positions, including pre-laps at the two excerpt cuts. The measurement is
a signal check to flag omissions and slips, not a transcription or a claim
about human perception. FFmpeg honours the media's AAC priming edit.
"""

from __future__ import annotations
import subprocess as sp
import sys
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt
from production import demand, REVIEW
from soundcheck5 import compare, norm, db, SR, VOX
from media5 import WEB, PREVIEW, BRIDGE, SEQUENCE, FF
from subtext import cues
from story import FPS, LAST

WINDOW = butter(2, (320, 5800), btype="bandpass", fs=SR, output="sos")
STEP = SR // FPS


def positions(program):
    segments = (
        SEQUENCE if program == PREVIEW else [(110 * FPS, 70 * FPS)] if program == BRIDGE else [(0, LAST)]
    )
    pos = 0
    records = []
    for head, span in segments:
        for line in cues():
            start = round(line["start"] * SR)
            end = round(line["end"] * SR)
            middle = (start + end) // 2
            if head * STEP <= middle < (head + span) * STEP:
                # The excerpt mixes in the voice 81 ms before the picture.
                offset = (pos - head) * STEP + start
                demand(offset >= 0 and start >= head * STEP - 3888 and end <= (head + span) * STEP, line)
                records.append((line["id"], start, offset, end - start))
        pos += span
    demand(len(records) == (19 if program == PREVIEW else 11 if program == BRIDGE else 47), program)
    return records


def measure(program, actual=None):
    source = Path(actual or program)
    cmd = [
        *FF,
        "-i",
        str(source),
        "-map",
        "0:a:0",
        "-vn",
        "-sn",
        "-af",
        "pan=mono|c0=0.5*c0+0.5*c1",
        "-ar",
        str(SR),
        "-f",
        "f32le",
        "-",
    ]
    received = np.frombuffer(sp.check_output(cmd), dtype="<f4")
    rows = []
    with sf.SoundFile(VOX) as f:
        for key, origin, pos, n in positions(program):
            f.seek(origin)
            stereo = f.read(n)
            center = stereo.mean(axis=1)
            delivered = received[pos : pos + n]
            demand(len(delivered) == n, key)
            x = sosfilt(WINDOW, center)
            y = sosfilt(WINDOW, delivered)
            lag, match = compare(x, y)
            fold = db(norm(center) / norm(stereo))
            rows.append(
                dict(
                    id=key, start=pos, duration=n, mono_gain_db=fold, offset_samples=lag, correlation=match
                )
            )
    result = dict(
        file=source.name,
        lines=len(rows),
        low_correlation=min(r["correlation"] for r in rows),
        max_delay=max(abs(r["offset_samples"]) for r in rows),
        lowest_mono_gain_db=min(r["mono_gain_db"] for r in rows),
        readings=rows,
    )
    return result


def accept(result):
    for reading in result["readings"]:
        demand(
            abs(reading["offset_samples"]) < 24
            and reading["correlation"] > 0.65
            and reading["mono_gain_db"] > -3.1,
            (result["file"], reading),
        )
    return result


if __name__ == "__main__":
    trial = "--trial" in sys.argv
    for program in [WEB, PREVIEW, BRIDGE]:
        sample = program
        if trial and program != BRIDGE:
            sample = REVIEW / "progress" / ("Workprint.mp4" if program == WEB else program.name)
        result = measure(program, sample)
        print({k: v for k, v in result.items() if k != "readings"})
        print(sorted(result["readings"], key=lambda x: x["correlation"])[:2])
        accept(result)
