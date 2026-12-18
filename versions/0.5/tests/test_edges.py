"""An independent hold, half-blend and clean source, in both directions."""

import sys, unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from edges import sample, metric, MAX


class FilmEdges(unittest.TestCase):
    def setUp(self):
        self.a = np.zeros((128, 128), np.uint8) + 36
        self.a[:, 0:64] = 224
        self.b = self.a[:, ::-1].copy()

    def test_selection(self):
        p, threshold, n = sample(self.a, self.b)
        self.assertEqual((len(p), threshold, n), (MAX, 40, self.a.size))
        self.assertEqual(len(set(p["pos"])), MAX)
        self.assertTrue(np.all(self.a.ravel()[p["pos"]] == p["a"]))
        self.assertTrue(np.all(self.b.ravel()[p["pos"]] == p["b"]))

    def test_direction(self):
        a, b = self.a.ravel(), self.b.ravel()
        self.assertEqual(metric(a, a, b), [0.0, 0.0])
        self.assertEqual(metric(a, b, a), [1.0, 1.0])
        self.assertEqual(metric(np.uint8(a * 0.5 + b * 0.5), a, b), [0.5, 0.5])
        self.assertLess(metric(a + 1, a, b)[0], 0.01)

    def test_quiet_region(self):
        v = self.a.copy()
        v[:3, :8] = 208
        p, threshold, n = sample(self.a, v)
        self.assertEqual((len(p), threshold, n), (24, 12, 24))


if __name__ == "__main__":
    unittest.main()
