"""Small, self-contained tests of the album, ZIP manifests, audio and real MP4 encoding."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main
from unittest.mock import patch
import os

import numpy as np
from PIL import Image
import soundfile as sf

import album
import export_cut
import film
import package
import mezzanine
import review
import stills
from verify_media import verify_movie


class ExportTests(TestCase):
    def test_invalid_targets_and_ranges_fail_before_blender(self):
        with TemporaryDirectory() as tmp, patch.object(export_cut, "run") as render:
            source = Path(tmp, "new.blend")
            target = Path(tmp, "new.mp4")
            with self.assertRaises(ValueError):
                export_cut.export(source, target)
            source.write_bytes(b"edit")
            for bounds in [(-1, 24), (10, 9)]:
                with self.assertRaises(ValueError):
                    export_cut.export(source, target, bounds)
            with self.assertRaises(ValueError):
                export_cut.export(source, source)
            target.write_bytes(b"previous cut")
            with self.assertRaises(FileExistsError):
                export_cut.export(source, target)
            self.assertEqual(target.read_bytes(), b"previous cut")
            self.assertEqual(source.read_bytes(), b"edit")
            render.assert_not_called()

    def test_target_can_appear_between_render_and_publication(self):
        with TemporaryDirectory() as tmp:
            candidate, target = Path(tmp, "candidate.mp4"), Path(tmp, "cut.mp4")
            candidate.write_bytes(b"new")
            target.write_bytes(b"old")
            with self.assertRaises(FileExistsError):
                export_cut.publish(candidate, target)
            self.assertEqual(target.read_bytes(), b"old")

    def test_no_hard_links(self):
        with TemporaryDirectory() as tmp, patch.object(os, "link", side_effect=OSError):
            candidate, target = Path(tmp, "candidate.mp4"), Path(tmp, "cut.mp4")
            candidate.write_bytes(b"first")
            export_cut.publish(candidate, target)
            candidate.write_bytes(b"next")
            with self.assertRaises(FileExistsError):
                export_cut.publish(candidate, target)
            self.assertEqual(target.read_bytes(), b"first")
            target.unlink()
            with patch.object(export_cut.shutil, "copyfileobj", side_effect=OSError):
                with self.assertRaises(OSError):
                    export_cut.publish(candidate, target)
            self.assertFalse(target.exists())


class FrameContinuityTests(TestCase):
    def test_dark_object_against_an_unchanged_background(self):
        ref = np.full((90, 160, 3), 135, np.uint8)
        good = review.compare_draft(ref, ref, "slowcoin", 64)
        rgb = ref.copy()
        rgb[25:36, 65:76] = 0
        bad = review.compare_draft(rgb, ref, "slowcoin", 65)
        self.assertLess(bad[0], 2.0)
        self.assertEqual(review.reference_report([good, bad, good])["failures"], [2])

    def test_dissolves_only_apply_to_the_full_film(self):
        frame = np.full((90, 160, 3), 152, np.uint8)
        black = np.zeros_like(frame)
        for shot, k in [("creek", 1), ("return", 96)]:
            self.assertEqual(review.compare_draft(frame, black, shot, k), (0, 0, 0))
        self.assertEqual(review.compare_draft(frame, frame // 2, "creek", 7), (0, 0, 0))
        self.assertGreater(review.compare_draft(frame, black, "ducks", 1)[0], 100)

    def test_tint_changes_in_a_single_region(self):
        ref = np.full((90, 160, 3), 110, np.uint8)
        rgb = ref.copy()
        rgb[10:20, 40:50] = [230, 60, 60]
        value = review.compare_draft(rgb, ref, "city", 88)
        self.assertEqual(value[2], 0)
        self.assertEqual(review.reference_report([value])["failures"], [1])


class TimelineTests(TestCase):
    def test_standalone_action_keys(self):
        keys = film.clip_keys("city")
        self.assertEqual(keys, [1, 45, 62, 120, 158, 202, 221, 240])
        for name in ("gray", "environment"):
            self.assertEqual(film.clip_keys(name), keys)
        for name in ("city", "coin", "ducks", "slowcoin"):
            args = film.clip_seek_args(name)
            self.assertEqual(args[0], "-force_key_frames")
            starts = {round(float(t) * 24) + 1 for t in args[1].split(",")}
            q = next(r for r in album.data()["chapters"] if r["id"] == name)
            self.assertTrue({k for k, _ in q["moments"]} <= starts)
        self.assertFalse(film.clip_seek_args("Bian-River"))
        self.assertFalse(film.clip_seek_args("contact-test"))

    def test_bookmarks(self):
        rows = album.data()["chapters"]
        self.assertEqual(len(rows), 16)
        self.assertEqual([v["id"] for v in rows[-2:]], ["ducks", "slowcoin"])
        self.assertEqual(rows[-1]["start"], 0)
        end = 0
        for row in rows[: album.data()["mainCount"]]:
            self.assertEqual(row["start"], end)
            end += row["length"]
            self.assertLessEqual(row["pick"], row["length"])
            self.assertIn((row["id"], row["pick"]), stills.frames.items())
        self.assertEqual(end, 1440)
        self.assertEqual(album.stamp(714), "00:00:29.750")
        self.assertEqual(album.stamp(1304), "00:00:54.333")
        self.assertEqual(album.stamp(1440), "00:01:00.000")

    def test_cues(self):
        for k, cues in album.data()["captions"].items():
            limit = 1440 if k == "master" else film.clip_count[k]
            self.assertGreater(len(cues), 0)
            last = 0
            for start, end, text in cues:
                self.assertTrue(last <= start < end <= limit and text)
                last = end
            out = album.webvtt(cues)
            self.assertEqual(out.count("-->"), len(cues))
            self.assertTrue(out.startswith("WEBVTT\n\n"))
        self.assertNotIn("鸭叫", album.webvtt(album.cues(film.count)))

    def test_caption_attack(self):
        captions = album.data()["captions"]
        self.assertEqual(captions["coin"][1][0], 42)
        for label, index in (("钱落入", 714), ("金边轻碰", 1304)):
            q = next(c for c in captions["master"] if label in c[2])
            self.assertEqual(q[0], index)
        self.assertTrue(
            all(
                24 <= end - start and 24 * len(text) <= 10 * (end - start)
                for values in captions.values()
                for start, end, text in values
            )
        )

    def test_gallery_paths(self):
        paths = package.screening()
        self.assertEqual(len(paths), len(set(paths)))
        self.assertIn(Path("output/stills/15-ducks.png"), paths)
        self.assertIn(Path("output/stills/16-slowcoin.png"), paths)
        self.assertNotIn(Path("output/audio/mix.wav"), paths)


class SandboxTests(TestCase):
    def setUp(self):
        self.cwd = Path.cwd()
        self.tmp = TemporaryDirectory()
        os.chdir(self.tmp.name)
        Path("output/audio").mkdir(parents=True)
        Path("scripts").mkdir()
        Path("review").mkdir()

    def tearDown(self):
        os.chdir(self.cwd)
        self.tmp.cleanup()

    def test_real_single_clip(self):
        # A small independent reel can exercise libx264, AAC, BT.709, decoding,
        # fast-start and PTS checks without borrowing material from a prior build.
        Path("ducks.blend").write_text("simulated")
        Path("scripts/render.py").write_text("marker")
        dest = film.folder("draft", "ducks")
        dest.mkdir(parents=True)
        t = np.arange(240000, dtype=np.float64) / 48000
        snd = 0.07 * np.sin(2 * np.pi * 440 * t)
        sf.write("output/audio/ducks.wav", np.column_stack([snd, -snd]), 48000, subtype="PCM_24")
        with patch.object(film, "specs", return_value=(72, "CYCLES", 6)):
            (dest / "source.json").write_text(json.dumps(film.config("draft", "ducks")))
            for k in range(1, 121):
                Image.new("RGB", (128, 72), (k, 140, 40)).save(film.shotfile("draft", "ducks", k))
            film.assemble("draft", ["ducks"], "test")
            record = verify_movie(Path("output/test.mp4"), 5, 72)
        self.assertTrue(record["fast_start"])
        self.assertEqual(record["frames"], 120)

    def test_prores_chapters_and_pcm(self):
        folder = Path("回读 a'b")
        folder.mkdir()
        sound = folder / "mix.wav"
        f = np.arange(48000) / 48000
        wave = 0.068 * np.column_stack([np.sin(2 * np.pi * 330 * f), np.cos(2 * np.pi * 660 * f)])
        sf.write(sound, wave, 48000, subtype="PCM_24")
        for i in range(24):
            rgb = np.full((72, 128, 3), (82, 107, 124), dtype=np.uint8)
            rgb[12:50, 2 + i : 27 + i, :] = (132, 84, 49)
            Image.fromarray(rgb).save(folder / f"{i + 1:04}.png")
        file = folder / "sample.mov"
        cues = [(0, 12, "01 提盖"), (12, 24, "02 夹起")]
        filters = mezzanine.profile + ",fade=t=in:s=0:n=9,fade=t=out:s=14:n=9"
        mezzanine.encode(file, folder, cues, sound, filters)
        result = mezzanine.verify_streams(file, cues, sound, (128, 72))
        self.assertEqual(result["samples_per_channel"], 48000)
        self.assertEqual(result["tc"], "00:00:00:00")
        self.assertEqual(result["chapter_language"], "zh-Hans")
        self.assertGreater(mezzanine.picture(file, folder, filters, 24)["y"]["min_db"], 40)
        with self.assertRaises(AssertionError):
            mezzanine.verify_streams(file, [(0, 12, "错位"), cues[1]], sound, (128, 72))
        sf.write(sound, -wave, 48000, subtype="PCM_24")
        with self.assertRaises(AssertionError):
            mezzanine.pcm_hash(file, sound, 24)

    def test_silent_slow_motion(self):
        Path("slowcoin.blend").write_text("simulated")
        Path("scripts/render.py").write_text("marker")
        dest = film.folder("draft", "slowcoin")
        dest.mkdir(parents=True)
        with patch.object(film, "specs", return_value=(72, "CYCLES", 6)):
            (dest / "source.json").write_text(json.dumps(film.config("draft", "slowcoin")))
            for k in range(1, 73):
                Image.new("RGB", (128, 72), (140, k, 40)).save(
                    film.shotfile("draft", "slowcoin", k)
                )
            film.assemble("draft", ["slowcoin"], "study")
            record = verify_movie(Path("output/study.mp4"), 3, 72, False)
        self.assertFalse(record["audio"])
        self.assertEqual(record["frames"], 72)
        self.assertIn([43, "接住"], album.moments["slowcoin"])
        self.assertEqual(album.moments["slowcoin"][1][0], 15)

    def test_native_print_recovery(self):
        Path("coin.blend").write_text("simulated")
        Path("scripts/render.py").write_text("marker")

        def fake(args, log):
            frame = int(args[-1])
            self.assertEqual(args[3:6], ["2160", "CYCLES", "96"])
            log.write_text(f"FRAME {frame} 0.3\n")
            Image.new("RGB", (3840, 2160), (145, 80, 40)).save(
                Path(args[2], f"frame_{frame:04}.png")
            )

        with patch.object(stills, "run", side_effect=fake) as job:
            stills.process(["coin"], True)
            stills.process(["coin"])
            self.assertEqual(job.call_count, 1)
            stills.photo("coin").write_text("incomplete")
            with self.assertRaises(ValueError):
                stills.process(["coin"])
            stills.process(["coin"], True)
            self.assertEqual(job.call_count, 2)
            Path("coin.blend").write_text("changed")
            with self.assertRaises(ValueError):
                stills.process(["coin"])

    def test_documents_in_archive(self):
        doc = Path("docs/入口.md")
        guide = Path("docs/重建.md")
        doc.parent.mkdir()
        guide.write_text("## 剪辑与还原\n")
        doc.write_text(
            "[本地](重建.md#剪辑与还原) · [目录](../scripts/) · [链接](https://example.org/)"
        )
        files = [doc, guide, Path("scripts/assemble.py")]
        self.assertEqual(package.check_links(files), 2)
        with self.assertRaises(AssertionError):
            package.check_links(files[:2])
        guide.write_text("## 剪辑工程\n")
        with self.assertRaises(AssertionError):
            package.check_links(files)

    def test_archive_is_self_checking(self):
        files = [Path("index.html"), Path("output/片名.txt"), Path("scripts/main.py")]
        for p in files:
            p.write_text(str(p))
        with patch.object(package, "paths_for", return_value=files):
            package.package("viewer")
        self.assertEqual(package.verify_archive(package.target("viewer")), 4)
        with package.ZipFile(package.target("viewer"), "a") as z:
            z.writestr("Qingming-3D/extra.txt", "unrecorded")
        with self.assertRaises(AssertionError):
            package.verify_archive(package.target("viewer"))


if __name__ == "__main__":
    main()
