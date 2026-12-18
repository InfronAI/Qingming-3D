"""Regression test for the exposure/adjacent-frame registration measure."""

from contextlib import redirect_stdout
import io
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import oar_pixels as metric


class OarRegistration(unittest.TestCase):
    def setUp(self):
        # A high-contrast strip travels across a static background.
        self.exposures = np.full((3, 64, 88), 32, dtype=np.uint8)
        self.boxes = []
        for i, origin in enumerate((10, 20, 30)):
            self.exposures[i, :, origin : origin + 12] = 216
            self.boxes.append(
                dict(frame=241 + i, xyxy=[[origin - 10, -5, origin + 22, 66]])
            )

    def review(self, actual):
        with (
            patch.multiple(metric, WIDTH=88, HEIGHT=64),
            patch.object(metric, "decode", return_value=iter(actual)),
            redirect_stdout(io.StringIO()),
        ):
            return metric.inspect(Path(__file__), self.exposures, self.boxes, 10)

    def test_accepts_codec_roundoff(self):
        result = self.review(self.exposures + 1)
        self.assertLess(result["max_error_ratio"], 0.01)
        self.assertEqual([len(r["checks"]) for r in result["trace"]], [1, 2, 1])

    def test_rejects_a_doubled_edge_at_one_instant(self):
        mixed = self.exposures.copy()
        mixed[1] = (2 * self.exposures[1].astype(int) + self.exposures[0]) // 3
        with self.assertRaisesRegex(ValueError, "test_oar_pixels"):
            self.review(mixed)

    def test_rejects_previous_frame(self):
        held = self.exposures.copy()
        held[1] = self.exposures[0]
        with self.assertRaisesRegex(ValueError, "test_oar_pixels"):
            self.review(held)


if __name__ == "__main__":
    unittest.main()
