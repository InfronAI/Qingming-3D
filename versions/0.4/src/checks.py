"""Verification of the finished release, using the file streams that play.

Geometry and instantaneous exposure tests are independent of video encoding.
The bridge has its own clock. Within the long version its hull frames come
from exactly the same lossless negative as in the 70-second restoration.
"""

import argparse
from fractions import Fraction
from pathlib import Path
import json, math, subprocess as sp, tempfile

import cv2
import numpy as np
import soundfile as sf

from production import REVIEW, OUTPUT, WORK, demand, sha, save
from negatives import read, sequence, COMPLETE
from story import FILM, NEW, ACTS, LENGTH, LAST, HEIGHT, WIDTH, FPS, ROOT
from printing import WEB, MASTER, TRACK, SPACE
from assembly import META, check_audio, SCORE, same_bridge, short_print, cues
from audio.mix import measured
import deliver as lab

cv2.setNumThreads(1)
PROOF = REVIEW / "oars-in-motion.mp4"
SHORT = REVIEW / "restoration-check.json"
CINEMA = REVIEW / "cinema.json"
DURATION = 70
DIM = (540, 270)


def compare_oars():
    # QA the proof itself. Each slow frame must resolve to the same image
    # as one of the 96 original frames, independent of the type below it.
    info = lab.probe(PROOF)
    demand(int(info["streams"][0]["nb_frames"]) == 528, PROOF)
    demand(
        all(float(s["duration"]) == 22 for s in info["streams"]), "Stale chapter track"
    )
    demand(
        [
            (int(float(c["start_time"])), int(float(c["end_time"])))
            for c in info["chapters"]
        ]
        == [(0, 4), (4, 20), (20, 22)],
        "Compare timing",
    )
    proof = []
    checks = []
    for i, frame in enumerate(lab.movie_frames(PROOF, 540, 257)):
        inner = frame[29:230, 6:-6]
        if i < 96:
            proof.append(inner.copy())
        else:
            checks.append(cv2.PSNR(proof[(i - 96) // 4 if i < 480 else 57], inner))
    demand(
        len(checks) == 432 and min(checks) > 38.0, "Off-by-one in the oar demonstration"
    )
    data = {
        "proof_sha256": sha(PROOF),
        "proof_seconds": 22,
        "proof_slow_psnr": round(min(checks), 3),
        "proof_frames": 528,
        "demo_source_frame": 298,
        "demo_freeze_frame": FILM["hull"].first + 57,
        "fps": FPS,
    }
    hull = FILM["hull"]
    for stage in ["before", "after"]:
        angles = read(REVIEW / f"angles-{stage}.json")
        sweeps = read(REVIEW / f"sweeps-{stage}.json")
        demand(
            len(sweeps) == 4 and all(r["frames"] == DURATION * FPS for r in sweeps),
            sweeps,
        )
        data[stage] = dict(
            sweeps=len(sweeps),
            frames=DURATION * FPS,
            max_turn_degrees=round(
                math.degrees(max(r["max_turn_rad"] for r in sweeps)), 5
            ),
            max_tip_error_m=max(r["max_tip_error_m"] for r in sweeps),
            max_handle_error_m=max(r["max_handle_error_m"] for r in sweeps),
            outside_5cm=len({f for r in sweeps for f in r["tip_over_5cm"]}),
            in_frame=[
                dict(
                    f,
                    feature_frame=hull.first + f["frame"] - hull.origin,
                    feature_second=hull.start + f["second"] - (hull.origin - 1) / FPS,
                )
                for f in angles
                if hull.origin <= f["frame"] < hull.origin + hull.count
            ],
        )
    demand(
        data["after"]["max_tip_error_m"] < 0.000005
        and data["after"]["max_turn_degrees"] < 8.0,
        "Oar motion outside the authored path",
    )
    demand(data["after"]["outside_5cm"] == 0, "Oar off its trajectory")
    demand(
        len(data["after"]["in_frame"]) == len(data["before"]["in_frame"]) > 0,
        "Repaired frames",
    )
    return data


def short_check():
    # The independent short copy has 16 chapters and a nine-part soundtrack.
    restore = read(REVIEW / "restored.json")
    paths = [lab.MOVIE, lab.MASTER]
    for p, row in zip(paths, restore["files"], strict=True):
        demand(sha(p) == row["sha256"] and row["chapters"] == 16, p)
        demand(
            all(
                abs(float(s["duration"]) - 70) < 0.001 for s in lab.probe(p)["streams"]
            ),
            p,
        )
    data = compare_oars()
    print(
        "OARS",
        data["before"]["outside_5cm"],
        "->",
        data["after"]["outside_5cm"],
        flush=True,
    )
    result = lab.compare()
    demand(len(result["frames"]) == DURATION * FPS, lab.MOVIE)
    data.update(files=restore["files"], frames=DURATION * FPS, comparison=result)
    save(SHORT, data)
    print(
        "SHORT",
        data["frames"],
        "frames, minimum RGB PSNR",
        min(r["psnr_min"] for r in result["shots"]),
        flush=True,
    )
    return data


def structure(path, size=(WIDTH, HEIGHT)):
    doc = lab.probe(path)
    v, a = doc["streams"][:2]
    web = path.suffix == ".mp4"
    demand(Fraction(v["avg_frame_rate"]) == FPS == Fraction(v["r_frame_rate"]), path)
    demand(
        int(v["nb_frames"]) == LAST and [v["width"], v["height"]] == list(size),
        path,
    )
    demand(v["pix_fmt"] == ("yuv420p" if web else "yuv422p10le"), v["pix_fmt"])
    demand(v["codec_name"] == ("h264" if web else "prores"), v["codec_name"])
    demand(v["profile"] == ("High" if web else "HQ"), v["profile"])
    demand(
        v["color_primaries"] == v["color_space"] == "bt709"
        and v["color_transfer"] == SPACE,
        "Color tags " + path.name,
    )
    demand(
        a["sample_rate"] == "48000"
        and a["channels"] == 2
        and a["codec_name"] == ("aac" if web else "pcm_s24le"),
        path,
    )
    demand(
        all(
            abs(float(c["duration"]) - LENGTH) < 0.0001
            for c in [*doc["streams"], doc["format"]]
        ),
        path,
    )
    chapters = []
    for i, (entry, (title, en, at)) in enumerate(
        zip(doc["chapters"], ACTS, strict=True)
    ):
        end = ACTS[i + 1][2] if i + 1 < len(ACTS) else LENGTH
        demand(
            abs(float(entry["start_time"]) - at) < 1e-4
            and abs(float(entry["end_time"]) - end) < 1e-4,
            entry,
        )
        demand(entry["tags"]["title"] == f"{i + 1:02}  " + title, entry)
        chapters.append(dict(name=title, start=at, end=end))
    with path.open("rb") as f:
        head = f.read(1 << 20)
    demand(
        0 < head.find(b"moov")
        and (b"mdat" not in head or head.find(b"moov") < head.find(b"mdat")),
        "Progressive playback " + path.name,
    )
    packets = json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_packets",
                "-show_entries",
                "packet=pts,dts,flags",
                "-of",
                "json",
                str(path),
            ]
        )
    )["packets"]
    pts = [Fraction(v["time_base"]) * int(r["pts"]) * FPS for r in packets]
    dts = [int(r["dts"]) for r in packets]
    demand(
        sorted(pts) == list(range(LAST)) and dts == sorted(set(dts)),
        path.name + " timestamp",
    )
    keys = {int(p) + 1 for p, r in zip(pts, packets) if "K" in r["flags"]}
    demand({s.first for s in FILM.values()} <= keys, "Seeking into a shot " + path.name)
    return dict(
        sha256=sha(path),
        bytes=path.stat().st_size,
        seconds=LENGTH,
        frames=LAST,
        dimensions=list(size),
        fps=FPS,
        pixels=v["pix_fmt"],
        video=v["codec_name"],
        profile=v["profile"],
        color=[v["color_space"], v["color_transfer"], v["color_primaries"]],
        rate=int(v["bit_rate"]),
        audio=a["codec_name"],
        chapters=chapters,
        keyframes=len(keys),
        synchronous_cuts=len(FILM),
    )


