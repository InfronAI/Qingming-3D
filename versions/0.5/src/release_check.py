"""Separate approval of the public encodes. Uses real decoder clocks,
compressed sample hashes, PCM null tests and mobile-caption measurements.
No work-cache files are needed to verify a finished edition.
"""

from __future__ import annotations
import subprocess as sp, json, csv, sys
import av
import numpy as np
import soundfile as sf
from production import sha, save, token, demand, ROOT, REVIEW, OUTPUT, WORK
from story import FILM, FPS, LAST, LENGTH, WIDTH, HEIGHT, ACTS
from ensemble import PARENT, PARENT_MASTER, PARENT_PRINT, CHANGED, MIX, report, recipe
from conform5 import valid, audit, sig, stamp
from subtext import cues, chapters
from shot_register import ANGLES, cuts, edl
from soundcheck5 import measured, read, db, SR, TOTAL
from clockcheck import measure
from media5 import FF, WEB, PHONE, BOOK, audio_id, PREVIEW, BRIDGE, SEQUENCE, MASTER, PROJECT

STANDARD = (WIDTH, HEIGHT, LAST)
JOBS = {
    WEB: STANDARD,
    MASTER: STANDARD,
    PHONE: (1440, 720, LAST),
    BOOK: (1080, 1920, LAST),
    BRIDGE: (1920, 960, 1680),
    PREVIEW: (1728, 864, 1080),
}


def metadata(file, w, h, n):
    raw = json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-of",
                "json",
                "-show_chapters",
                "-show_format",
                "-show_streams",
                str(file),
            ]
        )
    )

    def tracks(kind):
        return [v for v in raw["streams"] if v["codec_type"] == kind]

    (v,) = tracks("video")
    (a,) = tracks("audio")
    is_master = file.suffix == ".mov"
    expect = (
        ("prores", "HQ", "yuv422p10le", "pcm_s24le") if is_master else ("h264", "High", "yuv420p", "aac")
    )
    demand(
        (v["codec_name"], v["profile"], v["pix_fmt"], a["codec_name"]) == expect,
        (file, v["profile"], v["pix_fmt"]),
    )
    demand(int(v["nb_frames"]) == n and (v["width"], v["height"]) == (w, h), (file, v))
    demand(v["avg_frame_rate"] == v["r_frame_rate"] == "24/1" and v["time_base"] == "1/24000", (file, v))
    demand(
        (v.get("color_space"), v.get("color_primaries"), v.get("color_transfer"), v.get("color_range"))
        == ("bt709", "bt709", "iec61966-2-1", "tv"),
        (file, v),
    )
    demand(
        float(v["start_time"]) == float(a["start_time"]) == 0
        and float(raw["format"]["duration"]) == float(v["duration"]) == float(a["duration"]) == n / FPS,
        file,
    )
    demand(int(a["sample_rate"]) == SR and a["channels"] == 2 and int(a["duration_ts"]) == n * 2000, a)
    act = [(float(c["start_time"]), float(c["end_time"]), c["tags"]["title"]) for c in raw["chapters"]]
    expected = (
        [(a["start"] / 24, a["end"] / 24, a["metadata"]["title"]) for a in chapters()] if n == LAST else []
    )
    demand(act == expected, (file, act))
    subs = tracks("subtitle")
    if n == LAST and w == WIDTH and not is_master:
        demand(len(subs) == 2, (file, len(subs)))
        for i, (track, lang, code) in enumerate(zip(subs, ["zh", "en"], ["zho", "eng"])):
            demand(track["codec_name"] == "mov_text" and track["tags"]["language"] == code, track)
            demand(track["disposition"]["default"] == 0 and track["disposition"]["forced"] == 0, track)
            result = sp.check_output(
                [*FF, "-i", str(file), "-map", f"0:s:{i}", "-c:s", "srt", "-f", "srt", "-"]
            )
            demand(result == (OUTPUT / ("Qingming." + lang + ".srt")).read_bytes(), lang)
    else:
        demand(not subs, subs)
    if file in (BOOK, PHONE):
        demand(file.stat().st_size < 100000000, file)
    return dict(
        name=file.name,
        bytes=file.stat().st_size,
        sha256=sha(file),
        width=w,
        height=h,
        frames=n,
        profile=v["profile"],
        codec=v["codec_name"],
        pixel_format=v["pix_fmt"],
        colour=v["color_transfer"],
        seconds=n / FPS,
        rate=FPS,
        audio=a["codec_name"],
        sample_rate=SR,
        tracks=len(subs),
        chapters=act,
    )


