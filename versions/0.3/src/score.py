"""三声为约 · compose, assemble, master and test the five-minute soundtrack."""

from pathlib import Path
import importlib, sys, subprocess as sp, os, time, gc, json
import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d
from scipy import signal
from production import ROOT, REVIEW, WORK, OUTPUT, sha, token, demand, save, active
from negatives import read
from story import FILM, FPS, LENGTH, NEW
from scoreparts.timeline import N, SR, CUE_FILE, marks, db
from audio.mix import measured
from deliver import check_sound

DIR = WORK / "score"
MASTER = OUTPUT / "Paper-Swallow.wav"
STEMS = OUTPUT / "stems"
SCORE = REVIEW / "score.json"
TRACKS = {
    "strings": ("拨弦", "airbook", 0.35),
    "winds": ("箫笛与弓弦", "airbook", -0.32),
    "pulse": ("鼓板与铜铃", "airbook", 0.2),
    "signal": ("木轮与船舷", "foley", 0.0),
    "paper": ("纸竹与针线", "foley", -0.87),
    "steps": ("步履与果摊", "foley", -0.26),
    "vessel": ("帆桅与绳索", "foley", -0.37),
    "water": ("汴水与飞沫", "ambience", -0.32),
    "market": ("街市与人声", "ambience", -0.8),
    "breeze": ("风与飞鸟", "ambience", -0.48),
    "stone": ("桥洞反射", "ambience", -0.4),
}
CODE = ROOT / "src"
PARTS = CODE / "scoreparts"


def ensure_alignment():
    wants = "rush carry launch reel wind pursuit spill choice find echo runhome return embrace higher strain together home fall rescue".split()
    records = {k: read(REVIEW / "sets" / (k + ".json"))["sha256"] for k in wants}
    stamp = DIR / "cue-key"
    key = token([sha(CODE / "performance.py"), records, sha(CODE / "story.py")])
    if not (
        CUE_FILE.exists()
        and read(CUE_FILE)["scene_sha256"] == records
        and (
            (stamp.exists() and stamp.read_text() == key)
            or (
                not stamp.exists()
                and CUE_FILE.stat().st_mtime
                >= max(
                    p.stat().st_mtime
                    for p in (CODE / "performance.py", CODE / "story.py")
                )
            )
        )
    ):
        sp.run(
            [
                str(ROOT / "blend"),
                "-t",
                "3",
                "--python-exit-code",
                "1",
                "-P",
                str(CODE / "performance.py"),
            ],
            check=True,
            cwd=ROOT,
        )
    cues = read(CUE_FILE)
    demand(cues["scene_sha256"] == records, "Alignment with 3D sources")
    for e in cues["marks"]:
        sh = FILM[e["shot"]]
        demand(sh.start <= e["t"] < sh.end and -0.91 < e["pan"] < 0.91, e)
    stamp.write_text(key)


def setup():
    active()
    DIR.mkdir(exist_ok=True)
    STEMS.mkdir(exist_ok=True)
    try:
        short = check_sound()
        if not all(
            (WORK / "mix" / (track["name"] + ".wav")).exists()
            for track in short["tracks"]
        ):
            raise ValueError("Missing effects")
    except (FileNotFoundError, ValueError, KeyError):
        sp.run([str(ROOT / "make"), "sound"], cwd=ROOT, check=True)
    ensure_alignment()


def part(name, force=False):
    title, lib, gain = TRACKS[name]
    paths = [
        CODE / "story.py",
        PARTS / "timeline.py",
        PARTS / (lib + ".py"),
        REVIEW / "sound.json",
        CUE_FILE,
    ]
    paths += list(sorted((CODE / "audio").glob("*.py")))
    feeds = []
    if name == "stone":
        for send in ("market", "vessel", "signal"):
            feeds.append(part(send)["sha256"])
    key = token([name, title, gain, [sha(f) for f in paths], LENGTH, SR, feeds])
    ledger = DIR / (name + ".json")
    sound = DIR / (name + ".wav")
    if not force and ledger.is_file() and sound.is_file():
        doc = read(ledger)
        if key == doc["key"] and sha(sound) == doc["sha256"]:
            print("CHECKED", name, flush=True)
            return doc
    module = importlib.import_module("scoreparts." + lib)
    start = time.monotonic()
    print("SCORE", name, title, flush=True)
    b = getattr(module, name)()
    b.panorama *= db(gain)
    demand(b.panorama.shape == (N, 2) and np.isfinite(b.panorama).all(), name)
    demand(np.max(np.abs(b.panorama)) > 0.0001, "Silent bus " + name)
    sf.write(sound, b.panorama, SR, subtype="FLOAT")
    events = sorted(b.events)
    for cue in events:
        demand(-0.5 < cue[0] < LENGTH and cue[1] >= 0.0, cue)
    doc = dict(name=name, title=title, key=key, sha256=sha(sound), events=events)
    save(ledger, doc)
    print("STEM", name, len(events), round(time.monotonic() - start, 2), flush=True)
    return doc


def each_block(n=N, size=SR * 6):
    for a in range(0, n, size):
        yield slice(a, min(n, a + size))


