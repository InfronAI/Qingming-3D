"""Guard the film-to-scroll relation, without requiring any rendered files."""

import sys
import unittest
from unittest.mock import patch
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from companion import W, H, CUT, LEAF, RAIL, index_box, alignment
from story import FILM, LENGTH, FPS, LAST
from parallel_text import LINES
from folio import text_shots, read, SHELF
from scrollbook import window
from margins import MARGINS
from assembly import cues
import printing


class BookTest(unittest.TestCase):
    def test_original_crop_and_rail(self):
        self.assertEqual((W, H), (1080, 1920))
        self.assertEqual(W * 16, H * 9)
        self.assertEqual(CUT[:3], (W, W // 2, 0))
        self.assertEqual(LEAF[:3], CUT[:3])
        self.assertLess(CUT[-1] + CUT[1], LEAF[-1])
        self.assertLess(LEAF[-1] + LEAF[1], RAIL[1])
        for shot in FILM.values():
            x0, x1 = index_box(shot)
            self.assertLessEqual(RAIL[0], x0)
            self.assertLess(x0, x1)
            self.assertLessEqual(x1, RAIL[0] + RAIL[2])
        self.assertGreater(index_box(FILM["brook"])[0], index_box(FILM["avenue"])[1])

    def test_cuts_and_legend(self):
        self.assertEqual(list(LINES), list(FILM))
        self.assertEqual(len(LINES), 54)
        self.assertEqual(sum(s.count for s in FILM.values()), LENGTH * FPS)
        self.assertEqual(LAST, 7200)
        for clip in FILM.values():
            screen, roll = LINES[clip.slug]
            self.assertTrue(0 < len(screen) <= 19 and 0 < len(roll) <= 19)
            self.assertLessEqual(len(screen) + len(roll), clip.seconds * 9)
            self.assertNotEqual(screen, roll)

    def test_references(self):
        records = {
            v["id"]
            for name in ("images", "films", "reading")
            for v in read(SHELF / (name + ".json"))
        }
        for row in text_shots():
            self.assertEqual(row["refs"][0], "S01")
            self.assertTrue(set(row["refs"]) <= records)
            self.assertEqual(row["view"], MARGINS[row["slug"]][0])
            self.assertEqual(row["added"], MARGINS[row["slug"]][1])
            if row["slug"] in ("barrow", "inn", "avenue"):
                self.assertIn("R04", row["refs"])
        # The 脚店 sign sits under the arch, near the lower edge of S01.
        x, y, w, h = window("inn")
        self.assertTrue(x < 17030 < x + w and y < 1710 < y + h)
        self.assertIn("驴", cues()["zh-Hans"][35][2])

    def test_paired_motion(self):
        rng = np.random.default_rng(275)
        images = rng.integers(0, 256, (6, 24, 28), dtype=np.uint8)
        self.assertEqual(alignment(images, images, "hull")["pairs"], 5)
        # A perfect one-frame shift has zero error against its neighbour.
        # The expected ratio is infinite. It must fail the motion check.
        with np.errstate(divide="ignore"):
            self.assertRaisesRegex(
                ValueError, "inf", alignment, images, np.roll(images, 1, axis=0), "hull"
            )
        shifted = np.roll(images, 1, axis=0) ^ np.uint8(1)
        self.assertRaises(ValueError, alignment, images, shifted, "hull")
        smear = images.copy()
        smear[2] = ((images[2].astype(np.uint16) + images[1]) // 2).astype("uint8")
        self.assertRaises(ValueError, alignment, images, smear, "hull")

    def test_pausing_closes_raw_encoder(self):
        # A stalled reader must receive EOF even if interrupted between takes.
        class ClosedOnPause:
            stdin = None

            def __enter__(self):
                from io import BytesIO

                self.stdin = BytesIO()
                return self

            def __exit__(self, *err):
                pass

            def poll(self):
                return None

            def wait(self, timeout=None):
                if not self.stdin.closed or timeout is None:
                    raise AssertionError("Still blocked")
                return 0

        class Pause(Exception):
            pass

        stream = ClosedOnPause()
        with (
            patch.object(printing, "command", return_value=["ffmpeg"]),
            patch.object(printing.sp, "Popen", return_value=stream),
        ):
            with self.assertRaises(Pause):
                with printing.encoder() as pipe:
                    pipe.write(b"frame")
                    raise Pause
        self.assertTrue(stream.stdin.closed)
