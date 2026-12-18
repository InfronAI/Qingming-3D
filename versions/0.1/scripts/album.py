"""Build an offline screening room. No network calls or file:// JSON requests."""

import argparse
from html import escape
import json
from math import degrees
from pathlib import Path

from PIL import Image

import stills
from compare import guide
from film import timeline, count, clip_count, offset, shotfile, settings

clips = ("city", "coin", "ducks")
titles = {s: t for s, _, t in timeline} | {"ducks": "双鸭戏水", "slowcoin": "铜钱慢镜"}
movies = {
    "master": "output/Bian-River.mp4",
    "old": "versions/edition-01/output/Bian-River.mp4",
    "pair": "output/Bian-River-comparison.mp4",
    "slowcoin": "output/slowcoin.mp4",
    "gray": "output/gray.mp4",
    "environment": "output/environment.mp4",
    **{key: f"output/{key}.mp4" for key in clips},
}
subtitles = json.loads(Path("assets/captions.json").read_text())
moments = json.loads(Path("assets/moments.json").read_text())
assert list(subtitles) == list(moments) == list(clip_count)


def cues(shots):
    start = 0
    rows = []
    for s in shots:
        previous = 0
        for begin, end, text in subtitles[s]:
            assert previous < begin < end <= clip_count[s] and text.strip()
            assert "<" not in text and "-->" not in text and "\n" not in text
            rows.append([start + begin - 1, start + end, text])
            previous = end
        start += clip_count[s]
    return rows


def stamp(frame):
    millis = round(1000 * frame / 24)
    secs, ms = divmod(millis, 1000)
    minutes, s = divmod(secs, 60)
    return f"00:{minutes:02d}:{s:02d}.{ms:03d}"


def webvtt(rows):
    items = ["WEBVTT"]
    for i, (start, end, text) in enumerate(rows, 1):
        items.append(f"{i}\n{stamp(start)} --> {stamp(end)}\n{text}")
    return "\n\n".join(items) + "\n\n"


def data():
    chapters = []
    for s, n in clip_count.items():
        note = (
            guide[s][0]
            if s in guide
            else {
                "ducks": "贴近水面，听两声鸭鸣，看喙尖的水珠落下，涟漪散开。",
                "slowcoin": "105 毫米镜头拍下落掌前后四分之一秒。约第 15 帧离手，第 43 帧落掌。此段无声。",
            }[s]
        )
        values = [k for k, _ in moments[s]]
        assert sorted(set(values)) == values and 1 <= min(values) <= max(values) <= n
        chapters.append(
            dict(
                id=s,
                name=titles[s],
                start=offset.get(s, 0) * 24,
                length=n,
                file=stills.photo(s).as_posix(),
                thumb=f"output/gallery/{s}.jpg",
                pick=stills.frames[s],
                note=note,
                moments=moments[s],
            )
        )
    captions = {"master": cues(count), **{s: cues([s]) for s in clips}}
    poses = json.loads(Path("review/cameras.json").read_text())["shots"]["city"]["poses_xyz_euler"]
    assert len(poses) == count["city"] and all(abs(p[4]) < 0.0001 for p in poses)
    route = [
        [
            round((x + 28) * 1000 / 56, 2),
            round((42 - y) * 1500 / 84, 2),
            round(z, 3),
            round(-degrees(rz), 2),
        ]
        for x, y, z, _, _, rz in poses
    ]
    stops = [entry[0] for entry in settings["bridge_path"]]
    return dict(
        chapters=chapters,
        mainCount=len(count),
        movies=movies,
        captions=captions,
        route=route,
        stops=stops,
    )


def details():
    yield Path("output/gallery/plan.jpg")
    for shot in ("coin", "ducks", "slowcoin"):
        for n, _ in moments[shot]:
            yield Path("output/gallery", f"{shot}-{n}.jpg")


