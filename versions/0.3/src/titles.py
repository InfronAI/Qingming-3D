"""Story titles and removable captions for the two 300-second viewing copies."""

from dataclasses import dataclass
from pathlib import Path
import json
import cv2
import numpy as np

from story import ROOT, FILM, LAST, WIDTH, HEIGHT, FPS, at
from production import publish, sha, save, demand, token
from lettering import rect, text, jobs, FONT, PROGRAM

DIR = ROOT / "work/typeset"
STORY = ROOT / "assets/paper-swallow.json"
TEXT = ROOT / "output/captions"
LANGS = ("zh-Hans", "en")
OPENING = "纸燕过虹桥"
BASENAME = "Paper-Swallow"


def tc(f):
    s, frames = divmod(int(f), FPS)
    m, s = divmod(s, 60)
    h, m = divmod(m, 60)
    return f"{h:02d}:{m:02d}:{s:02d}:{frames:02d}"


def cue_time(f, sep):
    s, ms = divmod(round(f * 1000 / FPS), 1000)
    m, s = divmod(s, 60)
    h, m = divmod(m, 60)
    return f"{h:02d}:{m:02d}:{s:02d}{sep}{ms:03}"


@dataclass(frozen=True)
class Line:
    i: int
    a: int
    b: int
    zh: str
    en: str

    def words(self, lang):
        return self.zh if lang == LANGS[0] else self.en

    @property
    def path(self):
        return DIR / f"caption-{self.i:02d}.png"


def lines():
    cues = []
    prev = 0
    for i, (ts, te, p, q) in enumerate(json.loads(STORY.read_bytes()), 1):
        a, b = round(ts * FPS), round(te * FPS)
        demand(a > prev + 2 and b > a + 42 and b <= LAST and 0 < len(p) <= 25 and q, p)
        demand(at(a / FPS).slug == at((b - 1) / FPS).slug, "Crosses cut " + p)
        demand(len(p) * FPS / (b - a) < 7.0 and len(q) * FPS / (b - a) < 18, p)
        prev = b
        cues.append(Line(i, a, b, p, q))
    return cues


def captions():
    features = lines()
    files = {}
    for language in LANGS:
        for ext in ("srt", "vtt"):
            sep = "," if ext == "srt" else "."
            rows = ["WEBVTT", ""] if ext == "vtt" else []
            for cue in features:
                rows += [
                    str(cue.i),
                    cue_time(cue.a, sep) + " --> " + cue_time(cue.b, sep),
                    cue.words(language),
                    "",
                ]
            path = TEXT / f"{BASENAME}.{language}.{ext}"
            publish(path, "\n".join(rows) + "\n")
            files[path.name] = sha(path)
    return files


def title_layers(style=0):
    # Dappled river until frame 56, then an empty patch of sky above the
    # birds. Word and seal share the same baseline throughout the tilt up.
    ink = "192f31"
    seal = "ab3826"
    gloss = "fff6d9"
    size = 144 if style == 0 else 158
    pitch = size + 29
    cx = WIDTH / 2 - 31
    baseline = 232 if style == 0 else 263
    result = []
    for i, word in enumerate(OPENING):
        x = round(cx + (i - 2) * pitch)
        result.append(
            (f"head-{i}", [text(word, x, baseline, size, ink, language="zh-Hans")])
        )
    x = round(cx + pitch * 2 + size / 2 + 20)
    y = baseline - 96
    stamp = [
        rect(x, y, 57, 106, seal, 6),
        rect(x + 3, y + 3, 51, 100, gloss, 4),
        rect(x + 5, y + 5, 47, 96, seal, 3),
    ]
    for i, glyph in enumerate("汴河"):
        stamp.append(text(glyph, x + 28.5, y + 43 + i * 45, 40, gloss))
    result.append(("stamp", stamp))
    if not style:
        result.append(
            (
                "latin",
                [
                    text(
                        "PAPER SWALLOW",
                        WIDTH / 2 + 6,
                        321,
                        33,
                        ink,
                        face="Baskerville",
                        tracking=10,
                    )
                ],
            )
        )
    return result


def voice(zh, style=0):
    size = 54
    shadow = [0, 3, 6, "0c1618ff"]
    # A second silhouette puts a fine dark contour on bright water.
    options = dict(tracking=2.2, maxWidth=1772, language="zh-Hans")
    if style == 1:
        options["face"] = "PingFangSC-Medium"
    x, y = WIDTH / 2, 97
    return [
        text(
            zh,
            x,
            y,
            size,
            "172125",
            outline="172125ef",
            stroke=-8.13,
            shadow=shadow,
            **options,
        ),
        text(zh, x, y, size, "fff9eb", **options),
    ]


def typeset(story=True, style=0):
    plates = [
        (DIR / (key + ".png"), WIDTH, 364, layers)
        for key, layers in title_layers(style)
    ]
    if story:
        for cue in lines():
            plates.append((cue.path, WIDTH, 164, voice(cue.zh, style)))
    jobs(plates)
    return {p.name: sha(p) for p, w, h, s in plates}


def smooth(x):
    q = max(0.0, min(1.0, x))
    return q * q * (3.0 - 2.0 * q)


class Ink:
    """A printed element. Colour and opacity are functions of the current
    timecode only. The camera image is never sampled from a different time.
    """

    def __init__(self, file, y, a, b, rise=7, fall=7):
        plate = cv2.imread(str(file), cv2.IMREAD_UNCHANGED)
        demand(plate is not None and plate.shape[-1] == 4, file)
        alpha = plate[:, :, 3]
        x, j, w, h = cv2.boundingRect(alpha)
        demand(
            w > 8
            and h > 12
            and x > 2
            and j > 2
            and j + h < plate.shape[0] - 2
            and x + w < WIDTH - 2,
            (file, x, j, w, h),
        )
        self.region = np.s_[y + j : y + j + h, x : x + w]
        self.color = plate[j : j + h, x : x + w, :3].astype("f") * 257
        self.alpha = alpha[j : j + h, x : x + w, None].astype("f") * (1 / 255.0)
        self.a = a
        self.b = b
        self.rise = rise
        self.fall = fall

    def paint(self, frame, picture):
        u = min(
            smooth((frame - self.a + 1) / self.rise),
            smooth((self.b - frame) / self.fall),
        )
        area = picture[self.region]
        area[:] = (
            np.rint(area + (self.color - area) * (self.alpha * u))
            .clip(0, 65535)
            .astype("<u2")
        )


class Printing:
    def __init__(self, story=True, style=0):
        self.cache = typeset(story, style)
        self.frames = {}

        def add(p):
            for f in range(p.a, p.b):
                self.frames.setdefault(f, []).append(p)

        for i, (tag, layers) in enumerate(title_layers(style)):
            f = 55 + i * 2 if i < 5 else (71 if tag == "stamp" else 67)
            add(Ink(DIR / (tag + ".png"), 0, f, 141, 10 if tag == "stamp" else 14, 12))
        if story:
            for cue in lines():
                add(Ink(cue.path, 874, cue.a, cue.b, 4, 4))
        self.key = dict(
            layout=sha(Path(__file__)),
            typography=self.cache,
            language="zh-Hans" if story else None,
        )

    def __call__(self, frame, picture):
        for p in self.frames.get(frame, ()):
            p.paint(frame, picture)


if __name__ == "__main__":
    captions()
    x = Printing()
    print(len(lines()), "captions and", len(x.cache), "plates")
