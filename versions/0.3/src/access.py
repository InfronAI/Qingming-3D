"""Optional Mandarin captions for quiet viewing, timed against the stems.

No effects are baked into the image. Keep the 23 original lines intact.
Each sound has a time, an optional end, a track name and a cue label.
An omitted endpoint pairs this sound with the existing line at that time.
"""

import json
from production import ROOT, REVIEW, demand, sha, publish
from story import FPS, LAST
from titles import lines, cue_time, TEXT, BASENAME

CUES = ROOT / "assets/sound-captions.json"


def accessible():
    events = json.loads((REVIEW / "score.json").read_text())["events"]
    effects = json.loads(CUES.read_text())
    speech = lines()
    rows = [[s.a, s.b, s.zh] for s in speech]
    for anchor, end, track, tag, words in effects:
        t = min(
            (e[0] for e in events[track] if e[2].startswith(tag)),
            key=lambda v: abs(v - anchor),
        )
        demand(abs(t - anchor) < 0.5 / FPS, (anchor, track, tag))
        f = round(t * FPS)
        label = "〔" + words + "〕"
        if end is None:
            match = [r for r in rows[: len(speech)] if r[0] <= f < r[1]]
            demand(len(match) == 1 and abs(match[0][0] - f) <= FPS / 2, words)
            match[0][2] = label + "\n" + match[0][2]
        else:
            rows.append([f, round(end * FPS), label])
    rows.sort()
    last = -1
    for a, b, words in rows:
        parts = words.splitlines()
        demand(0 <= a < b <= LAST and a >= last, words)
        demand(len(parts) <= 2 and max(map(len, parts)) <= 22, words)
        demand((b - a) >= 1.5 * FPS and len(words) * FPS / (b - a) < 8.5, words)
        last = b
    demand(
        [r[2].splitlines()[-1] for r in rows if not r[2].endswith("〕")]
        == [s.zh for s in speech],
        "Narrative wording changed",
    )
    return rows


def save_captions():
    data = accessible()
    files = {}
    for suffix, sep in [("srt", ","), ("vtt", ".")]:
        body = ["WEBVTT", ""] if suffix == "vtt" else []
        for k, (a, b, label) in enumerate(data, 1):
            body.extend(
                [str(k), cue_time(a, sep) + " --> " + cue_time(b, sep), label, ""]
            )
        path = TEXT / (BASENAME + ".zh-Hans.cc." + suffix)
        publish(path, "\n".join(body) + "\n")
        files[path.name] = sha(path)
    return files


if __name__ == "__main__":
    print(len(accessible()), "caption blocks")
    print(save_captions())
