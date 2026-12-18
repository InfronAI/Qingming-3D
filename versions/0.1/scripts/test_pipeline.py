"""Exercise repair/versioning with disposable image data; never modifies a production shot."""

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main
from unittest.mock import patch
import os
import film
from PIL import Image


class OutputTests(TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.cwd = Path.cwd()
        os.chdir(self.tmp.name)
        Path("scripts").mkdir()
        Path("scripts/render.py").write_text("initial")
        Path("coin.blend").write_text("generation 1")
        self.calls = []
        self.mock = patch.object(film, "run", side_effect=self.render)
        self.mock.start()

    def render(self, args, log):
        self.calls.append(args[6:])
        for spec in args[6:]:
            a, b = map(int, spec.split("-"))
            for k in range(a, b + 1):
                Image.new("RGB", (960, 540), (k, 1, 3)).save(film.shotfile("keys", "coin", k))

    def tearDown(self):
        self.mock.stop()
        os.chdir(self.cwd)
        self.tmp.cleanup()

    def test_repair(self):
        film.verify("keys", "coin", True)
        film.verify("keys", "coin", True)
        self.assertEqual(self.calls, [["1-1", "36-36", "72-72"]])
        film.shotfile("keys", "coin", 1).unlink()
        bad = film.shotfile("keys", "coin", 72)
        bad.write_bytes(bad.read_bytes()[:86])
        with self.assertRaises(ValueError):
            film.verify("keys", "coin")
        film.verify("keys", "coin", True)
        self.assertEqual(self.calls[1], ["1-1", "72-72"])
        self.assertTrue(bad.with_suffix(".corrupt").exists())
        Image.new("RGB", (32, 18)).save(bad)
        film.verify("keys", "coin", True)
        self.assertEqual(self.calls[2], ["72-72"])

    def test_source_change(self):
        film.verify("keys", "coin", True)
        Path("coin.blend").write_text("generation 2")
        with self.assertRaises(RuntimeError):
            film.verify("keys", "coin")
        film.verify("keys", "coin", True)
        self.assertEqual(self.calls[0], self.calls[1])
        self.assertEqual(len(list(Path("renders/keys").glob("coin-old-*"))), 1)

    def test_check_does_not_create_directories(self):
        with self.assertRaises(RuntimeError):
            film.verify("keys", "coin")
        self.assertFalse(Path("renders").exists())

    def test_incomplete_manifest_preserves_original(self):
        film.verify("keys", "coin", True)
        pin = Path("renders/keys/coin/source.json")
        pin.write_text('{"scene":')
        with self.assertRaises(RuntimeError):
            film.verify("keys", "coin")
        self.assertEqual(pin.read_text(), '{"scene":')
        film.verify("keys", "coin", True)
        old = list(pin.parents[1].glob("coin-old-*"))
        self.assertEqual(len(old), 1)
        self.assertTrue((old[0] / "frame_0036.png").is_file())
        self.assertEqual(len(self.calls), 2)

    def test_renderer_change(self):
        film.verify("keys", "coin", True)
        Path("scripts/render.py").write_text("changed")
        with self.assertRaises(RuntimeError):
            film.verify("keys", "coin")
        film.verify("keys", "coin", True)
        self.assertEqual(len(self.calls), 2)

    def test_footer_and_mode(self):
        film.verify("keys", "coin", True)
        first = film.shotfile("keys", "coin", 1)
        first.write_bytes(first.read_bytes()[:-4])
        Image.new("P", (960, 540)).save(film.shotfile("keys", "coin", 36))
        film.verify("keys", "coin", True)
        self.assertEqual(self.calls[-1], ["1-1", "36-36"])
        film.verify("keys", "coin")

    def test_invalid_partial_edit_fails_before_render(self):
        with self.assertRaises(ValueError):
            film.assemble("draft", ["coin", "city"], "bad")
        self.assertFalse(Path("renders").exists())
        self.assertFalse(self.calls)

    def test_timing(self):
        self.assertEqual(film.offset["coin"], 28)
        self.assertEqual(film.offset["city"], 5)
        self.assertEqual(film.count["city"], 240)
        self.assertEqual(film.count["coin"], 72)
        self.assertEqual(sum(film.count.values()), 1440)
        self.assertEqual(film.offset["return"] + film.seconds["return"], 60)

    def test_short_reels_are_independent(self):
        self.assertNotIn("ducks", film.count)
        self.assertEqual(film.clip_count["ducks"], 120)
        self.assertEqual(list(film.chosen("keys", "ducks")), [1, 60, 120])
        self.assertEqual(sum(film.clip_count.values()), 1632)
        self.assertEqual(film.soundtrack(["slowcoin"]), (None, 0, False))
        self.assertEqual(film.soundtrack(list(film.count)), ("mix.wav", 0, False))
        for key in ("city", "ducks", "coin"):
            self.assertEqual(film.soundtrack([key]), (key + ".wav", 0, False))
        self.assertEqual(film.soundtrack(["steam"]), ("mix.wav", 26, True))
        with self.assertRaises(ValueError):
            film.assemble("final", list(film.clip_count), "bad")

    def test_settings(self):
        self.assertEqual(film.specs("preview", "city"), (720, "CYCLES", 8))
        for key in film.clip_count:
            self.assertEqual(film.specs("draft", key), (360, "CYCLES", 6))
            samples = (
                64
                if key in ("fruit", "flour", "steam", "coin", "soup", "toast", "cups", "slowcoin")
                else 48
            )
            self.assertEqual(film.specs("final", key), (1080, "CYCLES", samples))

    def test_matching_render_modes_for_repairs_and_scrambled_frames(self):
        spec = film.config("final", "coin")
        self.assertIs(spec["persistent_data"], False)
        for frames in (["1-72"], [43, 40, 44]):
            args = film.render_command("coin", "frames", spec, frames)
            self.assertEqual(args[:2], ["./blend", "coin.blend"])
            self.assertIn("use_persistent_data = False", args[args.index("--python-expr") + 1])
            self.assertEqual(
                args[args.index("--") + 1 :],
                ["frames", "1080", "CYCLES", "64", *map(str, frames)],
            )
        with patch.object(film, "cached_final", {"coin"}):
            previous = film.config("final", "coin")
        self.assertNotEqual(previous, spec)
        self.assertEqual(
            film.render_command("coin", "frames", previous, [43])[:2], ["./render", "coin"]
        )
        self.assertNotIn("persistent_data", film.config("draft", "coin"))

    def test_group_missing_ranges(self):
        with patch.object(film, "chosen", return_value=range(1, 10)):
            film.verify("keys", "coin", True)
            for k in [2, 3, 4, 6, 9]:
                film.shotfile("keys", "coin", k).unlink()
            film.verify("keys", "coin", True)
            self.assertEqual(self.calls, [["1-9"], ["2-4", "6-6", "9-9"]])

    def test_wrong_signature_when_every_frame_missing(self):
        film.verify("keys", "coin", True)
        for k in (1, 36, 72):
            film.shotfile("keys", "coin", k).unlink()
        Path("coin.blend").write_text("later")
        with self.assertRaises(RuntimeError):
            film.verify("keys", "coin")
        film.verify("keys", "coin", True)
        self.assertEqual(len(list(Path("renders/keys").glob("coin-old-*"))), 1)


if __name__ == "__main__":
    main()