def sound(path):
    # Read in two-second blocks. This keeps memory bounded on a machine
    # rendering the next scene in parallel, and tests both channels.
    with tempfile.TemporaryDirectory(dir=WORK) as scratch:
        temp = Path(scratch) / "decoded.wav"
        sp.run(
            [
                *lab.COMMON,
                "-xerror",
                "-threads",
                "1",
                "-i",
                str(path),
                "-map",
                "0:a:0",
                "-vn",
                "-c:a",
                "pcm_s24le",
                str(temp),
            ],
            check=True,
        )
        energy = measured(temp)
        peak = 0.0
        xx = np.zeros(2)
        xy = xx.copy()
        yy = xx.copy()
        with sf.SoundFile(TRACK) as source, sf.SoundFile(temp) as decoded:
            demand(
                len(source) == LENGTH * 48000
                and len(source) <= len(decoded) < len(source) + 1024,
                path,
            )
            demand(
                decoded.samplerate == source.samplerate == 48000
                and decoded.channels == source.channels == 2,
                path,
            )
            samples = len(decoded)
            for x in source.blocks(blocksize=96000, dtype="float64"):
                y = decoded.read(len(x), dtype="float64")
                peak = max(peak, float(np.max(np.abs(x - y))))
                xx += np.einsum("ij,ij->j", x, x)
                xy += np.einsum("ij,ij->j", x, y)
                yy += np.einsum("ij,ij->j", y, y)
        rho = xy / np.sqrt(xx * yy)
        if path.suffix == ".mov":
            demand(peak == 0.0, "Master soundtrack changed")
        else:
            demand(min(rho) > 0.99, "Audio misalignment")
        demand(abs(energy["i"] + 17.5) < 0.85 and energy["tp"] < -0.25, energy)
        return dict(
            samples=samples,
            sample_rate=48000,
            channels=2,
            max_error=peak,
            correlation=rho.tolist(),
            measured=energy,
        )


