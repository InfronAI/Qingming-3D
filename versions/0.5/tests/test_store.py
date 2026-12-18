"""Only temporary byte-identical retakes can be reclaimed."""

from pathlib import Path
import sys
from unittest.mock import patch
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import retake_store as storage


class TemporaryReels(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        root = Path(scratch.name).resolve()
        roll = root / "prints"
        roll.mkdir()
        self.first = roll / "pull.mp4"
        self.second = roll / "pull.mov"
        self.first.write_bytes(b"reel-one")
        self.second.write_bytes(b"reel-two")
        self.original = root / "movie"
        self.original.write_bytes(b"protected")
        copy = {"movies": {}, "records": {}}
        for f in (self.first, self.second):
            ext = f.suffix[1:]
            copy["movies"][ext] = "proof"
            copy["records"][ext] = {"pull": {"sha256": storage.sha(f)}}
        wrapper = root / "record.json"
        wrapper.write_text(json.dumps(copy))
        guard = patch.multiple(
            storage,
            LIST=wrapper,
            WORK=root,
            ROLL=roll,
            CHANGED=["pull"],
            media=lambda s, ext: roll / (s.slug + "." + ext),
            parent=lambda ext, sig: self.original,
            visit=lambda path, ext, refs: None,
        )
        guard.start()
        self.addCleanup(guard.stop)

    def test_multiple_runs_and_selective_recovery(self):
        with redirect_stdout(StringIO()):
            self.assertEqual(storage.compact(), 16)
            self.assertEqual(storage.compact(), 0)
            self.second.write_bytes(b"reel-two")
            self.assertEqual(storage.compact(), 8)
            self.assertEqual(self.original.read_bytes(), b"protected")

    def test_modified_reel_keeps_entire_set(self):
        self.second.write_bytes(b"newly-edited")
        with self.assertRaises(ValueError):
            storage.compact()
        self.assertTrue(self.first.exists() and self.second.exists())

    def test_never_remove_a_link(self):
        self.second.unlink()
        self.second.symlink_to(self.original)
        with self.assertRaises(ValueError):
            storage.compact()
        self.assertTrue(self.first.exists() and self.second.is_symlink())
        self.assertEqual(self.original.read_bytes(), b"protected")


if __name__ == "__main__":
    unittest.main()