def still_track(gallery, proof):
    with Image.open("renders/guide/overhead.png") as src:
        plan = src.convert("RGB").resize((768, 1152), Image.Resampling.LANCZOS)
        plan.save(gallery / "plan.jpg", quality=93, subsampling=0, optimize=True)
    for shot in ("coin", "ducks", "slowcoin"):
        for n, _ in moments[shot]:
            path = shotfile("draft" if proof else "final", shot, n)
            if proof and not path.is_file():
                path = shotfile("keys", shot, clip_count[shot] // 2)
            with Image.open(path) as src:
                still = src.convert("RGB").resize((448, 252), Image.Resampling.LANCZOS)
                still.save(gallery / f"{shot}-{n}.jpg", quality=92, subsampling=0, optimize=True)


def items(rows):
    for i, q in enumerate(rows, 1):
        name = escape(q["name"])
        yield (
            f'<button class="entry" data-shot="{q["id"]}" aria-label="{i:02d} {name}">'
            f'<img src="{q["thumb"]}" width="192" height="108" alt="">'
            f'<span><span class="number">{i:02d}</span>{name}</span>'
            f"<time>00:{q['start'] // 24:02d}</time></button>"
        )


def direct_links():
    # Native player and ordinary links remain available when scripting is disabled.
    labels = {
        "master": "精修版",
        "old": "初版",
        "pair": "两版对照",
        "gray": "虹桥灰模",
        "environment": "虹桥空景",
    }
    for key in (
        "master",
        "old",
        "pair",
        "city",
        "coin",
        "slowcoin",
        "ducks",
        "gray",
        "environment",
    ):
        path = movies[key]
        name = labels.get(key, titles.get(key))
        assert name
        yield f'<a href="{path}">{escape(name)}</a>'
    yield '<a href="output/Bian-River.zh-Hans.vtt" download>中文字幕</a>'


def direct_images(chapters):
    for row in chapters:
        name = escape(row["name"])
        yield (
            f'<a href="{row["file"]}"><img loading="lazy" width="720" height="405" '
            f'src="{row["thumb"]}" alt="">{name}</a>'
        )


def build(root=Path("."), proof=False):
    if not proof:
        stills.process()
    gallery = root / "output/gallery"
    gallery.mkdir(exist_ok=True, parents=True)
    payload = data()
    still_track(gallery, proof)
    for q in payload["chapters"]:
        s = q["id"]
        path = Path(q["file"])
        if proof:
            profile = "preview" if s == "city" else "draft"
            path = shotfile(profile, s, q["pick"])
            if not path.is_file():
                path = shotfile("keys", s, clip_count[s] // 2)
        with Image.open(path) as im:
            photo = im.convert("RGB")
            thumb = photo.resize((720, 405), Image.Resampling.LANCZOS)
            thumb.save(root / q["thumb"], quality=92, subsampling=0, optimize=True)
            if proof:
                (root / q["file"]).parent.mkdir(exist_ok=True)
                photo.save(root / q["file"])
            if s == "city":
                poster = photo.resize((1920, 1080), Image.Resampling.LANCZOS)
                poster.save(gallery / "cover.jpg", quality=94, subsampling=0, optimize=True)

    for k, rows in payload["captions"].items():
        path = (root / movies[k]).with_suffix(".zh-Hans.vtt")
        path.write_text(webvtt(rows), encoding="utf-8")
        assert all(b - a >= 24 for a, b, _ in rows)
    template = Path("scripts/screening.html").read_text(encoding="utf-8")
    for tag, value in {
        "DATA": json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace(
            "<", r"\u003c"
        ),
        "CHAPTERS": "\n".join(items(payload["chapters"][: len(count)])),
        "FILES": "\n".join(direct_links()),
        "STILLS": "\n".join(direct_images(payload["chapters"])),
        "STYLE": Path("scripts/screening.css").read_text(),
        "CODE": Path("scripts/screening.js").read_text(),
    }.items():
        marker = "<!--" + tag + "-->"
        assert template.count(marker) == 1
        template = template.replace(marker, value)
    if not proof:
        assert all((root / f).is_file() for f in movies.values())
    path = root / "index.html"
    path.write_text(template, encoding="utf-8")
    print("Screening room", path, "shots", len(count), "moments", sum(map(len, moments.values())))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--proof", action="store_true", help="Local layout check with proxies only")
    args = p.parse_args()
    build(Path("review/detail/player-lab") if args.proof else Path("."), args.proof)