def short_report(full=False):
    if full or not SHORT.is_file():
        return short_check()
    data = read(SHORT)
    demand(sha(PROOF) == data["proof_sha256"], "Comparison film changed")
    for file, tag in zip((lab.MOVIE, lab.MASTER), data["files"], strict=True):
        demand(sha(file) == tag["sha256"], file)
    return data


def print_map(meta):
    book=read(REVIEW/'print-Qingming.json')
    demand(book['rate']==FPS and book['frames']==LAST and book['seconds']==LENGTH,'Feature')
    demand(book['audio_sha256']==sha(TRACK) and book['previous_frame_weight']==0,'Sound or shutter')
    for cut,exposure in zip(book['cuts'],sequence(),strict=True):
        s=exposure.shot
        demand((cut['slug'],cut['head'],cut['tail'])==(s.slug,s.first,s.last),s.slug)
        demand((ROOT/cut['source']).resolve()==s.ledger.resolve(),s.ledger)
    match=same_bridge(book,short_print())
    demand(match==meta['bridge'],'Bridge timing')
    with sf.SoundFile(TRACK) as feature, sf.SoundFile(lab.WAV) as short:
        start=FILM['reach'].start
        short.seek(48000)
        feature.seek((start+1)*48000)
        count=67*48000
        x=feature.read(count,dtype='int32')
        y=short.read(count,dtype='int32')
        demand(len(x)==count and np.array_equal(x,y),'Insert PCM')
    match['pcm_samples']=count
    match['pcm_interval']=[start+1,start+68]
    for lang,track in cues().items():
        demand(len(track)==(len(ACTS) if lang=='chapters' else len(FILM)),lang)
        for fmt in ('vtt','srt'):
            if fmt=='srt' and lang=='chapters':continue
            f=OUTPUT/f'captions/Qingming.{lang}.{fmt}'
            demand(sha(f)==meta['captions'][f.name],f)
    return match

