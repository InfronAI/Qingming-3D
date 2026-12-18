"""Run against the checked-in voices and script. No film renderer required."""

from pathlib import Path
from collections import defaultdict
import sys, unittest
import math
import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from production import ROOT, sha
from ensemble import FILM, BOAT, CHANGED, BANK, LANES
from exchanges import plan
from libretto import LINES
from media5 import SEQUENCE
from subtext import cues, chapters, stamp, render
from company import selection, by_set
from shot_register import cuts, tc
from speech_motion import Beat, clock
from story import FPS, LAST


class DialogueTest(unittest.TestCase):
    def test_cast_stays_in_character(self):
        voices = defaultdict(set)
        for line in LINES:
            voices[line.actor].add((line.who, line.voice, line.pitch))
            self.assertLessEqual(abs(line.pan), 1)
        self.assertEqual(len(voices), 34)
        self.assertTrue(all(len(s) == 1 for s in voices.values()))
        self.assertEqual(len({line.voice for line in LINES}), 6)

    def test_archived_raw_and_selected(self):
        for line in LINES:
            r = clock(line)
            path = ROOT / "assets/actors" / (line.key + ".wav")
            (raw,) = (path.parent / "takes").glob(line.key + "-*.wav")
            info = sf.info(path)
            self.assertEqual(
                (info.samplerate, info.channels, info.subtype, info.frames),
                (48000, 1, "PCM_24", r["samples"]),
            )
            self.assertEqual(sha(path), r["recording"])
            self.assertEqual(sha(raw), r["source"]["hash"])
            self.assertEqual(r["source"]["params"]["voice"], line.voice)
            self.assertEqual(r["source"]["params"]["text"], line.text)

    def test_each_line_opens_and_relaxes(self):
        for line in LINES:
            beat = Beat(line)
            self.assertEqual(beat.pose(beat.at - 0.25), (0,) * 5)
            self.assertEqual(beat.pose(beat.end + 0.25), (0,) * 5)
            samples = np.array(
                [beat.pose(k / FPS) for k in range(math.floor(beat.at * FPS), math.ceil(beat.end * FPS))]
            )
            self.assertTrue(np.isfinite(samples).all(), line.key)
            self.assertGreater(samples[:, 0].max(), 0.125, line.key)
            self.assertGreater(np.ptp(samples[:, 0]), 0.095, line.key)
            self.assertGreater(len(beat.controls), 0)

    def test_sample_and_caption_clocks(self):
        rows = cues()
        self.assertEqual(len({r["id"] for r in rows}), 47)
        self.assertEqual([r["id"] for r in rows], [line.key for line in LINES])
        self.assertEqual(stamp(7200), "00:05:00.000")
        self.assertEqual(stamp(2881, ","), "00:02:00,042")
        for first, next_row in zip(rows, rows[1:]):
            self.assertLess(first["out"], next_row["in"])
            self.assertLess(first["end"], next_row["start"])
        for row in rows:
            self.assertLess(abs(row["in"] / FPS - row["start"]), 0.05)
            self.assertTrue(row["in"] <= row["at"] * 24 <= row["out"])
            self.assertTrue(row["who"].endswith(row["zh"]))
            self.assertIn(row["role"], row["who"])
        for key in ["zh", "who", "en"]:
            self.assertEqual(render(rows, key).count("-->"), 47)
            self.assertTrue(render(rows, key, True).startswith("WEBVTT\n\n1\n"))

    def test_chapter_sample_ranges(self):
        acts = chapters()
        self.assertEqual([item["start"] for item in acts], [0, 1248, 2640, 4320, 5280, 6192])
        self.assertEqual(sum(s["end"] - s["start"] for s in acts), LAST)
        self.assertEqual([sum(r["chapter"] == i for r in cues()) for i in range(1, 7)], [6, 11, 11, 4, 5, 10])

    def test_offline_auditions_include_answers(self):
        all_groups = plan()
        self.assertEqual(len(all_groups), 18)
        self.assertEqual([key for x in all_groups for key in x["members"]], [line.key for line in LINES])
        lookup = {line.key: line for line in LINES}
        for g in all_groups:
            line_ids = g["members"]
            if len(line_ids) > 1:
                self.assertGreater(len({lookup[key].actor for key in line_ids}), 1, g["name"])
            self.assertGreater(g["entries"][0][1], 0.1)
            self.assertGreater(g["seconds"] - g["entries"][-1][2], 0.39)
        self.assertEqual(all_groups[7]["members"], ["mast", "rope", "here", "catch"])
        self.assertEqual(all_groups[15]["members"], ["order", "serve", "enough", "enjoy"])

    def test_pictures_and_oars(self):
        self.assertEqual(selection(["lanes", "bridge", "banks"]), CHANGED)
        self.assertEqual(len(by_set([])), 19)
        self.assertEqual(len(CHANGED), 24)
        self.assertEqual(sum(FILM[name].count for name in CHANGED), 3024)
        self.assertNotIn("hull", CHANGED)
        self.assertEqual((FILM["hull"].first, FILM["hull"].last), (2881, 2976))
        self.assertTrue(set(BOAT).isdisjoint(BANK + LANES))
        with self.assertRaises(ValueError):
            selection(["not-a-shot"])

    def test_two_edit_lists_agree(self):
        broad, tight = cuts(False), cuts()
        self.assertEqual(len(broad), 54)
        self.assertEqual(len(tight), 85)
        self.assertLessEqual({r[1] for r in broad}, {r[1] for r in tight})
        for seq in (broad, tight):
            self.assertEqual(seq[0][1], 0)
            self.assertEqual(tc(seq[-1][2]), "00:05:00:00")
            for x, y in zip(seq, seq[1:]):
                self.assertEqual(x[2], y[1])

    def test_preview_complete_sentences(self):
        self.assertEqual(sum(n for _, n in SEQUENCE), 1080)
        rows = cues()
        for a, n in SEQUENCE:
            self.assertTrue(0 <= a < a + n <= LAST)
            for row in rows:
                if a <= row["at"] * 24 < a + n:
                    self.assertGreaterEqual(row["start"] + 0.08, a / 24, row["id"])
                    self.assertLess(row["end"], (a + n) / 24, row["id"])


if __name__ == "__main__":
    unittest.main()
