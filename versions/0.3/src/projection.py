"""Build the offline projection room and its frame-accurate filmstrip.
All public thumbnails are pulled from the clean delivery print. The private
rehearsal player is driven by the same edit list and can use the animatic.
"""

import argparse
import subprocess as sp
from html import escape
from pathlib import Path
import tempfile

from folio import render_page, decisions
from story import NEW, ROOT, FPS, LENGTH, LAST, ACTS
from production import demand, REVIEW, WORK, STILL, OUTPUT, save, sha
from negatives import read, sequence
from titles import lines
from access import accessible

PRINT = OUTPUT / "Paper-Swallow-Clean.mp4"
KEYART = REVIEW / "cover.jpg"
FIX = REVIEW / "oars-in-motion.mp4"
FOLDER = REVIEW / "stills"
PREVIS = WORK / "ui"
TEST = ROOT / ".screen-test.html"
STEM = REVIEW / "score.json"
CHOSEN = dict(
    zip(
        NEW,
        (
            38,
            89,
            57,
            79,
            41,
            61,
            78,
            52,
            121,
            84,
            90,
            28,
            63,
            48,
            61,
            96,
            73,
            53,
            54,
            76,
            45,
            56,
            55,
            54,
            54,
            56,
            83,
            37,
            52,
            53,
            62,
            71,
            45,
            96,
            37,
            89,
            62,
            89,
            87,
            74,
            85,
            96,
            58,
            81,
            65,
        ),
        strict=True,
    )
)


def relative(path):
    return str(path.relative_to(ROOT))


def rows(folder=FOLDER):
    # Bridge coverage uses a different clock. The six insets were matched
    # in Blender, with their local origins recorded by rail_check.py.
    on_bridge = read(REVIEW / "bridge-poses.json")
    refs = {r["slug"]: r for r in decisions()[1]}
    result = []
    for neg in sequence():
        s = neg.shot
        k = s.slug
        ref = refs.get(k)
        local = STILL[k] - s.origin + 1 if s.bridge else CHOSEN[k]
        demand(1 <= local <= s.count, s.slug)
        origin = (
            (s.origin - 1) / FPS if s.bridge else on_bridge.get(k, {}).get("offset")
        )
        if origin is not None:
            demand(0 <= origin <= 70 - s.seconds, s.slug)
        number = f"{s.order:02}"
        result.append(
            dict(
                slug=k,
                number=number,
                chapter=s.chapter,
                name=s.title,
                line=s.note,
                note=ref["note"] if ref else s.note,
                title=ref["title"] if ref else s.title,
                start=s.start,
                end=s.end,
                first=s.first,
                last=s.last,
                frame=s.first + local - 1,
                src=relative(neg.path),
                sourceStart=origin,
                picture=relative(folder / f"{number}-{k}.jpg"),
                **({key: ref[key] for key in ("stop", "place", "refs")} if ref else {}),
            )
        )
    demand(len(result) == 61 and result[-1]["last"] == LAST, "Incomplete reel")
    return result


def still(movie, t, output, width):
    sp.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-nostdin",
            "-v",
            "error",
            "-xerror",
            "-y",
            "-threads",
            "2",
            "-ss",
            f"{t:.8f}",
            "-i",
            str(movie),
            "-an",
            "-frames:v",
            "1",
            "-vf",
            f"scale={width}:-2:flags=lanczos,format=yuvj444p",
            "-q:v",
            "2",
            str(output),
        ],
        check=True,
    )
    demand(output.stat().st_size > 1024, output)


def pull(doc, movie, folder, preview):
    folder.mkdir(exist_ok=True, parents=True)
    register = (PREVIS if preview else REVIEW) / "stills.json"
    source = sha(movie)
    old = read(register) if register.exists() else {}
    shots = {}
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        for row in doc:
            dest = ROOT / row["picture"]
            frame = row["frame"]
            entry = old.get("pictures", {}).get(row["slug"], {})
            if (
                not dest.exists()
                or entry.get("sha256") != sha(dest)
                or entry.get("frame") != frame
                or old.get("source") != source
            ):
                file = Path(tmp) / dest.name
                still(movie, (frame - 1) / FPS, file, 540 if preview else 1080)
                file.replace(dest)
            shots[row["slug"]] = dict(
                file=row["picture"], frame=frame, sha256=sha(dest)
            )
    save(register, dict(source=source, fps=FPS, pictures=shots))


def screen(preview=False):
    from screening import select_media

    mov = PREVIS / "timing.mp4" if preview else select_media()
    dest = TEST if preview else ROOT / "index.html"
    strips = PREVIS / "stills" if preview else FOLDER
    info = read(STEM)
    doc = rows(strips)
    pull(doc, mov, strips, preview)
    from contact_prints import book

    book(preview)
    still(FIX, 21, REVIEW / "oar-proof.jpg", 1080)
    still(OUTPUT / "Rainbow-Bridge.mp4", 12.375, REVIEW / "hull.jpg", 1080)
    still(OUTPUT / "Rainbow-Bridge.mp4", 31.0, REVIEW / "short-poster.jpg", 1080)
    chapters = [
        dict(
            n=i + 1,
            name=zh,
            en=en,
            start=t,
            end=ACTS[i + 1][2] if i + 1 < len(ACTS) else LENGTH,
        )
        for i, (zh, en, t) in enumerate(ACTS)
    ]
    data = dict(
        shots=doc,
        fps=FPS,
        length=LENGTH,
        chapters=chapters,
        oars=[
            [r["frame"], r["sweep"]] for r in read(REVIEW / "oar-six.json")["records"]
        ]
        if (REVIEW / "oar-six.json").is_file()
        else [],
        cues=[[r.a / FPS, r.b / FPS, r.zh, r.en] for r in lines()],
        sounds=[[a / FPS, b / FPS, label] for a, b, label in accessible()],
    )
    stemlinks = "".join(
        f'<a href="output/stems/{escape(t["file"])}" download><span class="mono">{i:02}</span>　{escape(t["title"])} ↓</a>'
        for i, t in enumerate(info["tracks"], 1)
    )
    demand(len(info["tracks"]) == 11, "Missing track")
    render_page(
        "screening",
        dest,
        data,
        video=relative(mov),
        poster=relative(KEYART),
        music=escape(info["title"]),
        count=str(len(doc)),
        compact=(
            '<a href="output/Paper-Swallow-Share.mp4" download>分享版 · '
            + str(round((OUTPUT / "Paper-Swallow-Share.mp4").stat().st_size / 1.0e6))
            + " MB ↓</a>"
            if (OUTPUT / "Paper-Swallow-Share.mp4").is_file()
            else ""
        ),
        wav="output/Paper-Swallow.wav",
        stems=stemlinks,
        storyboard=relative((PREVIS if preview else REVIEW) / "story.jpg"),
        repairs="".join(
            f'<a href="review/{file}">{name} JPG ↗</a>'
            for file, name in [
                ("oar-six.jpg", "挥桨六帧对照"),
                ("repairs.jpg", "四处修复对照"),
                ("handwork.jpg", "裁布与补翅对照"),
                ("reunion-study.jpg", "大手和小手对照"),
            ]
            if (REVIEW / file).is_file()
        ),
        duration=f"{LENGTH // 60:02}:{LENGTH % 60:02}",
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("kind", choices=["film", "preview"], default="film", nargs="?")
    screen(cli.parse_args().kind == "preview")