def picture():
    """Decode entire streams including all transitions. A new exposure
    must exist at each time, including where the composition is still.
    The master supplies the second independent encode of the same images.
    """
    import hashlib
    w,h=DIM
    cuts={s.first for s in FILM.values()}
    prev=[None,None]
    seen=[set(),set()]
    frames=[]
    plates=zip(lab.movie_frames(WEB,w,h),lab.movie_frames(MASTER,w,h),strict=True)
    for n,pair in enumerate(plates,1):
        diffs=[]
        for i,colour in enumerate(pair):
            y=cv2.cvtColor(colour,cv2.COLOR_RGB2GRAY)
            digest=hashlib.blake2s(y,digest_size=16).digest()
            demand(digest not in seen[i],('Repeated frame',n,i))
            seen[i].add(digest)
            change=cv2.norm(y,prev[i],cv2.NORM_L1)/(w*h) if prev[i] is not None else None
            diffs.append(change)
            prev[i]=y
        mean,contrast=cv2.meanStdDev(y)
        lum=float(mean[0,0])
        sig=float(contrast[0,0])
        demand(2<lum<253 and sig>3,f'Empty picture {n}')
        error=cv2.PSNR(pair[0],pair[1])
        demand(error>32.,f'Check alignment at {n}, PSNR {error:.2f}')
        frames.append(dict(frame=n,cut=n in cuts,y=round(lum,3),contrast=round(sig,3),
          change=round(diffs[1],6) if n>1 else None,web_change=round(diffs[0],6) if n>1 else None,
          psnr=round(error,3)))
        if n%720==0:print('PICTURE',n,'/',LAST,flush=True)
    demand(len(frames)==LAST,'Missing exposures')
    records=[]
    for s in FILM.values():
        selected=frames[s.first-1:s.last]
        vals=np.array([r['change'] for r in selected[1:]])
        m=np.median(vals)
        k=int(np.argmax(vals))
        flicker=[]
        for i,row in enumerate(selected[2:-2],2):
            local=np.median(vals[max(0,i-8):min(len(vals),i+7)])
            if row['change']>max(4.5,3.36*local):
                flicker.append(row['frame'])
        records.append(dict(slug=s.slug,first=s.first,last=s.last,maximum_delta=float(vals[k]),
                          minimum_delta=float(vals.min()),median_delta=round(float(m),5),
                          peak_at=selected[k+1]['frame'],cut_delta=selected[0]['change'],inspect=flicker,
                          minimum_psnr=min(r['psnr'] for r in selected)))
    save(REVIEW/'frames.json',frames)
    return dict(proxy=DIM,frames=LAST,distinct=[len(k) for k in seen],shots=records,
                frame_log_sha256=sha(REVIEW/'frames.json'),minimum_psnr=min(v['psnr'] for v in frames))

def verify(full=False):
    data=read(META)
    demand(data['source']==sha(COMPLETE) and data['score']==sha(SCORE),META)
    check_audio()
    demand(len(read(COMPLETE)['takes'])==len(FILM),'Frames')
    report=print_map(data)
    outputs={}
    for path in (WEB,MASTER):
        stream=structure(path)
        demand(stream['sha256']==data['movies'][path.name],path)
        print('TIMING',path.name,stream['frames'],stream['keyframes'],flush=True)
        stream['sound']=sound(path)
        print('SOUND',path.name,stream['sound']['measured'],flush=True)
        outputs[path.name]=stream
    exact=picture()
    print('DECODED',exact['distinct'],exact['minimum_psnr'],flush=True)
    if full or PROOF.is_file():
        demo=short_report(full)
        report.update(proof=sha(SHORT),max_tip_error_m=demo['after']['max_tip_error_m'])
    save(CINEMA,dict(clips=outputs,picture=exact,bridge=report))
    return exact

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=['films','all','proof','study'],nargs='?',default='films')
    kind=parser.parse_args().mode
    if kind=='study':
        print(short_print()['web_sha256'],flush=True)
        print(check_audio()['measure'],flush=True)
    elif kind=='proof':short_check()
    else:verify(kind=='all')