def same_sound(file, ref=MIX):
    """Check decoder latency and fidelity. Respect declared presentation
    duration rather than padded AAC packets after the last frame."""
    m = sf.SoundFile(ref)
    cmd = [*FF, "-i", str(file), "-map", "0:a:0", "-vn", "-sn", "-acodec", "pcm_f32le", "-f", "f32le", "-"]
    err = total = worst = 0.0
    with m, sp.Popen(cmd, stdout=sp.PIPE, bufsize=8 * SR * 4) as dec:
        for j in range(LENGTH):
            data = dec.stdout.read(SR * 8)
            demand(len(data) == 8 * SR, ("Truncated stream", j, file))
            wave = np.frombuffer(data, dtype="<f4").reshape(-1, 2).astype("float64")
            source = m.read(SR)
            residual = wave - source
            err += float(np.sum(residual**2))
            total += float(np.sum(source**2))
            worst = max(worst, float(np.max(np.abs(residual))))
        padding = dec.stdout.read()
        demand(
            dec.wait() == 0 and len(padding) < 8 * 1024 and len(padding) % 8 == 0,
            ("Unexpected audio padding", file, len(padding)),
        )
    if file.suffix == ".mov":
        demand(worst == 0.0 and not padding, "PCM master mismatch")
    else:
        demand(total > err * 150.0, ("AAC displacement or excessive error", file, err, total))
    return dict(
        samples=TOTAL,
        overrun_samples=len(padding) // 8,
        peak_error=worst,
        relative_error_db=db((err / total) ** 0.5) if err else None,
        lossless=(err == 0.0),
    )


def borrowed(ext, items):
    """Independent proof that every unchanged shot matches the earlier release."""
    parent = PARENT_PRINT if ext == "mp4" else PARENT_MASTER
    previous = {s[66:]: s[:64] for s in (PARENT / "output/SHA256SUMS").read_text().splitlines()}
    source = sha(parent)
    demand(source == previous[parent.name] == items["original"], parent)
    matched = changed = 0
    oars = []
    with av.open(str(parent)) as inp:
        (video,) = inp.streams.video
        packets = valid(inp.demux(video))
        demand(len(items["packets"]) == len(FILM), "ledger length")
        for s, r in zip(FILM.values(), items["packets"]):
            new = s.slug in CHANGED
            demand((s.slug, s.first, s.count) == (r["shot"], r["first"], r["count"]), (s.slug, r["shot"]))
            demand(r["source"] == ("0.5" if new else "0.4"), s.slug)
            for i in range(s.count):
                p = next(packets)
                stamp(p, s.first - 1 + i, s.slug, ext)
                k = p.pts // 1000 - s.first + 1
                digest = r["sha256"][k]
                if new:
                    changed += 1
                    continue
                demand(sig(p) == digest, ("Unequal borrowed sample", s.slug, k))
                matched += 1
                if s.slug == "hull":
                    oars.append([k + s.first, digest])
        demand(next(packets, None) is None, "Stray packet")
    demand(changed == 3024 and matched == 4176 and len(oars) == 96, ext)
    demand([r[0] for r in sorted(oars)] == list(range(2881, 2977)), ext)
    return dict(
        parent=source,
        reused=matched,
        exposed=changed,
        oar_frames=len(oars),
        oar_range=[2881, 2976],
        oar_ledger=token(sorted(oars)),
    )


def programmed_frames(file, info):
    ext = file.suffix[1:]
    d = read(REVIEW / ("packets-" + ext + ".json"))
    demand(
        d["sha256"] == info["sha256"] and d["voice_track"] == sha(MIX) and d["picture_samples"] == LAST,
        file,
    )
    audit(file, ext, d["packets"])
    evidence = borrowed(ext, d)
    if ext == "mp4":
        demand(all(g["keyframes"][0] == 0 for g in d["packets"]), "First frame seekability")
        b = read(REVIEW / "bridge.json")
        demand(
            b["source"] == token([g for g in d["packets"] if FILM[g["shot"]].bridge]),
            "Bridge source changed",
        )
        demand(b["audio"] == sha(MIX) and b["video"] == sha(BRIDGE), "Bridge film changed")
    return evidence


def qc_take_sources():
    slots = []
    for key in CHANGED:
        s = FILM[key]
        r = read(report(s))
        demand(r["recipe"] == recipe(s), (key, "obsolete"))
        records = r["records"]
        demand([x[0] for x in records] == list(range(s.first, s.last + 1)), key)
        for k, x in r["formats"].items():
            demand(x["frames"] == s.count and x["colour"] == "iec61966-2-1", (key, k))
        slots.extend(records)
    demand(
        len(slots) == 3024 and all(len({x[i] for x in slots}) == len(slots) for i in (0, 1, 2)),
        "Duplicate or missing motion exposures",
    )
    return dict(records=len(slots), sha256=token(slots), shots=len(CHANGED))


