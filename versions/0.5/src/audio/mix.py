"""Build the film soundtrack and aligned 48 kHz/24-bit editable stems."""

from pathlib import Path
import subprocess as sp
import shutil, json
from scipy.ndimage import maximum_filter1d
import soundfile as sf
from .base import *
from .fair import atmosphere, shouts, vendors
from .music import strings, air, pulse
from .work import mechanics
from .river import water
from production import (
    WORK,
    REVIEW,
    OUTPUT,
    ROOT,
    scene_key,
    demand,
    save,
    sha,
    token,
    blender,
)
from plan import CONF, FPS, LAST

TEMP = WORK / "mix"
STEMS = OUTPUT / "audio"
MASTER = OUTPUT / "Rainbow-Bridge.wav"
TRACKS = [
    ("silk", "弦", strings, 0.6),
    ("wind", "箫笛与弓弦", air, -1.15),
    ("pulse", "鼓板与铃", pulse, 0.45),
    ("water", "汴水", water, -0.38),
    ("timber", "船工与纤绳", mechanics, -1.86),
    ("fair", "街市", vendors, -1.21),
    ("calls", "应声", shouts, -2.37),
    ("air", "风与鸟", atmosphere, -0.64),
    ("echo", "桥洞反射", None, 0.0),
]


def measured(wav):
    exe = shutil.which("ffmpeg")
    demand(exe, "未找到 FFmpeg")
    raw = sp.run(
        [
            exe,
            "-hide_banner",
            "-nostats",
            "-threads",
            "1",
            "-i",
            str(wav),
            "-filter_threads",
            "1",
            "-af",
            "loudnorm=I=-17.5:LRA=11:TP=-2.0:print_format=json",
            "-f",
            "null",
            "-",
        ],
        check=True,
        text=True,
        stdout=sp.DEVNULL,
        stderr=sp.PIPE,
    )
    # FFmpeg 9 appends the muxer report after the loudnorm JSON.
    obj, _ = json.JSONDecoder().raw_decode(raw.stderr[raw.stderr.rindex("{") :])
    return {k[6:]: float(v) for k, v in obj.items() if k.startswith("input_")}


def soundtrack(name):
    return TEMP / (name + ".wav")


def read(p):
    v, sr = sf.read(str(p), dtype="float32", always_2d=True)
    demand(sr == SR and v.shape == (N, 2) and np.isfinite(v).all(), f"音轨规格错误 {p}")
    return v


def write(p, v, fmt="PCM_24"):
    part = p.with_suffix(".partial.wav")
    sf.write(str(part), v, SR, subtype=fmt)
    part.replace(p)


def straight():
    x = np.zeros((N, 2), np.float32)
    for name in ("water", "timber", "calls"):
        x += read(soundtrack(name))
    return x


def bridge():
    # Early reflections are stereo taps from timber, water and the opposite
    # wall. Their delay changes as the lens travels into the bridge opening.
    e = Bus("echo", 744124)
    lo, hi = 44 * SR, 56 * SR
    x = straight()[lo:hi]
    t = np.arange(hi - lo) / SR + 44
    i = np.arange(hi - lo)
    around = window(t, 45.71, 48.27, 51.263, 53.27)
    for j, (dt, w) in enumerate(
        (
            (0.014, 0.509),
            (0.032, 0.466),
            (0.054, 0.343),
            (0.078, 0.264),
            (0.117, 0.209),
            (0.155, 0.132),
            (0.203, 0.088),
        )
    ):
        change = dt * (0.244 * np.sin(t * 0.457 + j * 1.34) + 1)
        for c in range(2):
            echo = np.interp(
                i - SR * (change + 0.00194 * c), i, x[:, (c + j) % 2], left=0.0
            )
            e.panorama[lo:hi, c] += echo * around * w
    e.filter(84, 4231)
    e.wash(1.194, -3.119, 0.673)
    e.level([(46, -6), (48.61, -3.57), (51.46, -2.09), (53.62, -7.38)])
    e.events.append([46.11, 7.648, "近水与梁底回声", -3.57])
    return e


