"""Channel fold-down and actual excerpt timing, including two audio pre-laps."""

from pathlib import Path
import sys
import unittest
from unittest.mock import patch
import tempfile
import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import audibility5 as mono
from media5 import BRIDGE, PREVIEW, WEB
from libretto import LINES
from speech_motion import clock


class PlaybackSpeech(unittest.TestCase):
    def test_full_mix_and_short_film(self):
        main = mono.positions(WEB)
        self.assertEqual([v[0] for v in main], [line.key for line in LINES])
        for line, (key, start, pos, n) in zip(LINES, main):
            mark = clock(line)
            self.assertEqual((start, n), (mark["first_sample"], mark["samples"]))
            self.assertEqual(start, pos)
        bridge = mono.positions(BRIDGE)
        self.assertEqual([r[0] for r in bridge], [r[0] for r in main[17:28]])
        for key, start, pos, n in bridge:
            self.assertEqual(pos, start - 110 * mono.SR)

    def test_excerpt_includes_first_consonant(self):
        positions = mono.positions(PREVIEW)
        self.assertEqual(len(positions), 19)
        records = {k: p for k, _, p, _ in positions}
        self.assertEqual(records["furl"], round((24.75 - 0.016) * mono.SR))
        self.assertEqual(records["order"], round((39 - 0.026) * mono.SR))
        self.assertTrue(all(p >= 0 and p + n < 45 * mono.SR for _, _, p, n in positions))

    def test_missing_speech_or_one_frame_slip_is_rejected(self):
        signal = np.random.default_rng(5325).standard_normal(24000).astype("<f4") * 0.08
        with tempfile.TemporaryDirectory() as folder:
            clip = Path(folder) / "reference.wav"
            sf.write(clip, np.stack([signal, signal], axis=1), mono.SR, subtype="PCM_24")

            def run(delivered):
                with (
                    patch.object(mono, "VOX", clip),
                    patch.object(mono, "positions", return_value=[("road", 0, 0, len(signal))]),
                    patch.object(mono.sp, "check_output", return_value=delivered.tobytes()),
                ):
                    return mono.accept(mono.measure(WEB))

            self.assertEqual(run(signal)["max_delay"], 0)
            for sound in (np.roll(signal, 2000), np.zeros_like(signal)):
                with self.assertRaises(ValueError):
                    run(sound)


if __name__ == "__main__":
    unittest.main()
