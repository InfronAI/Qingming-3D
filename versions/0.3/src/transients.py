"""Find possible one-frame pops at shot interiors for visual review.

These are inspection leads rather than a pass/fail threshold. In particular
a hand, a passing wing or the leading edge of a pole can occlude and reveal
the same small area of the background in three successive frames.
"""

import sys
import cv2
import numpy as np
from production import WORK, ROOT, REVIEW, save, demand, sha
from story import FILM, NEW, RIVER
import deliver as lab

cv2.setNumThreads(1)


def diff(a, b, c):
    # Find simultaneous out-and-back changes in smooth spatial detail.
    # The three images are neighbours from the same shot.
    outside = cv2.absdiff(a, c)
    common = cv2.min(cv2.absdiff(a, b), cv2.absdiff(b, c))
    spike = cv2.subtract(common, outside)
    smooth = cv2.blur(spike, (17, 17))
    _, peak, _, hot = cv2.minMaxLoc(smooth)
    size = int(cv2.countNonZero(cv2.compare(spike, 52, cv2.CMP_GT)))
    return [round(float(np.mean(spike)), 4), size, round(peak, 3), list(hot)]


class Scan:
    def __init__(self):
        self.prior = []
        self.values = {}
        self.name = None

    def see(self, slug, n, lum):
        if self.name != slug:
            self.prior = []
            self.name = slug
            self.values[slug] = []
        if self.prior:
            delta = cv2.norm(lum, self.prior[-1], cv2.NORM_L1) / lum.size
            demand(delta > 0, (slug, n))
            if len(self.prior) > 1:
                cells = diff(*self.prior, lum)
                self.values[slug].append([n - 1, *cells, round(delta, 4)])
        self.prior = [*self.prior[-1:], lum]

    def describe(self):
        clips = []
        for slug, rows in self.values.items():
            demand(len(rows) == FILM[slug].count - 2, slug)
            worst = []
            for at in (1, 2, 3, 5):
                values = np.array([r[at] for r in rows], np.float32)
                scores = []
                for i, x in enumerate(values):
                    nb = values[max(0, i - 6) : i + 7]
                    m = float(np.median(nb))
                    ratio = (float(x) + [0, 0.3, 85, 20, 2.0, 2.0][at]) / (
                        m + [0, 0.3, 85, 20, 2.0, 2.0][at]
                    )
                    scores.append(ratio)
                k = int(np.argmax(scores))
                worst.append(
                    dict(
                        frame=rows[k][0],
                        ratio=round(scores[k], 4),
                        value=float(values[k]),
                        location=rows[k][4],
                        absolute_max_frame=rows[int(np.argmax(values))][0],
                    )
                )
            clips.append(
                dict(
                    slug=slug,
                    area_mean=worst[0],
                    area_px=worst[1],
                    local=worst[2],
                    movement=worst[3],
                )
            )
        return clips


def screen(movie, ids, short=False):
    sequence = [FILM[k] for k in ids]
    points = {}
    for s in sequence:
        point = s.origin if short else s.first
        points.update({k: s.slug for k in range(point, point + s.count)})
    track = Scan()
    images = lab.movie_frames(movie, 540, 270)
    for n, rgb in enumerate(images, 1):
        track.see(points[n], n, cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY))
    demand(n == len(points), movie)
    clips = track.describe()
    dest = (
        WORK / "motion-review" / (movie.parent.parent.name + "-" + movie.stem + ".json")
    )
    save(
        dest, dict(source=sha(movie), size=[540, 270], clips=clips, values=track.values)
    )
    print("REVIEW", movie.name, n, "frames")
    for metric in ("area_mean", "area_px", "local", "movement"):
        best = sorted(clips, key=lambda row: row[metric]["ratio"], reverse=True)
        print(
            metric,
            [
                (r["slug"], r[metric]["frame"], round(r[metric]["ratio"], 2))
                for r in best[:4]
            ],
            flush=True,
        )


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        if arg == "opening":
            screen(REVIEW / "first-flight.mp4", NEW[:18])
        elif arg == "bridge":
            screen(lab.MOVIE, RIVER, True)
        elif arg == "before":
            screen(ROOT.parent / "0.2/output/Rainbow-Bridge.mp4", RIVER, True)
        elif arg == "film":
            screen(ROOT / "output/Paper-Swallow-Clean.mp4", FILM)
        else:
            raise ValueError(arg)