def limit(x, target):
    # Same smooth gain on each channel, and later on every stem. Do not
    # normalise the individual stems after printing them.
    peaks = np.max(np.abs(x), axis=1)
    peak = maximum_filter1d(peaks, size=round(0.036 * SR), mode="nearest")
    level = db(target)
    loss = np.minimum(1, level / np.maximum(peak, 1.0e-9))
    edge = 1.0 - loss
    envelope = signal.sosfilt(signal.butter(2, 36, fs=SR, output="sos"), edge)
    envelope = signal.sosfilt(
        signal.butter(2, 17, fs=SR, output="sos"), envelope[::-1]
    )[::-1]
    return np.clip(1 - np.maximum(edge, envelope), 0.014, 1).astype("f")


def build(again=False):
    TEMP.mkdir(exist_ok=True, parents=True)
    STEMS.mkdir(exist_ok=True, parents=True)
    cue = REVIEW / "onsets.json"
    sync_key = token([scene_key(), sha(ROOT / "src/sync.py")])
    sync = TEMP / "sync.txt"
    if not cue.exists() or not sync.is_file() or sync.read_text() != sync_key:
        blender("sync", "src/sync.py", [cue])
        sync.write_text(sync_key)
    marks = json.loads(cue.read_text())["marks"]
    package = sorted(Path(__file__).parent.glob("*.py"))
    key = token([sync_key, sha(cue), [sha(p) for p in package], SR, LENGTH])
    score = {}
    records = []
    for i, (name, title, fn, volume) in enumerate(TRACKS):
        journal = TEMP / (name + ".json")
        dry = soundtrack(name)
        ready = json.loads(journal.read_text()) if journal.is_file() else {}
        if (
            again
            or ready.get("key") != key
            or not dry.is_file()
            or sha(dry) != ready.get("sha256")
        ):
            print("合成", title, flush=True)
            if fn in (mechanics, vendors, water):
                b = fn(marks)
            elif fn is not None:
                b = fn()
            else:
                b = bridge()
            b.panorama *= db(volume)
            write(dry, b.panorama, "FLOAT")
            ready = dict(key=key, sha256=sha(dry), events=sorted(b.events))
            save(journal, ready)
            del b
        score[name] = ready["events"]
        records.append(dict(file=f"{i + 1:02d}-{name}.wav", name=name, title=title))
    raw = np.zeros((N, 2), np.float32)
    for name, *_ in TRACKS:
        raw += read(soundtrack(name))
    write(TEMP / "sum.wav", raw, "FLOAT")
    value = measured(TEMP / "sum.wav")
    trim = -17.5 - value["i"]
    for _ in range(3):
        g = float(db(trim))
        gain = limit(raw * g, -2.33) * g
        write(MASTER, raw * gain[:, None])
        result = measured(MASTER)
        if result["tp"] > -1.72:
            trim += -2 - result["tp"]
        elif abs(result["i"] + 17.5) > 0.18:
            trim += -17.5 - result["i"]
        else:
            break
    demand(-18.41 < result["i"] < -16.59 and result["tp"] <= -1.47, result)
    summed = np.zeros_like(raw)
    for item in records:
        stem = read(soundtrack(item["name"])) * gain[:, None]
        path = STEMS / item["file"]
        demand(np.max(np.abs(stem)) < 1, f"轨道削波 {item['file']}")
        write(path, stem)
        samples = read(path)
        summed += samples
        item.update(
            peak_dbfs=round(20 * np.log10(float(np.max(np.abs(samples)))), 3),
            sha256=sha(path),
        )
    delta = float(np.max(np.abs(summed - read(MASTER))))
    demand(delta < 2.0e-6, "分轨相加与混音不符")
    overview = dict(
        version=1,
        key=key,
        scene=scene_key(),
        frames=LAST,
        fps=FPS,
        rate=SR,
        samples=N,
        layout="stereo",
        format="PCM_24",
        name="汴河短引",
        measure=result,
        raw=value,
        sum_residual_max=delta,
        peak_reduction_db=round(float(-20 * np.log10(np.min(gain) / g)), 4),
        tracks=records,
        mix_sha256=sha(MASTER),
        events=score,
    )
    save(REVIEW / "sound.json", overview)
    print("声音校验", result, "分轨残差", delta)
    return overview
