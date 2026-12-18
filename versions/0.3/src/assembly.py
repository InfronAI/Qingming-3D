"""Feature conform. Both MP4s and the ProRes master come from the camera
negative. In particular there is no second encode of the oar sequence.
"""

import argparse
import csv
import io
from pathlib import Path
import subprocess as sp

from production import (
    ROOT,
    REVIEW,
    WORK,
    OUTPUT,
    sha,
    demand,
    save,
    publish,
    active,
    exclusive,
)
from negatives import read, sequence, COMPLETE, validate
from story import FILM, NEW, RIVER, FPS, LENGTH, LAST, ACTS
from titles import Printing, tc, cue_time, captions, TEXT
from printing import WEB, CLEAN, MASTER, TRACK, print_roll, restore, ffmeta
from score import SCORE, STEMS, SR
import deliver as lab

OUTPUTS = (WEB, CLEAN, MASTER)
META = REVIEW / "conform.json"


def edit_lists():
    from folio import decisions

    evidence = {r["slug"]: " ".join(r["refs"]) for r in decisions()[1]}
    vtt = ["WEBVTT", ""]
    for i, (zh, en, t) in enumerate(ACTS):
        z = ACTS[i + 1][2] if i + 1 < len(ACTS) else LENGTH
        vtt += [
            f"{cue_time(t * FPS, '.')} --> {cue_time(z * FPS, '.')}",
            f"{i + 1:02}  {zh}",
            "",
        ]
    publish(TEXT / "Paper-Swallow.chapters.vtt", "\n".join(vtt) + "\n")
    for base in (False, True):
        clips = sequence(base)
        clip_name = "Rainbow-Bridge" if base else "Paper-Swallow"
        columns = [
            "镜",
            "章",
            "章节",
            "镜头",
            "代号",
            "起帧",
            "末帧",
            "入点",
            "出点（不含）",
            "时长（秒）",
            "场景",
            "场景起帧",
            "场景末帧",
            "画面",
            "画卷参考",
        ]
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(columns)
        lines = ["TITLE: " + clip_name.upper() + " 0.3", "FCM: NON-DROP FRAME", ""]
        comments = []
        for i, neg in enumerate(clips, 1):
            shot = neg.shot
            first = shot.origin if base else shot.first
            last = first + shot.count - 1
            a, b = tc(first - 1), tc(last)
            chapter = i if base else shot.chapter
            name = shot.title if base else ACTS[shot.chapter - 1][0]
            writer.writerow(
                [
                    i,
                    chapter,
                    name,
                    shot.title,
                    shot.slug,
                    first,
                    last,
                    a,
                    b,
                    shot.seconds,
                    neg.path.name,
                    shot.origin,
                    shot.origin + shot.count - 1,
                    shot.note,
                    evidence.get(shot.slug, ""),
                ]
            )
            reel = "BRIDGE" if base else "SWALLOW"
            lines += [
                f"{i:03d}  {reel:<8} V     C        {a} {b} {a} {b}",
                "* FROM CLIP NAME: " + clip_name + ".mov",
                "* COMMENT: " + shot.slug,
                "",
            ]
            comments.append(
                dict(
                    index=i,
                    name=shot.title,
                    slug=shot.slug,
                    chapter=chapter,
                    start=first,
                    end=last,
                    in_point=a,
                    out_point=b,
                    scene=neg.path.name,
                    local_frame=shot.origin,
                    seconds=shot.seconds,
                    action=shot.note,
                )
            )
        publish(
            OUTPUT / ("Rainbow-Bridge-shots.csv" if base else "shots.csv"),
            "\ufeff" + buf.getvalue(),
        )
        publish(OUTPUT / (clip_name + ".edl"), "\r\n".join(lines) + "\r\n")
        save(REVIEW / ("crossing-cut.json" if base else "feature-cut.json"), comments)
    from access import save_captions

    return {**captions(), **save_captions()}


def check_audio():
    score = read(SCORE)
    demand(
        score["mix_sha256"] == sha(TRACK) and score["frames"] == LAST,
        "Sound and picture",
    )
    demand(score["samples"] == LENGTH * SR and score["rate"] == SR, "Length of score")
    demand(
        score["automation"] == sha(ROOT / "src/score.py"),
        "Mastering automation changed",
    )
    demand(len(score["tracks"]) == 11, "Missing stem")
    for stem in score["tracks"]:
        path = STEMS / stem["file"]
        demand(sha(path) == stem["sha256"], path)
    return score


def conform(force=False):
    active()
    if not COMPLETE.is_file():
        validate()
    cuts = read(COMPLETE)
    demand(cuts["feature"] == cuts["distinct"] == LAST, "Missing exposures")
    for neg in sequence():
        key = neg.slug + ("-story" if neg.extra else "")
        demand(neg.verify()["sha256"] == cuts["takes"][key]["sha256"], neg.slug)
    score = check_audio()
    # Keep the bridge study and its independent score accessible.
    short = (
        read(REVIEW / "restored.json") if (REVIEW / "restored.json").is_file() else {}
    )
    if not all(f.is_file() for f in (lab.MOVIE, lab.MASTER)) or [
        sha(f) for f in (lab.MOVIE, lab.MASTER)
    ] != [s["sha256"] for s in short.get("files", [])]:
        restore(force)
    texts = edit_lists()
    # The story copy can play as-is on phones, without external fonts.
    # The companion print and master keep the same opening title but omit
    # the narrator's text to allow optional or translated captions.
    overlay = Printing(True)
    first = print_roll(False, WEB, None, TRACK, overlay, overlay.key, force)
    quiet = Printing(False)
    other = print_roll(False, CLEAN, MASTER, TRACK, quiet, quiet.key, force)
    demand(
        first["audio_sha256"] == other["audio_sha256"] == score["mix_sha256"],
        "Mix changed",
    )
    record = dict(
        frames=LAST,
        seconds=LENGTH,
        rate=FPS,
        shots=len(FILM),
        new=len(NEW),
        chapters=ACTS,
        titles=texts,
        source=sha(COMPLETE),
        score=sha(SCORE),
        movies={
            WEB.name: first["web_sha256"],
            CLEAN.name: other["web_sha256"],
            MASTER.name: other["master_sha256"],
        },
        captioned=WEB.name,
        screening=CLEAN.name,
        master=MASTER.name,
    )
    save(META, record)
    print(
        "CONFORM",
        LAST,
        "frames,",
        len(FILM),
        "cuts,",
        len(ACTS),
        "chapters",
        flush=True,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "mode", nargs="?", default="output", choices=["output", "lists", "again"]
    )
    args = parser.parse_args()
    with exclusive("conform"):
        if args.mode == "lists":
            edit_lists()
        else:
            conform(args.mode == "again")


if __name__ == "__main__":
    main()
