"""Publishing must fail closed if a full encode is stale or incomplete."""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import screening as screen
from dailies import signature
from production import ROOT, save, scene_key, sha


class ScreeningTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.enterContext(
            patch.multiple(
                screen,
                REVIEW=self.work,
                MOVIE=self.work / "film.mp4",
                MASTER=self.work / "film.mov",
                BOARD=self.work / "board.mp4",
                SAMPLE=self.work / "sample.mp4",
                EDITION={"movie": None},
            )
        )
        self.mix = {"mix_sha256": "audio"}
        screen.BOARD.write_bytes(b"animatic")
        screen.SAMPLE.write_bytes(b"opening shot")
        save(
            self.work / "storyboard.json",
            {
                "scene": scene_key(),
                "audio": "audio",
                "sample": sha(screen.SAMPLE),
                "animated": screen.CUTS["reach"][1],
                "sha256": sha(screen.BOARD),
            },
        )

    def checked_pair(self):
        screen.MOVIE.write_bytes(b"film")
        screen.MASTER.write_bytes(b"master")
        hashes = {p.name: sha(p) for p in [screen.MOVIE, screen.MASTER]}
        save(
            self.work / "post.json",
            {
                "input": {
                    "scene_key": scene_key(),
                    "grade_key": signature(),
                    "encoder": sha(ROOT / "src/deliver.py"),
                    "mix": "audio",
                },
                "sha256": hashes,
            },
        )
        save(
            self.work / "cinema.json",
            {
                "scene": scene_key(),
                "files": {name: {"sha256": value} for name, value in hashes.items()},
                "comparison": {"frames": list(range(screen.LAST))},
            },
        )

    def test_proof_and_changed_sample(self):
        self.assertEqual(screen.select_media(self.mix), screen.BOARD)
        screen.SAMPLE.write_bytes(b"other shot")
        with self.assertRaises(ValueError):
            screen.select_media(self.mix)

    def test_partial_files(self):
        (self.work / "film.partial.mp4").write_bytes(b"writing")
        self.assertEqual(screen.select_media(self.mix), screen.BOARD)
        screen.MOVIE.write_bytes(b"film without checks")
        with self.assertRaises(OSError):
            screen.select_media(self.mix)

    def test_promote_only_after_both_checks(self):
        self.checked_pair()
        self.assertEqual(screen.select_media(self.mix), screen.MOVIE)
        with self.assertRaises(ValueError):
            screen.select_media({"mix_sha256": "replacement"})
        screen.MASTER.write_bytes(b"damaged")
        with self.assertRaises(ValueError):
            screen.select_media(self.mix)

    def test_changed_timeline(self):
        self.checked_pair()
        with (
            patch.object(screen, "LAST", screen.LAST + 1),
            self.assertRaises(ValueError),
        ):
            screen.select_media(self.mix)


if __name__ == "__main__":
    unittest.main()
