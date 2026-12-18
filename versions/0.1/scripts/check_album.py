"""Validate every local navigation target and the subtitle time base without a server."""

from html.parser import HTMLParser
import json
from pathlib import Path
import sys

from PIL import Image

import album
from film import checksum


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths = set()
        self.data = []
        self.reading = False
        self.shots = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "script" and a.get("id") == "data":
            self.reading = True
        for kind in ("src", "href", "poster"):
            if kind in a and not a[kind].startswith("#"):
                self.paths.add(a[kind])
        if "data-shot" in a:
            self.shots.append(a["data-shot"])

    def handle_endtag(self, tag):
        if tag == "script":
            self.reading = False

    def handle_data(self, text):
        if self.reading:
            self.data.append(text)


def check(folder, proof=False):
    root = Path(folder).resolve()
    index = root / "index.html"
    parser = Links()
    parser.feed(index.read_text(encoding="utf-8"))
    parser.close()
    data = json.loads("".join(parser.data))
    assert data == album.data()
    assert parser.shots == list(album.count)
    paths = parser.paths | set(data["movies"].values())
    for p in album.details():
        paths.add(p.as_posix())
        with Image.open(root / p) as img:
            assert img.size == ((768, 1152) if p.stem == "plan" else (448, 252))
            img.verify()
    for q in data["chapters"]:
        paths.update((q["thumb"], q["file"]))
        for name, size in (("thumb", (720, 405)), ("file", (3840, 2160))):
            if proof and name == "file":
                continue
            with Image.open(root / q[name]) as img:
                assert img.size == size and img.mode == "RGB"
                img.verify()
    with Image.open(root / "output/gallery/cover.jpg") as img:
        assert img.size == (1920, 1080)
        img.verify()
    for s, cues in data["captions"].items():
        file = (root / data["movies"][s]).with_suffix(".zh-Hans.vtt")
        assert file.read_text() == album.webvtt(cues)
    for name in paths:
        p = root / name
        assert not Path(name).is_absolute() and "://" not in name
        assert p.is_file() and p.stat().st_size > 0, name
        assert proof or p.resolve().is_relative_to(root)
    report = dict(
        index_sha256=checksum(index),
        links=len(paths),
        stills=len(data["chapters"]),
        movies=len(data["movies"]),
        scenes=len(parser.shots),
        bookmarks=sum(len(q["moments"]) for q in data["chapters"]),
        captions={k: len(rows) for k, rows in data["captions"].items()},
    )
    print("Offline album", report)
    return report


if __name__ == "__main__":
    proof = "--proof" in sys.argv
    report = check("review/detail/player-lab" if proof else ".", proof)
    if not proof:
        Path("review/album.json").write_text(json.dumps(report, indent=2))
