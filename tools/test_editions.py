"""Contract tests. Every test runs inside a fresh, tiny film library."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class EditionsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.versions = self.root / "versions"
        for d in ("versions", ".tools", "tools"):
            (self.root / d).mkdir()
        shutil.copy2(ROOT / "project", self.root / "project")
        for name in ("editions.py", "foyer.html"):
            q = ROOT / "tools" / name
            if q.is_file():
                shutil.copy2(q, self.root / "tools" / name)
        self.call("new", "0.1", "--title", "第一卷", "--use")
        self.active = self.root / "current"
        self.p = self.versions / "0.1"

    def call(self, *args, success=True):
        run = subprocess.run(
            [str(self.root / "project"), *args],
            cwd=self.root,
            text=True,
            capture_output=True,
        )
        self.assertEqual(run.returncode == 0, success, run.stderr + run.stdout)
        return run.stdout + run.stderr

    def update(self, **kwargs):
        note = self.p / "version.json"
        m = json.loads(note.read_text())
        m.update(kwargs)
        note.write_text(json.dumps(m, ensure_ascii=False, indent=2) + "\n")

    def footage(self):
        (self.p / "index.html").write_text("第一卷")
        video = self.p / "output/play.mp4"
        video.write_bytes(b"tiny movie surrogate")
        disk = hashlib.sha256(video.read_bytes()).hexdigest()
        (self.p / "output/SHA256SUMS").write_text(disk + "  play.mp4\n")
        piece = self.p / "src/model.py"
        piece.write_text("# a willow\n")
        (self.p / "work/frame.png").write_bytes(b"frame")
        self.update(entry="index.html", movie="output/play.mp4")

    def test_fork_is_independent(self):
        self.footage()
        self.call("new", "0.2", "--from", "current", "--title", "续卷", "--use")
        p = self.versions / "0.2"
        self.assertEqual(os.readlink(self.active), "versions/0.2")
        self.assertEqual((p / ".tools").resolve(), self.root / ".tools")
        self.assertFalse((p / "work/frame.png").exists())
        self.assertFalse((p / "output/play.mp4").exists())
        note = json.loads((p / "version.json").read_text())
        self.assertEqual(note["parent"], "0.1")
        self.assertEqual(note["state"], "work")
        self.assertIsNone(note["movie"])
        copy = p / "src/model.py"
        self.assertEqual(copy.read_text(), "# a willow\n")
        copy.write_text("# peach\n")
        self.assertEqual((self.p / "src/model.py").read_text(), "# a willow\n")
        self.call("use", "0.1")
        self.assertEqual(self.active.resolve(), self.p)
        self.call("verify", "0.2")

    def test_archive_guards_and_tamper(self):
        self.footage()
        self.call("archive", "0.1", success=False)
        self.call("new", "1.0", "--title", "下篇", "--use")
        self.call("archive", "0.1")
        self.call("archive", "0.1", success=False)
        self.call("use", "0.1", success=False)
        self.assertEqual(self.active.resolve(), self.versions / "1.0")
        self.call("verify", "0.1", "--full")
        (self.p / "work/frame.png").unlink()
        self.call("verify", "0.1", "--full")
        self.call("new", "1.0.1", "--from", "0.1", "--title", "修补")
        (self.p / "src/model.py").write_text("unscheduled edit")
        self.assertIn("model.py", self.call("verify", "0.1", success=False))

    def test_invalid_version_and_path(self):
        for name in (
            "0.1",
            "current",
            "1",
            "-9",
            "../9.0",
            "01.2",
            "2.3.4.5",
            "3.0b",
            "",
        ):
            self.call("new", name, "--title", "重复", success=False)
        self.call("new", "1.1", "--title", " ", success=False)
        self.update(source=["../outside"])
        self.call("verify", success=False)
        self.assertFalse((self.root / "outside").exists())

    def test_external_links_do_not_get_copied(self):
        (self.p / "assets/parent").symlink_to(self.root / "project")
        self.call(
            "new", "0.2", "--title", "新作", "--from", "0.1", "--use", success=False
        )
        self.assertFalse((self.versions / "0.2").exists())
        self.assertEqual(self.active.resolve(), self.p)
        self.assertEqual([p.name for p in self.versions.iterdir()], ["0.1"])

    def test_movie_must_be_listed(self):
        self.footage()
        self.call("verify")
        x = self.p / "output/book.txt"
        x.write_bytes(b"other")
        (x.parent / "SHA256SUMS").write_text(
            hashlib.sha256(x.read_bytes()).hexdigest() + "  book.txt\n"
        )
        self.call("verify", success=False)
        self.footage()
        (x.parent / "play.mp4").write_bytes(b"truncated")
        self.call("verify", success=False)
        self.footage()
        (x.parent / "SHA256SUMS").write_text("0" * 64 + "  ../index.html\n")
        self.call("verify", success=False)

    def test_incomplete_archive_rejected(self):
        self.call("new", "0.10", "--title", "拾", "--use")
        self.call("new", "0.9", "--title", "玖")
        self.assertLess(self.call("list").index("0.10"), self.call("list").index("0.9"))
        self.call("archive", "0.1", success=False)
        self.assertFalse((self.root / "catalog/0.1.json").exists())
        self.assertEqual(
            json.loads((self.p / "version.json").read_text())["state"], "work"
        )

    def test_foyer(self):
        self.footage()
        self.update(title="桥 & <柳>")
        self.call("page")
        page = self.root / "index.html"
        self.assertIn("桥 &amp; &lt;柳&gt;", page.read_text())
        self.assertIn('href="versions/0.1/output/play.mp4"', page.read_text())
        self.call("new", "0.2", "--title", "新卷", "--use")
        links = page.read_text()
        self.assertLess(links.index("新卷"), links.index("桥 &amp;"))
        self.assertEqual(links.count("正片 MP4"), 1)
        self.call("archive", "0.1")
        self.assertIn("归档", page.read_text())

    def test_foyer_shows_both_cuts_and_preview_when_present(self):
        self.footage()
        self.update(title="第一卷 · 新篇")
        (self.p / "output/play-Story.mp4").write_bytes(b"story")
        (self.p / "review/One-Minute.mp4").write_bytes(b"excerpt")
        self.call("page")
        page = (self.root / "index.html").read_text()
        self.assertIn("<span>第一卷</span> <span>· 新篇</span>", page)
        self.assertIn('href="versions/0.1/output/play-Story.mp4">故事版 MP4', page)
        self.assertIn('href="versions/0.1/output/play.mp4">长卷版 MP4', page)
        self.assertIn('href="versions/0.1/review/One-Minute.mp4">一分钟预告', page)
        self.assertNotIn("正片 MP4", page)

    def test_skip_environment(self):
        self.footage()
        self.call("new", "0.2", "--title", "新卷", "--use")
        (self.p / ".venv").mkdir()
        f = self.p / ".venv" / "config"
        f.write_text("generated")
        self.call("archive", "0.1")
        f.unlink()
        self.call("verify", "0.1", "--full")

    def test_source_record(self):
        self.footage()
        provided = self.p / "src/model.py"
        journal = self.p / "review/SHA256SUMS"
        journal.write_text(
            hashlib.sha256(provided.read_bytes()).hexdigest() + "  src/model.py\n"
        )
        self.call("verify")
        provided.write_text("# changes")
        self.call("verify", success=False)


if __name__ == "__main__":
    unittest.main()
