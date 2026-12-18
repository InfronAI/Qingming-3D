"""Audio QC and mapping between chosen takes, performance, mix and player."""

from __future__ import annotations
from contextlib import ExitStack
from pathlib import Path
import math, json, re, subprocess as sp
import numpy as np
import soundfile as sf
from scipy.signal import correlate
from ensemble import MIX, PARENT, ROOT, OUTPUT, REVIEW, sha, demand
from story import LENGTH, FPS
from production import save
from libretto import LINES
from speech_motion import clock
from subtext import cues, render
from exchanges import LEDGER, plan
from company import verify_actors

SR = 48000
TOTAL = LENGTH * SR
VOX = OUTPUT / "stems/Dialogue.wav"
BED = OUTPUT / "stems/Music-Effects.wav"
RAW = ROOT / "assets/actors"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def db(v):
    return round(20 * math.log10(max(float(v), 1e-9)), 3)


def norm(y):
    return float(np.sqrt(np.mean(np.square(y))))


def measured(media):
    params = [
        "ffmpeg",
        "-hide_banner",
        "-nostdin",
        "-nostats",
        "-xerror",
        "-threads",
        "2",
        "-i",
        str(media),
        "-map",
        "0:a:0",
        "-vn",
        "-sn",
        "-af",
        "ebur128=peak=true:framelog=verbose",
        "-f",
        "null",
        "-",
    ]
    txt = sp.run(params, check=True, stderr=sp.PIPE).stderr.decode().split("Summary:")[-1]

    def number(label):
        return float(re.search(r"\b" + label + r":\s*(-?[.0-9]+)", txt)[1])

    return dict(LUFS=number("I"), LRA=number("LRA"), dBTP=number("Peak"))


def compare(x, y):
    """Delay in samples maximising agreement, unmodified dry against mix."""
    n = min(len(x), len(y))
    x = x[:n]
    y = y[:n]
    peak = correlate(y, x, mode="full", method="fft")
    lag = int(peak.argmax()) - n + 1
    score = round(float(peak.max() / (np.sqrt((x * x).sum() * (y * y).sum()) + 1.0e-30)), 5)
    return lag, score


def describe(f):
    return dict(frames=f.frames, rate=f.samplerate, channels=f.channels, subtype=f.subtype)


def pcm():
    stems = {}
    with ExitStack() as stack:
        files = []
        for path in (MIX, VOX, BED):
            f = stack.enter_context(sf.SoundFile(path))
            demand((f.samplerate, f.channels, f.frames, f.subtype) == (SR, 2, TOTAL, "PCM_24"), path)
            stems[path.name] = dict(**describe(f), sha256=sha(path))
            files.append(f)
        for i in range(0, TOTAL, 65536):
            mix, voices, music = [p.read(65536, dtype="int32").astype("int64") for p in files]
            demand(np.array_equal(mix, music + voices), ("stem mismatch", i))
    paths = PARENT / "output"
    old = {s[66:]: s[:64] for s in (paths / "SHA256SUMS").read_text().splitlines()}
    earlier = {k: v for k, v in old.items() if k.startswith("stems/") and not k.startswith("stems/07-")}
    demand(
        len(earlier) == 9 and all(sha(paths / k) == v for k, v in earlier.items()), "V4 source stems altered"
    )
    return dict(delivery=stems, residual_lsb=0, pcm_frames=TOTAL, original_beds=earlier)


def physical(lines, cast):
    records = {c["id"]: c for c in lines}
    blocks = {}
    for stage in cast["sets"]:
        case = read(REVIEW / "acting" / (Path(stage["set"]).stem + ".json"))
        for p in case["actors"]:
            for k in p["beats"]:
                c = records[k]
                demand(p["person"] == c["person"], k)
                pairs = blocks.setdefault(k, [])
                for f, jaw, r, w, sm, h, v, amp in p["frames"]:
                    t = case["start"] + (f - 1) / FPS
                    if c["start"] - 0.08 <= t <= c["end"] + 0.08:
                        pairs.append((round(t * FPS) + 1, jaw, r, w, sm, h, v, amp))
    out = {}
    for c in lines:
        data = sorted(blocks[c["id"]])
        frames = [f for f, jaw, *etc in data if jaw > 0.06]
        peak = max(r[1] for r in data)
        demand(len(frames) >= 2 and peak >= 0.125, c["id"])
        out[c["id"]] = dict(
            first_jaw=frames[0], last_jaw=frames[-1], moving_keys=len(frames), jaw_max=round(peak, 4)
        )
    return out


