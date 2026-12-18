"""Timeline, source and release checks. No renderer, UI or media files required."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from screening import certify, RELEASE
from small_print import DEST
from production import sha, ROOT
from story import (
    FILM,
    NEW,
    ACTS,
    OFFSET,
    at,
    FPS,
    LAST,
    LENGTH,
    source_second,
    RIVER,
    VIEW,
)
from assembly import same_bridge, tc, cue_time, cues
from scrollbook import window, DIM, EDGE
from contact_prints import PANEL, PICKS, frame, pair_lines
from margins import MARGINS
from folio import text_shots


class ScreeningTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.files = [Path(temp.name) / f.name for f in (*RELEASE, DEST)]
        for p in self.files:
            p.write_text(p.name)
        web, master, share = self.files
        clip = lambda p: dict(sha256=sha(p), frames=7200, synchronous_cuts=54)
        bridge = dict(
            first=2641, last=4320, frames=1680, shots=16, identical_graded_inputs=True
        )
        self.meta = dict(
            frames=7200,
            seconds=300,
            rate=24,
            shots=54,
            new=38,
            chapters=[list(a) for a in ACTS],
            movies={p.name: sha(p) for p in (web, master)},
            screening=web.name,
            master=master.name,
            bridge=bridge.copy(),
        )
        self.qa = dict(
            bridge=bridge.copy(),
            clips={p.name: clip(p) for p in (web, master)},
            picture=dict(
                frames=7200, distinct=[7200, 7200], shots=[{"slug": s} for s in FILM]
            ),
        )
        self.transfer = dict(
            file=clip(share), source=sha(web), comparison=dict(frames=7200)
        )

    def verify(self):
        return certify(self.meta, self.qa, self.transfer, self.files)

    def test_checked_files(self):
        self.assertEqual(self.verify(), self.files[0])

    def test_missing_movie(self):
        self.files[0].unlink()
        with self.assertRaises(OSError):
            self.verify()

    def test_replaced_master(self):
        self.files[1].write_text("new master")
        with self.assertRaises(ValueError):
            self.verify()

    def test_share_wrong_cut(self):
        self.transfer["source"] = "earlier version"
        with self.assertRaises(ValueError):
            self.verify()

    def test_wrong_version(self):
        self.meta.update(shots=61, new=45)
        with self.assertRaises(ValueError):
            self.verify()

    def test_missing_footage(self):
        self.qa["picture"]["distinct"][0] -= 1
        with self.assertRaises(ValueError):
            self.verify()

    def test_time_shift(self):
        self.meta["bridge"]["first"] += 1
        with self.assertRaises(ValueError):
            self.verify()


class TimelineTest(unittest.TestCase):
    def test_chapters(self):
        self.assertEqual(
            [a for a, _, _ in ACTS],
            ["郊野行旅", "汴河舟楫", "虹桥一霎", "桥市沿街", "城门内外", "汴京市井"],
        )
        self.assertEqual([a[2] for a in ACTS], [0, 52, 110, 180, 220, 258])
        self.assertEqual(
            [len(FILM), len(NEW), LAST, LENGTH, FPS], [54, 38, 7200, 300, 24]
        )
        self.assertEqual(sum(FILM[k].seconds for k in NEW), 230)
        self.assertEqual([s.slug for s in FILM.values() if s.bridge], list(RIVER))
        self.assertEqual(
            [i for s in FILM.values() for i in range(s.first, s.last + 1)],
            list(range(1, 7201)),
        )
        self.assertEqual(
            [at(x).slug for _, _, x in ACTS],
            ["brook", "inlet", "reach", "landing", "crossroad", "wine"],
        )
        self.assertEqual(tc(LAST), "00:05:00:00")
        self.assertEqual(cue_time(2937), "00:02:02.375")

    def test_original_seconds_and_frames(self):
        self.assertEqual(OFFSET, 110)
        self.assertEqual((FILM["hull"].first, FILM["hull"].last), (2881, 2976))
        self.assertEqual((FILM["reach"].first, FILM["part"].last), (2641, 4320))
        self.assertEqual([s for s in FILM][18:34], list(RIVER))
        for slug, (a, z) in RIVER.items():
            s = FILM[slug]
            self.assertEqual((s.first, s.last), (a + 2640, z + 2640))
            for i in range(a, z + 1):
                t = source_second((i - 1) / FPS)
                self.assertAlmostEqual(t, (i - 1) / FPS + 110)
                self.assertEqual(at(t), s)
        self.assertEqual(source_second(12.375), 122.375)

    def test_no_substituted_angle(self):
        long = {
            "cuts": [
                dict(slug=k, head=s.first, tail=s.last, grade_sha256=k)
                for k, s in FILM.items()
            ]
        }
        short = {
            "cuts": [
                dict(slug=k, head=a, tail=b, grade_sha256=k)
                for k, (a, b) in RIVER.items()
            ]
        }
        self.assertTrue(same_bridge(long, short)["identical_graded_inputs"])
        long["cuts"][20]["grade_sha256"] = "alternative"
        with self.assertRaises(ValueError):
            same_bridge(long, short)

    def test_motifs(self):
        self.assertGreater(VIEW["brook"][0], VIEW["scroll"][0])
        self.assertGreater(VIEW["scroll"][0], VIEW["avenue"][0])
        self.assertEqual(len(PANEL), 18)
        self.assertEqual(
            [FILM[k].chapter for k in PANEL], [i for i in range(1, 7) for _ in range(3)]
        )
        self.assertEqual([r["slug"] for r in text_shots()], list(FILM))
        for k, shot in FILM.items():
            l, t, w, h = window(k)
            self.assertEqual(w, 2 * h)
            self.assertTrue(
                EDGE[0] <= l and l + w <= EDGE[1] and 0 <= t and t + h <= DIM[1]
            )
            self.assertTrue(l <= VIEW[k][0] <= l + w and t <= VIEW[k][1] <= t + h)
            self.assertTrue(shot.first <= frame(k) <= shot.last)
            self.assertEqual(shot.first + PICKS[k] - 1, frame(k))
            for line in MARGINS[k][:2]:
                self.assertTrue(line)
                self.assertEqual("".join(pair_lines(line)), line)

    def test_captions(self):
        streams = cues()
        self.assertEqual(list(map(len, streams.values())), [54, 54, 54, 6])
        for lang, rows in streams.items():
            for a, z, line in rows:
                self.assertTrue(0 <= a < z <= LAST)
                self.assertTrue(line.strip())
                if lang != "chapters":
                    self.assertEqual(at(a / FPS), at((z - 1) / FPS))
        for key in ("zh-Hans", "en", "zh-Hans.cc"):
            self.assertEqual(
                [(a, z) for a, z, _ in streams[key]],
                [(a, z) for a, z, _ in streams["zh-Hans"]],
            )
        self.assertIn("木橹", streams["zh-Hans"][20][2])
        # The short is kept independently with the exact same shot order.
        source = json.loads((ROOT / "edit.json").read_text())
        self.assertEqual(
            source,
            [[s.slug, s.seconds, s.title, s.note] for s in FILM.values() if s.bridge],
        )


if __name__ == "__main__":
    unittest.main()
