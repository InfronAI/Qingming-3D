"""An unbroken seventy seconds, using only the repaired crossing negatives."""

from functools import lru_cache
from dataclasses import dataclass
from pathlib import Path
import json
from story import ROOT, FILM, RIVER, FPS, LAST, HEIGHT, WIDTH
from production import sha, demand, save

BRIDGE = ROOT / "scenes/Crossing.blend"
COMPLETE = ROOT / "review/negative.json"
PAUSE = ROOT / "work/pause-render"


def read(file):
    return json.loads(Path(file).read_text())


@lru_cache(None)
def stream_id(file):
    return sha(file)


@dataclass(frozen=True)
class Negative:
    slug: str

    @property
    def shot(self):
        return FILM[self.slug]

    @property
    def path(self):
        return self.shot.path

    @property
    def meta(self):
        return self.shot.ledger

    @property
    def can(self):
        return self.shot.can

    @property
    def note(self):
        return read(self.meta)

    def verify(self, deep=True):
        data = self.note
        shot = self.shot
        style = data["source"]
        demand(
            data["slug"] == self.slug
            and data["first"] == shot.origin
            and data["last"] == shot.origin + shot.count - 1
            and data["frames"] == shot.count,
            self.slug,
        )
        demand(
            style["fps"] == FPS and style["settings"][:2] == [WIDTH, HEIGHT], self.slug
        )
        demand(
            style["instantaneous"]
            and style["previous_frame_weight"] == style["shutter"] == 0,
            self.slug,
        )
        demand(
            style["spatial_samples"] == 64 and style["format"] == "ffv1/gbrp12le",
            self.slug,
        )
        demand(self.can.stat().st_size == data["bytes"], self.can)
        demand(style["file"] == self.path.name, self.path)
        demand(
            [r["frame"] for r in data["exposures"]]
            == list(range(shot.origin, shot.origin + shot.count)),
            self.slug,
        )
        demand(len(set(r["hash"] for r in data["exposures"])) == shot.count, self.slug)
        if deep:
            demand(
                style["scene_sha256"] == stream_id(self.path),
                f"{self.path.name} changed",
            )
            demand(data["sha256"] == stream_id(self.can), f"Damaged take {self.can}")
            if "streamed" in data:
                method = data["streamed"]
                demand(
                    method["script"] == "stream_roll.py"
                    and stream_id(ROOT / "src" / method["script"]) == method["sha256"],
                    "Stream encoder changed",
                )
            for name, digest in style["render_sha256"].items():
                where = ROOT / "src" / ("" if name.endswith(".py") else "metal") / name
                demand(stream_id(where) == digest, f"{where} changed")
        return data


def take(slug, base=False):
    if base:
        demand(slug in RIVER, slug)
    return Negative(slug)


def sequence(base=False):
    return [take(k, base) for k in (RIVER if base else FILM)]


def validate():
    records = {}
    for base in [True, False]:
        hashes = set()
        frames = 0
        for neg in sequence(base):
            data = neg.verify()
            entry = neg.slug
            records[entry] = dict(
                slug=neg.slug,
                take=str(neg.meta.relative_to(ROOT)),
                path=str(neg.path.relative_to(ROOT)),
                frames=data["frames"],
                source_sha=data["source"]["scene_sha256"],
                sha256=data["sha256"],
                pixels=data["decoded_sha256"],
            )
            for f in data["exposures"]:
                demand(f["hash"] not in hashes, "Repeated exposure " + entry)
                hashes.add(f["hash"])
                frames += 1
        demand(frames == (70 * FPS if base else LAST), frames)
    save(
        COMPLETE,
        dict(
            rate=FPS, feature=LAST, short=70 * FPS, distinct=len(hashes), takes=records
        ),
    )
    print(
        "Validated", len(records), "takes,", len(hashes), "unique exposures in feature"
    )