def cast_check():
    cast = verify_actors()
    lines = cues()
    demand(read(REVIEW / "cues.json") == lines and len(lines) == 47, "Cue list")
    demand(len({x["role"] for x in lines}) == cast["roles"] == 34, cast["roles"])
    for lang in ("zh", "en", "who"):
        for ft in ("srt", "vtt"):
            path = OUTPUT / ("Qingming." + lang + "." + ft)
            demand(path.read_text() == render(lines, lang, ft == "vtt"), path)
    motion = physical(lines, cast)
    actors = {}
    rows = []
    prior = 0
    with sf.SoundFile(VOX) as vox, sf.SoundFile(BED) as bed:
        for index, (l, cue) in enumerate(zip(LINES, lines)):
            key = l.key
            take = clock(l)
            (original,) = (RAW / "takes").glob(key + "-*.wav")
            before = read(original.with_suffix(".json"))
            demand(before == take["source"] and before["hash"] == sha(original), (key, "provenance"))
            demand(before["params"]["text"] == l.text and before["params"]["voice"] == l.voice, key)
            identity = (l.who, l.pitch, l.voice)
            demand(actors.setdefault(l.actor, identity) == identity, ("Inconsistent role", l.who))
            line = RAW / (key + ".wav")
            meta = sf.info(line)
            a = take["first_sample"]
            n = take["samples"]
            b = a + n
            demand(
                meta.samplerate == SR
                and meta.channels == 1
                and meta.frames == n
                and meta.subtype == "PCM_24",
                line,
            )
            demand(sha(line) == take["recording"] and l.words == take["words"] == cue["zh"], key)
            demand(
                a >= prior and b <= TOTAL and cue["in"] < cue["out"] and cue["out"] * 2000 >= b - 2000,
                (key, a, b, prior, cue["out"]),
            )
            demand(abs(cue["in"] * 2000 - a) < 2400 and take["hz"] == 200, (key, "sample clock"))
            prior = b
            dry, _ = sf.read(line)
            vox.seek(a)
            bed.seek(a)
            heard = vox.read(n)
            ref = bed.read(n)
            lag, confidence = compare(dry, heard.mean(axis=1))
            snr = db(norm(heard) / max(norm(ref), 1e-8))
            demand(abs(lag) <= 23 and confidence > 0.72, (key, lag, confidence))
            demand(np.isfinite(snr) and np.max(abs(heard)) < 1, key)
            rows.append(
                dict(
                    key=key,
                    role=l.who,
                    person=l.actor,
                    source=original.name,
                    timbre=l.voice,
                    frames=motion[key],
                    first_sample=a,
                    samples=n,
                    offset_samples=lag,
                    correlation=confidence,
                    speech_vs_bed_dB=snr,
                    peak=db(np.max(abs(heard))),
                    speech_rms=db(norm(heard)),
                    space=l.space,
                )
            )
    return dict(
        performance=rows,
        distinct_speakers=len(actors),
        base_presets=len({l.voice for l in LINES}),
        duration=round(sum(r["samples"] for r in rows) / SR, 5),
        max_offset_samples=max(abs(r["offset_samples"]) for r in rows),
        lowest_ratio=min(r["speech_vs_bed_dB"] for r in rows),
        lowest_confidence=min(r["correlation"] for r in rows),
        sets=cast["native_sets"],
        mouths=cast["cues"],
        listeners_and_speakers=cast["animated_people"],
    )


def listen():
    proof = read(LEDGER)
    demand(proof["source"] == sha(VOX) and proof["set"] == plan(), "Audition sources")
    rows = []
    with sf.SoundFile(VOX) as f:
        for e in proof["set"]:
            path = ROOT / e["file"]
            demand(sha(path) == proof["files"][e["file"]], path)
            raw = sp.check_output(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-nostdin",
                    "-xerror",
                    "-i",
                    str(path),
                    "-map",
                    "0:a:0",
                    "-f",
                    "f32le",
                    "-ac",
                    "1",
                    "-ar",
                    str(SR),
                    "-",
                ]
            )
            audio = np.frombuffer(raw, dtype="<f4").astype("float64")
            n = e["last"] - e["first"]
            f.seek(e["first"])
            original = f.read(n).mean(axis=1)
            lag, ncc = compare(original, audio)
            demand(
                abs(lag) <= 1 and ncc > 0.98 and abs(len(audio) - n) < 1024, (path, lag, ncc, len(audio), n)
            )
            rows.append(dict(name=e["name"], file=path.name, offset_samples=lag, correlation=ncc))
    return rows


def check():
    fi = pcm()
    perf = cast_check()
    iso = listen()
    master = measured(MIX)
    demand(-20 <= master["LUFS"] <= -15 and master["dBTP"] <= -1.0, master)
    print("Null test", fi["residual_lsb"], "LSB,", master, flush=True)
    print(
        "Presets, people, performances, solo clips:",
        perf["base_presets"],
        perf["distinct_speakers"],
        len(perf["performance"]),
        len(iso),
    )
    print(
        "Worst timing and level", perf["max_offset_samples"], perf["lowest_ratio"], perf["lowest_confidence"]
    )
    return dict(stems=fi, acting=perf, excerpts=iso, levels=master)


if __name__ == "__main__":
    save(REVIEW / "soundcheck.json", check())