def scrutiny(file, desc):
    n = desc["frames"]
    clip = measure(file, n, file == BOOK)
    # A short fade's nearly black endpoint can quantize identically. Never
    # allow this in the two archival prints or at any gesture in the shorts.
    repeated = clip["repeats"]
    if repeated:
        demand(
            file in (PREVIEW, PHONE, BOOK, BRIDGE) and all(b <= 6 or a >= n - 6 for a, b in repeated),
            ("Unexpected repeated pictures", file, len(repeated), repeated[:10]),
        )
    metrics = clip.pop("metrics")
    demand(abs(metrics[0][0] - 1) < 1e-6 and metrics[-1][0] == n, file)
    clip["mean_luma_range"] = [min(r[2] for r in metrics), max(r[2] for r in metrics)]
    if n == LAST:
        edits = {k: v for k, v in ANGLES.items()}
        points = [(FILM[k].first + offset) for k, values in edits.items() for offset in values]
        strengths = [metrics[x - 1][1] for x in points]
        demand(
            len(strengths) == 31 and min(strengths) > (3.0 if file == BOOK else 17.0),
            (file, min(strengths)),
        )
        clip.update(insert_count=len(points), weakest_added_cut=min(strengths))
    if file in (MASTER, WEB):
        clip["sequence"] = []
        for s in FILM.values():
            part = metrics[s.first - 1 : s.last]
            clip["sequence"].append(
                dict(
                    shot=s.slug,
                    first=part[0][0],
                    last=part[-1][0],
                    change_at_start=part[0][1],
                    minimum_motion=min(r[1] for r in part[1:]),
                    mean_luma=round(sum(r[2] for r in part) / s.count, 3),
                )
            )
        clip["motion"] = dict(first=2881, last=2976, min_change=min(r[1] for r in metrics[2881:2976]))
    return clip


def test_timing(file):
    """Every sample has one unambiguous 24 fps presentation slot."""
    frames = JOBS[file][2]
    with av.open(str(file)) as inp:
        (v,) = inp.streams.video
        keys = []
        times = set()
        prev = None
        for p in valid(inp.demux(v)):
            demand(prev is None or prev < p.dts, (p.dts, file))
            t = p.pts * p.time_base * FPS
            demand(t.denominator == 1 and p.duration * p.time_base * FPS == 1, (t, file))
            if p.is_keyframe:
                keys.append(int(t))
            prev = p.dts
            times.add(int(t))
        demand(times == set(range(frames)), (file, len(times)))
        if frames == LAST:
            required = [s.first - 1 for s in FILM.values()]
        elif file == BRIDGE:
            required = [s.origin - 1 for s in FILM.values() if s.bridge]
        else:
            required = [sum(n for _, n in SEQUENCE[:j]) for j in range(len(SEQUENCE))]
        demand(set(required) <= set(keys), (file, set(required) - set(keys)))
    return dict(keyframes=len(keys), frame_aligned=len(times), keyed_starts=len(required))


def validate_one(file):
    print("Decode", file.name, flush=True)
    info = metadata(file, *JOBS[file])
    levels = measured(file)
    demand(-22.0 <= levels["LUFS"] <= -13.0 and levels["dBTP"] < -0.45, (file, levels))
    info["levels"] = levels
    if file in (WEB, PREVIEW, BRIDGE):
        from audibility5 import accept as accept_speech, measure as mono_test

        proof = accept_speech(mono_test(file))
        info["mono"] = proof
        print(
            "Fold-down", proof["lines"], "lines, greatest offset", proof["max_delay"], "samples", flush=True
        )
    info["timing"] = test_timing(file)
    if file in (WEB, MASTER):
        info["conform"] = programmed_frames(file, info)
        info["mix"] = same_sound(file)
    if file in (BOOK, PHONE):
        previous = read(REVIEW / ("portrait.json" if file == BOOK else "phone.json"))
        sig = audio_id(file)
        demand(sig == previous["audio_payload_sha256"] == audio_id(WEB), "Phone soundtrack mismatch")
        demand(previous["source"] == sha(WEB) and previous["sha256"] == info["sha256"], file)
        info.update(identical_aac=sig)
    if file == PREVIEW:
        d = read(REVIEW / "excerpt.json")
        demand(
            d["file"] == info["sha256"]
            and [list(x) for x in SEQUENCE] == d["edits"]
            and d["source"] == sha(WEB),
            "Excerpt proof",
        )
    info["pictures"] = scrutiny(file, info)
    print(file.name, info["pictures"]["distinct"], "distinct downsampled frames", levels, flush=True)
    return info


