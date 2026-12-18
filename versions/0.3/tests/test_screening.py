"""Release checks, timebase arithmetic and independent storyboard tests."""

import sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from screening import certify, RELEASE
from production import sha, ROOT, STILL
from story import FILM, NEW, ACTS, at, FPS, LAST, LENGTH, source_second, RIVER
from titles import lines
from projection import rows
from negatives import read


class ScreeningTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.files = [Path(temp.name) / f.name for f in RELEASE]
        for p in self.files:
            p.write_text(p.name)
        hashes = {p.name: sha(p) for p in self.files}
        self.meta = dict(
            frames=7200,
            seconds=300,
            rate=24,
            shots=61,
            new=45,
            chapters=[list(a) for a in ACTS],
            movies=hashes,
            captioned=self.files[0].name,
            screening=self.files[1].name,
            master=self.files[2].name,
        )
        self.qa = dict(
            feature="checked",
            comparison=dict(frames=range(7200), shots=range(61)),
            files={
                p.name: dict(sha256=sha(p), frames=7200, synchronous_cuts=61)
                for p in self.files
            },
        )

    def verify(self):
        return certify(self.meta, self.qa, "checked", self.files)

    def test_screening_uses_the_unsubtitled_print(self):
        self.assertEqual(self.verify(), self.files[1])

    def test_missing_print(self):
        self.files[0].rename(self.files[0].with_name("partial.mp4"))
        with self.assertRaises(OSError):
            self.verify()

    def test_changed_picture_master(self):
        self.files[2].write_bytes(b"cut")
        with self.assertRaises(ValueError):
            self.verify()

    def test_changed_timeline(self):
        self.meta["frames"] -= 1
        with self.assertRaises(ValueError):
            self.verify()

    def test_short_review(self):
        self.qa["comparison"]["frames"] = range(7199)
        with self.assertRaises(ValueError):
            self.verify()

    def test_changed_proof_or_score(self):
        self.qa["feature"] = "yesterday"
        with self.assertRaises(ValueError):
            self.verify()

    def test_swapped_versions(self):
        self.meta["screening"] = self.files[0].name
        with self.assertRaises(ValueError):
            self.verify()


class TimelineTest(unittest.TestCase):
    def test_duration(self):
        self.assertEqual([a[2] for a in ACTS], [0, 50, 95, 137, 219, 262])
        self.assertEqual(
            [len(FILM), len(NEW), LAST, LENGTH, FPS], [61, 45, 7200, 300, 24]
        )
        self.assertEqual(sum(FILM[k].seconds for k in NEW), 230)
        self.assertEqual(sum(s.seconds for s in FILM.values() if s.bridge), 70)
        self.assertEqual(
            [i for s in FILM.values() for i in range(s.first, s.last + 1)],
            list(range(1, 7201)),
        )

    def test_seam(self):
        self.assertEqual(source_second(12.375), 149.375)
        self.assertEqual(1 + round(source_second(12.375) * FPS), 3586)
        for key, (lo, hi) in RIVER.items():
            s = FILM[key]
            for f in range(lo, hi + 1):
                t = source_second((f - 1) / FPS)
                self.assertEqual(at(t).slug, s.slug)
                self.assertEqual(round(t * FPS) + 1, s.first + f - lo)

    def test_cards(self):
        for card, shot in zip(rows(), FILM.values(), strict=True):
            self.assertTrue(shot.first <= card["frame"] <= shot.last)
            self.assertEqual(card["chapter"], shot.chapter)
            self.assertTrue((ROOT / card["src"]).is_file())
            if shot.bridge:
                self.assertTrue(card["refs"])
                self.assertEqual(card["sourceStart"] * FPS + 1, shot.origin)
                self.assertEqual(
                    card["frame"] - shot.first + shot.origin, STILL[shot.slug]
                )

    def test_cues(self):
        text = lines()
        self.assertEqual(len(text), 23)
        for cue in text:
            self.assertEqual(at(cue.a / FPS), at((cue.b - 1) / FPS))
            self.assertTrue(0 < cue.a < cue.b < LAST)

    def test_subframe_to_story_clock(self):
        shot = FILM["hull"]
        self.assertEqual((shot.first, shot.origin), (3529, 241))
        mapped = [
            (shot.first + i // 4, shot.origin + i // 4, i % 4)
            for i in range(shot.count * 4)
        ]
        self.assertEqual(mapped[228], (3586, 298, 0))
        self.assertEqual(mapped[-1], (3624, 336, 3))
        for i, (feature, short, sub) in enumerate(mapped):
            t = (short - 1 + sub * 0.25) / FPS
            self.assertAlmostEqual(
                source_second(t), (feature - 1 + sub * 0.25) / FPS, places=6
            )

    def test_camera_corridor(self):
        views = read(ROOT / "review/sightlines.json")
        self.assertEqual(views["rays_per_exposure"], 5)
        self.assertEqual((views["feature"], views["short"]), (LAST, 1680))
        self.assertEqual(views["three_or_more_hits"], 0)
        for scope, shots in [("feature_shots", FILM), ("short_shots", RIVER)]:
            self.assertEqual(set(views[scope]), set(shots))
            for key in shots:
                s = views[scope][key]
                self.assertEqual(s["points"], 5 * FILM[key].count)
                self.assertFalse(s["flagged"])
        self.assertEqual(views["feature_shots"]["carry"]["touches"], 0)

    def test_captions_for_quiet_viewing(self):
        from access import accessible

        block = accessible()
        self.assertEqual(len(block), 54)
        self.assertEqual(sum("〔" in cue[2] for cue in block), 36)
        for t, label in (
            (12.8, "敲木轮"),
            (17.2, "船舷"),
            (198.5, "木轮"),
            (257.4, "船舷"),
            (263.1, "岸边"),
        ):
            playing = [s for a, b, s in block if a <= t * FPS < b]
            self.assertEqual(len(playing), 1)
            self.assertIn(label, playing[0])

    def test_signal(self):
        timing = read(ROOT / "review/knocks.json")
        self.assertLess(timing["max_abs_offset_ms"], 1000 / FPS / 2)
        self.assertGreater(timing["minimum_contrast_db"], 0)
        self.assertEqual([r["beat"] for r in timing["beats"]], [1, 2, 3] * 8)
        self.assertEqual(
            timing["source"], read(ROOT / "review/score.json")["mix_sha256"]
        )
        for r in timing["beats"]:
            self.assertEqual(at(r["time"]).slug, r["shot"])

    def test_costume(self):
        audit = read(ROOT / "review/wardrobe.json")
        self.assertEqual(set(audit["shots"]), set(NEW))
        self.assertGreater(audit["minimum_ratio"], 0.95)
        checked = [r for take in audit["shots"].values() for r in take]
        self.assertEqual(audit["sleeves"], len(checked))
        self.assertEqual(
            audit["exposures_between_keys"], sum(r["inbetweens"] for r in checked)
        )
        for name in ("brush", "reveal", "tails", "fall", "spot", "rescue"):
            self.assertTrue(audit["shots"][name])
            self.assertTrue(
                all(r["minimum_ratio"] > 0.98 for r in audit["shots"][name])
            )

    def test_stable_oars(self):
        data = read(ROOT / "review/sweeps-after.json")
        self.assertEqual([x["frames"] for x in data], [1680] * 4)
        self.assertFalse(any(x["tip_over_5cm"] for x in data))
        self.assertTrue(
            all(x["keys"] == "QUATERNION" and x["max_turn_rad"] < 0.123 for x in data)
        )


if __name__ == "__main__":
    unittest.main()
