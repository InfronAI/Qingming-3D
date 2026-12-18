"""Repeat the original shaft and blade motion-window check on every print
of the 96-frame passage, against the same graded native exposure."""

import sys, json
import numpy as np
import cv2
from oar_pixels import luma, inspect
from printing import grade, raw_images
from ensemble import REVIEW, WORK, PARENT, FILM, HEIGHT, WIDTH, demand, sha
from media5 import WEB, MASTER, PHONE, BOOK, BRIDGE
from production import save

SRC = PARENT / "review"
PAPERS = {r[66:]: r[:64] for r in (SRC / "SHA256SUMS").read_text().splitlines()}


def get(name):
    path = SRC / name
    demand(sha(path) == PAPERS["review/" + name], path)
    return json.loads(path.read_text())


class Exposure:
    slug = "hull"
    shot = FILM[slug]
    can = PARENT / "work/negative/hull.mkv"

    def verify(self):
        item = get("takes/hull.json")
        demand(
            item["slug"] == self.slug
            and item["frames"] == self.shot.count
            and item["sha256"] == sha(self.can),
            "V4 oar reference",
        )
        return item


def check(trial=False):
    cv2.setNumThreads(2)
    cv2.ocl.setUseOpenCL(False)
    inp = Exposure()
    record = inp.verify()
    window = get("oar-windows.json")
    demand(record["source"]["scene_sha256"] == window["source"], "Oar windows reference changed")
    windows = window["frames"][::4]
    demand([p["frame"] for p in windows] == list(range(241, 337)), len(windows))
    plates = np.empty((96, HEIGHT, WIDTH), "uint8")
    for i, planes in raw_images(inp):
        plates[i] = luma(grade(planes))
    print("Read all", len(plates), "original exposures", flush=True)
    clips = [WEB, MASTER, BRIDGE, PHONE, BOOK] if not trial else [WORK / "lab/try.mp4", BRIDGE]
    files = {p.name: inspect(p, plates, windows, 10 if p == BRIDGE else 120) for p in clips}
    doc = dict(
        first=2881,
        last=2976,
        source=record["sha256"],
        clock=24,
        positions=sha(SRC / "oar-windows.json"),
        files=files,
    )
    save((WORK / "lab" if trial else REVIEW) / "oar-pixels.json", doc)
    return doc


if __name__ == "__main__":
    check("--trial" in sys.argv)