def cut_sheets():
    doc = read(REVIEW / "feature-cut.json")
    with (OUTPUT / "shots.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    with (OUTPUT / "Dialogue.csv").open(encoding="utf-8-sig") as f:
        dialog = list(csv.DictReader(f))
    demand(len(rows) == len(doc) == 54 and len(dialog) == 47, "Paperwork")
    for item, cue in zip(dialog, cues()):
        demand(
            (item["人物"], item["台词"], int(item["字幕入帧（从零起）"]), item["英文"])
            == (cue["role"], cue["zh"], cue["in"], cue["en"]),
            item,
        )
        demand((ROOT / item["干声文件"]).exists(), item)
    for s, rec, r in zip(FILM.values(), doc, rows):
        demand((rec["slug"], rec["start"], rec["end"]) == (s.slug, s.first, s.last), s.slug)
        demand(r["场景"] == s.path.name and s.path.is_file(), s.slug)
        demand(
            [c["n"] for c in cues() if c["start"] < s.end and c["end"] > s.start] == rec["lines"], s.slug
        )
    for detailed, name, title in (
        (True, "Camera-cuts.edl", "QINGMING 0.5 - CAMERAS"),
        (False, "Qingming.edl", "QINGMING 0.5"),
    ):
        demand((OUTPUT / name).read_bytes() == edl(cuts(detailed), title).encode(), name)
    return dict(shots=len(rows), captioned_lines=len(dialog), camera_angles=len(cuts()), chapters=len(ACTS))


def desk_mix(folder, trial=False):
    """VSE exports an extra buffer at the tail. Compare the exact programme
    window, report the trailing samples, and check they are below -90 dBFS."""
    log = folder / "desk.json"
    desc = read(log)
    target = WORK / "lab/Blender-Mix.wav"
    source = WORK / "lab/try.mp4" if trial else WEB
    project = source.parent / PROJECT.name
    demand(desc["video"] == sha(source) and desc["project"] == sha(project), "Stale editor")
    demand(desc["embedded_audio"] == 48 and desc["captions"] == 141, desc)
    worst = count = 0
    with sf.SoundFile(target) as x, sf.SoundFile(MIX) as y:
        demand(
            x.samplerate == SR and x.channels == 2 and TOTAL <= x.frames <= TOTAL + 1024, describe_file(x)
        )
        for i in range(LENGTH):
            err = abs(x.read(SR) - y.read(SR))
            count += int(np.count_nonzero(err))
            worst = max(worst, round(float(err.max()) * 8388608.0, 5))
        tail = x.read()
        n = len(tail)
        level = db(np.max(abs(tail))) if n else -180.0
    demand(worst <= 2.0 and level < -90.0, (level, worst))
    desc["rendered_audio"] = dict(
        checked_samples=TOTAL,
        peak_difference_lsb=worst,
        nonzero_differences=count,
        postroll_samples=n,
        postroll_peak_db=level,
    )
    save(log, desc)
    return desc


def describe_file(s):
    return [s.samplerate, s.channels, s.frames]


def cross_checks():
    """Tie prior UI/animation tests to the media currently in output."""
    from edition5 import links

    layout = read(REVIEW / "screening.json")
    top = ROOT / "index.html"
    demand(
        layout["page"] == sha(top)
        and layout["movie"] == sha(WEB)
        and layout["poster"] == sha(REVIEW / "cover.jpg"),
        top,
    )
    demand(layout["cues"] == 47 and layout["shots"] == 54 and layout["frames"] == LAST, layout)
    demand(sha(REVIEW / "stills.json") == layout["stills"], "Stills ledger")
    demand(sha(REVIEW / "scroll.json") == layout["source"], "Reference ledger")
    still = read(REVIEW / "stills.json")
    demand(still["file"] == sha(WEB), "Frame source")
    groups = [
        (REVIEW, still["files"]),
        (REVIEW, read(REVIEW / "sequence.json")["files"]),
        (ROOT / "research/plates", read(REVIEW / "atlas.json")["files"]),
        (REVIEW / "scroll", read(REVIEW / "scroll.json")["files"]),
    ]
    for home, fs in groups:
        demand(all(sha(home / f) == v for f, v in fs.items()), home)
    pairs = read(REVIEW / "pairs.json")
    demand(
        pairs["sheet"] == sha(REVIEW / "dialogue-pairs.jpg")
        and pairs["movie"] == sha(WEB)
        and len(pairs["words"]) == 12,
        "Dialogue pictures",
    )
    desk = read(REVIEW / "desk.json")
    demand(
        desk["project"] == sha(PROJECT)
        and desk["video"] == sha(WEB)
        and desk["rendered_audio"]["checked_samples"] == TOTAL
        and desk["rendered_audio"]["peak_difference_lsb"] == 0,
        "Editor verification",
    )
    audience = read(REVIEW / "browsers.json")
    demand(
        audience["page"] == sha(top) and audience["movie"] == sha(WEB) and len(audience["results"]) == 12,
        "Browser coverage",
    )
    demand(all(sha(ROOT / "tests" / p) == s for p, s in audience["tests"].items()), "Repeat browser QC")
    for name in ("chromium", "webkit"):
        trace = audience["presented"][name]["trace"]
        demand([p["frame"] for p in trace if p["shot"] == "hull"] == list(range(2881, 2977)), name)
    native = read(REVIEW / "native.json")
    demand(
        len(native["clips"]) == 8 and native["probe"] == sha(ROOT / "tests/Playback.swift"),
        "Playback check",
    )
    oars = read(REVIEW / "oar-pixels.json")
    for path in (WEB, MASTER, PHONE, BOOK, BRIDGE):
        item = oars["files"][path.name]
        demand(
            item["sha256"] == sha(path)
            and item["frames"] == len(item["trace"]) == 96
            and item["peak_projection"] < 0.25
            and item["max_error_ratio"] < 0.5,
            ("Oar QC", path),
        )
    return dict(
        links=links(),
        editor=desk,
        playback=dict(
            native=native["samples"],
            web=["chromium", "webkit"],
            pages=3,
            dialogs=47,
            solo_clips=18,
            sampled_per_browser=150,
        ),
        oars={
            k: {
                field: r[field]
                for field in ("frames", "offset", "max_error_ratio", "peak_projection", "minimum_psnr")
            }
            for k, r in oars["files"].items()
        },
    )


def media_tests():
    checked = []
    for movie in JOBS:
        proof = validate_one(movie)
        checked.append(proof)
    demand(checked[0]["conform"]["reused"] == checked[1]["conform"]["reused"] == 4176, "Borrowed frames")
    save(REVIEW / "decoded.json", checked)
    return checked


def main():
    from soundcheck5 import check as speech
    from takes5 import check as isolated
    import retake_store

    source = qc_take_sources()
    table = cut_sheets()
    sounds = speech()
    save(REVIEW / "soundcheck.json", sounds)
    solos = isolated()
    scenes = {s.path for s in FILM.values()}
    edited = {FILM[k].path for k in CHANGED}
    demand(len(scenes) == 39 and len(edited) == 19, "Scene count")
    for path in scenes - edited:
        demand(sha(path) == sha(PARENT / "scenes" / path.name), path)
    if "--reuse" in sys.argv:
        videos = read(REVIEW / "decoded.json")
        demand(
            [v["name"] for v in videos] == [f.name for f in JOBS]
            and all(v["sha256"] == sha(OUTPUT / v["name"]) for v in videos),
            "Recheck movie set",
        )
    else:
        videos = media_tests()
    if not retake_store.LIST.exists():
        retake_store.pack()
    packed = read(retake_store.LIST)
    for movie in (WEB, MASTER):
        ext = movie.suffix[1:]
        demand(sha(movie) == packed["movies"][ext], "Update displayed movie headers")
    other = cross_checks()
    performance = sounds["acting"]
    delivery = dict(
        status="passed",
        version="0.5",
        size=[WIDTH, HEIGHT],
        frames=LAST,
        duration=300,
        fps=FPS,
        actors={k: v for k, v in performance.items() if k != "performance"},
        levels=sounds["levels"],
        isolated=solos,
        unit_tests=read(REVIEW / "tests.json"),
        photography=source,
        continuity=table,
        media=videos,
        **other,
    )
    demand(delivery["unit_tests"]["ok"], "Project tests")
    save(REVIEW / "qc.json", delivery)
    print("All six editions of the video checked. 7,200 original frame positions, 47 performances.")


if __name__ == "__main__":
    if "--media" in sys.argv:
        media_tests()
    elif "--desk" in sys.argv:
        print(desk_mix(REVIEW)["rendered_audio"])
    else:
        main()
