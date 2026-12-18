"""Print every actor's wet performance on frame boundaries for editing.
Silent handles retain subframe delays. The mono dry originals are archived
separately under assets/actors. Adjacent room tails may overlap.
"""

import tempfile
from pathlib import Path
import numpy as np
import soundfile as sf
from ensemble import MIX, OUTPUT, REVIEW, WORK, sha, demand
from soundcheck5 import VOX, SR, TOTAL, read, BED
from production import save, publish
from soundstage import prepare, mixdowns
from story import FPS
from libretto import LINES
from subtext import cues

BLOCK = SR // FPS
FILES = OUTPUT / "takes"
LOG = REVIEW / "takes.json"


def encode():
    FILES.mkdir(parents=True, exist_ok=True)
    events = prepare(LINES)
    gain = np.zeros((TOTAL, 1), "float32")
    with tempfile.TemporaryDirectory(dir=WORK) as d:
        mixed = Path(d) / "mix.wav"
        mixdowns(0.0, 300.0, events, mixed, record_gain=gain)
        demand(sha(mixed) == sha(MIX), "The mix needs updating before the dialogue split.")
    demand(np.all(gain > 0.1), "Incomplete limiter data")
    seq = cues()
    leaves = []
    used = [0, 0, 0]
    for j, ((line, start, n, wet), cue) in enumerate(zip(events, seq)):
        demand(cue["id"] == line.key, cue)
        left = start // BLOCK
        right = (start + len(wet) + BLOCK - 1) // BLOCK
        samples = np.zeros(((right - left) * BLOCK, 2), "int32")
        pre = start - left * BLOCK
        unit = wet * gain[start : start + len(wet)]
        samples[pre : pre + len(wet)] = np.rint(unit * (2.0**23)).astype("int32")
        file = f"{j + 1:02}-{line.key}.wav"
        lane = next(slot for slot in [j % 2, (j + 1) % 2, 2] if used[slot] <= left)
        used[lane] = right
        leaf = dict(
            key=line.key,
            order=j + 1,
            role=line.who,
            words=line.words,
            actor=line.actor,
            space=line.space,
            track=3 + lane,
            first=left + 1,
            last=right,
            pad=pre,
            body=n,
            tail=len(wet) - n,
            post=right * BLOCK - start - len(wet),
            sample=start,
            unit=file,
            chapter=cue["chapter"],
        )
        demand(left * BLOCK + pre == round(cue["start"] * SR), line.key)
        leaves.append([leaf, samples])
    # Treat onset overlaps as an additive edit. Reconcile quantization error
    # into the later active voice while retaining the complete outgoing tail.
    err = 0
    with sf.SoundFile(VOX) as original:
        for j, (leaf, samples) in enumerate(leaves):
            # Allocate rounding only after the true onset. Even a one-bit
            # residue in a silent handle can be lost on a strip boundary.
            a = leaf["sample"]
            b = a + leaf["body"] + leaf["tail"]
            pre = leaf["pad"]
            stop = min(b, leaves[j + 1][0]["sample"]) if j + 1 < len(leaves) else b
            original.seek(a)
            sum24 = original.read(stop - a, dtype="int32") >> 8
            expected = sum24.copy()
            for prior, previous in leaves[:j]:
                last = prior["last"] * BLOCK
                if last <= a:
                    continue
                count = min(last, stop) - a
                k = a - (prior["first"] - 1) * BLOCK
                expected[:count] -= previous[k : k + count]
            correction = expected - samples[pre : pre + stop - a]
            err = max(err, int(np.max(abs(correction))))
            demand(err <= 3, (leaf["key"], "unexpected print change", err))
            samples[pre : pre + stop - a] = expected
            demand(samples.max() < 2**23 and samples.min() >= -(2**23), leaf["key"])
    for leaf, samples in leaves:
        path = FILES / leaf["unit"]
        temp = path.with_suffix(".part.wav")
        sf.write(temp, samples << 8, SR, subtype="PCM_24")
        leaf["sha256"] = sha(temp)
        temp.replace(path)
    info = dict(
        source=sha(VOX),
        mix=sha(MIX),
        bed=sha(BED),
        clock=BLOCK,
        correction_lsb=err,
        lines=[r for r, _ in leaves],
    )
    save(LOG, info)
    return info


def check():
    doc = read(LOG)
    demand(doc["source"] == sha(VOX) and doc["mix"] == sha(MIX) and doc["bed"] == sha(BED), "Old voice clips")
    parts = doc["lines"]
    demand([p["key"] for p in parts] == [l.key for l in LINES], "Actor order")
    clips = []
    previous = {}
    for leaf, cue in zip(parts, cues()):
        path = FILES / leaf["unit"]
        demand(sha(path) == leaf["sha256"], path)
        demand(previous.get(leaf["track"], 0) < leaf["first"], leaf)
        previous[leaf["track"]] = leaf["last"]
        samples, sr = sf.read(path, dtype="int32")
        a = (leaf["first"] - 1) * BLOCK
        b = leaf["last"] * BLOCK
        demand(
            sr == SR and samples.shape == (b - a, 2) and a + leaf["pad"] == round(cue["start"] * SR),
            leaf["key"],
        )
        demand(
            not samples[: leaf["pad"]].any() and not samples[len(samples) - leaf["post"] :].any(),
            ("Non-silent handles", leaf["key"]),
        )
        clips.append((a, b, samples >> 8))
    with sf.SoundFile(VOX) as original:
        for i in range(0, TOTAL, SR):
            data = np.zeros((SR, 2), dtype="int32")
            for a, b, clip in clips:
                lo, hi = max(i, a), min(i + SR, b)
                if hi > lo:
                    data[lo - i : hi - i] += clip[lo - a : hi - a]
            demand(np.array_equal(data, original.read(SR, dtype="int32") >> 8), ("Null test failed", i))
    return dict(
        lanes=sorted(previous),
        clips=len(parts),
        residual_lsb=0,
        samples_per_channel=TOTAL,
        max_tail=round(max(r["tail"] for r in parts) / SR, 3),
        overlaps=sum(1 for a, b in zip(parts, parts[1:]) if b["first"] <= a["last"]),
    )


def table():
    import csv, io
    from shot_register import tc

    doc = read(LOG)
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(
        [
            "句",
            "角色",
            "台词",
            "文件",
            "轨",
            "起帧",
            "末帧",
            "入点",
            "出点（不含）",
            "音频起点采样",
            "前补采样",
            "干声采样数",
            "尾响采样数",
            "后补采样",
            "场景",
            "原始干声",
        ]
    )
    for r in doc["lines"]:
        w.writerow(
            [
                r["order"],
                r["role"],
                r["words"],
                r["unit"],
                r["track"],
                r["first"],
                r["last"],
                tc(r["first"] - 1),
                tc(r["last"]),
                r["sample"],
                r["pad"],
                r["body"],
                r["tail"],
                r["post"],
                r["space"],
                "assets/actors/" + r["key"] + ".wav",
            ]
        )
    publish(FILES / "timing.csv", "\ufeff" + buf.getvalue())


def build():
    if LOG.is_file():
        try:
            print("Reusable", check())
            table()
            return
        except (OSError, ValueError, KeyError):
            pass
    encode()
    table()
    print("Rechecked 47 voice tracks", check())


if __name__ == "__main__":
    build()