def safe_write(target, samples, scale=None):
    tmp = target.with_suffix(".partial.wav")
    peak = 0.0
    with sf.SoundFile(tmp, "w", SR, channels=2, subtype="PCM_24") as w:
        for k in each_block():
            q = samples[k] if scale is None else samples[k] * scale[k, None]
            v = float(np.max(np.abs(q)))
            peak = max(peak, v)
            demand(np.isfinite(v) and v < 1.0, ("Clipping", target.name, k, v))
            w.write(q)
    tmp.replace(target)
    return peak


def gain_curve(matrix, trim, ceiling=-2.28):
    # Look-ahead linked stereo limiter. Identical sample-wise gain on all
    # stems preserves both their balance and the exact sample alignment.
    g = float(db(trim))
    peaks = np.empty(N, "f")
    for k in each_block():
        peaks[k] = np.max(np.abs(matrix[k]), axis=1)
    high = maximum_filter1d(peaks, size=round(SR * 0.037), mode="nearest")
    del peaks
    high *= g
    np.maximum(high, 1.0e-9, out=high)
    np.divide(float(db(ceiling)), high, out=high)
    np.minimum(high, 1.0, out=high)
    np.subtract(1.0, high, out=high)
    env = signal.sosfilt(signal.butter(2, 34, fs=SR, output="sos"), high).astype("f")
    env = signal.sosfilt(signal.butter(2, 17, fs=SR, output="sos"), env[::-1])[
        ::-1
    ].astype("f")
    np.maximum(high, env, out=high)
    np.subtract(1.0, high, out=high)
    return np.clip(high, 0.013, 1.0, out=high) * g


def master(tracks):
    print("MASTER", flush=True)
    summation = np.zeros((N, 2), "f")
    for doc in tracks:
        with sf.SoundFile(DIR / (doc["name"] + ".wav")) as raw:
            demand(
                raw.frames == N and raw.samplerate == SR and raw.channels == 2,
                doc["name"],
            )
            for k in each_block():
                summation[k] += raw.read(k.stop - k.start, dtype="float32")
    sample = DIR / "combination.wav"
    sf.write(sample, summation, SR, subtype="FLOAT")
    level = measured(sample)
    print("RAW", level, flush=True)
    nominal = -17.5
    trim = nominal - level["i"]
    ceiling = -2.21
    for i in range(4):
        gain = gain_curve(summation, trim, ceiling)
        safe_write(MASTER, summation, gain)
        stats = measured(MASTER)
        print("LEVEL", stats, flush=True)
        if stats["tp"] > -1.68:
            ceiling -= stats["tp"] + 2.0
        elif abs(stats["i"] - nominal) > 0.16:
            trim += nominal - stats["i"]
        else:
            break
    demand(-18.12 < stats["i"] < -16.87 and stats["tp"] <= -1.48, stats)
    summation.fill(0.0)
    log = []
    for i, doc in enumerate(tracks, 1):
        name = doc["name"]
        out = STEMS / f"{i:02d}-{name}.wav"
        data, sr = sf.read(DIR / (name + ".wav"), dtype="float32", always_2d=True)
        peak = safe_write(out, data, gain)
        del data
        with sf.SoundFile(out) as f:
            for k in each_block():
                summation[k] += f.read(k.stop - k.start, dtype="float32")
        log.append(
            dict(
                name=name,
                title=doc["title"],
                file=out.name,
                sha256=sha(out),
                peak_dbfs=round(20 * np.log10(peak), 3),
                cues=len(doc["events"]),
            )
        )
    delta = 0.0
    with sf.SoundFile(MASTER) as f:
        for k in each_block():
            block = f.read(k.stop - k.start, dtype="float32")
            delta = max(delta, float(np.max(np.abs(summation[k] - block))))
    demand(delta < 2.5e-6, delta)
    out = dict(
        title="三声为约",
        rate=SR,
        channels=2,
        samples=N,
        format="PCM_24",
        frames=FPS * LENGTH,
        mix_sha256=sha(MASTER),
        sources={t["name"]: t["key"] for t in tracks},
        raw=level,
        measure=stats,
        trim_db=round(trim, 3),
        ceiling_db=round(ceiling, 3),
        limiter_db=round(float(-20 * np.log10(np.min(gain) / db(trim))), 4),
        sum_residual_max=delta,
        tracks=log,
        automation=sha(CODE / "score.py"),
        marks_sha256=sha(CUE_FILE),
        events={t["name"]: t["events"] for t in tracks},
    )
    save(SCORE, out)
    print(
        "MASTERED",
        len(log),
        "stems",
        sum(r["cues"] for r in log),
        "events; delta",
        delta,
        flush=True,
    )
    return out


def main(args):
    setup()
    force = "--force" in args
    names = [n for n in args if n != "--force"]
    full = not names or names == ["all"]
    tracks = []
    for name in list(TRACKS) if full else names:
        demand(name in TRACKS, name)
        tracks.append(part(name, force))
        gc.collect()
    if full:
        master(tracks)


if __name__ == "__main__":
    main(sys.argv[1:])
