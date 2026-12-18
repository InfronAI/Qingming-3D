"""Build a local viewing copy from a checked film or the marked storyboard."""

import subprocess as sp
import tempfile
from html import escape
from pathlib import Path

from deliver import (
    COMMON,
    MASTER,
    MOVIE,
    WAV,
    captions,
    check_sound,
    edit_lists,
    probe,
    subs,
)
from folio import decisions, read, render_page
from production import (
    CUTS,
    EDITION,
    FPS,
    HEIGHT,
    LAST,
    LENGTH,
    OUTPUT,
    REVIEW,
    ROOT,
    SCENE,
    WIDTH,
    WORK,
    demand,
    publish,
    save,
    scene_key,
    sha,
)

PROGRESS = REVIEW / "progress"
SAMPLE = PROGRESS / "reach.mp4"
BOARD = PROGRESS / "storyboard.mp4"
PAGES = REVIEW / "pages"


def local(path):
    return path.relative_to(ROOT).as_posix()


def select_media(mix):
    """Never promote partial encodes or the editorial proof to feature status."""
    if MOVIE.exists() or MASTER.exists() or EDITION.get("movie"):
        from dailies import signature

        post = read(REVIEW / "post.json")
        audit = read(REVIEW / "cinema.json")
        inputs = post["input"]
        demand(
            inputs["scene_key"] == audit["scene"] == scene_key()
            and inputs["grade_key"] == signature()
            and inputs["encoder"] == sha(ROOT / "src/deliver.py")
            and inputs["mix"] == mix["mix_sha256"]
            and len(audit["comparison"]["frames"]) == LAST,
            "成片与制作记录不符，请重新执行 ./make assemble",
        )
        for path in (MOVIE, MASTER):
            demand(
                path.is_file()
                and sha(path)
                == audit["files"][path.name]["sha256"]
                == post["sha256"][path.name],
                f"成片校验失败 {path}",
            )
        return MOVIE
    proof = read(REVIEW / "storyboard.json")
    demand(
        proof["scene"] == scene_key()
        and proof["audio"] == mix["mix_sha256"]
        and proof["sample"] == sha(SAMPLE)
        and proof["animated"] == CUTS["reach"][1]
        and proof["sha256"] == sha(BOARD),
        "分镜或试片与制作记录不符",
    )
    return BOARD


def images(movie, shots):
    """Extract chapter pictures at the editor's selected frame numbers."""
    select = "+".join(f"eq(n\\,{s['frame'] - 1})" for s in shots)
    vf = (
        "select=" + select + ",scale=1080:540:flags=lanczos:in_range=tv:"
        "in_color_matrix=bt709:out_range=pc:out_color_matrix=bt601,format=yuvj444p"
    )
    PAGES.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        sp.run(
            [
                *COMMON,
                "-xerror",
                "-threads",
                "2",
                "-i",
                movie,
                "-an",
                "-filter_threads",
                "1",
                "-vf",
                vf,
                "-fps_mode",
                "vfr",
                "-threads:v",
                "1",
                "-q:v",
                "2",
                str(Path(tmp) / "%02d.jpg"),
            ],
            check=True,
        )
        files = sorted(Path(tmp).glob("*.jpg"))
        demand(len(files) == len(shots), "剧照数量与分镜不符")
        for photo, shot in zip(files, shots, strict=True):
            target = PAGES / (shot["slug"] + ".jpg")
            photo.replace(target)
            shot["picture"] = local(target)


def files_in(path):
    if path.is_file():
        yield path
    else:
        for p in path.rglob("*"):
            if (
                p.is_file()
                and not any(
                    part.startswith(".") or part == "__pycache__"
                    for part in p.relative_to(path).parts
                )
                and p.suffix != ".pyc"
                and ".partial." not in p.name
            ):
                yield p


def checksums(dest, base, paths):
    files = {p for root in paths for p in files_in(root)}
    lines = []
    for p in sorted(files - {dest}):
        demand(not p.is_symlink() and p.resolve().is_relative_to(base), p)
        lines.append(f"{sha(p)}  {p.relative_to(base).as_posix()}\n")
    publish(dest, "".join(lines))
    print("已写入", local(dest), len(lines), "项")


def publish_screening():
    mix = check_sound()
    video = select_media(mix)
    final = video == MOVIE
    doc = probe(video)
    stream, audio = doc["streams"][:2]
    demand(
        int(stream["nb_frames"]) == LAST
        and stream["avg_frame_rate"] == f"{FPS}/1"
        and audio["channels"] == 2
        and abs(float(audio["duration"]) - LENGTH) < 0.001,
        "放映画面与声轨长度不一致",
    )
    shots = decisions()[1]
    for chapter, shot in zip(doc["chapters"], shots, strict=True):
        demand(
            float(chapter["start_time"]) == shot["start"]
            and float(chapter["end_time"]) == shot["end"],
            shot["slug"],
        )
    for page in ("studio/index.html", "research/index.html"):
        demand((ROOT / page).is_file(), f"请先生成 {page}")
    captions()
    edit_lists()
    images(video, shots)
    poster = next(s["picture"] for s in shots if s["slug"] == "scroll")
    data = {
        "shots": shots,
        "fps": FPS,
        "length": LENGTH,
        "cues": subs(),
        "final": final,
    }
    entry = ROOT / "index.html"
    if final:
        label = "正片"
        detail = f"{LENGTH} 秒　·　{WIDTH} × {HEIGHT}　·　{FPS} 帧/秒"
        extra = f'<a href="{local(MASTER)}" download>ProRes 422 HQ 母版 ↓</a>'
        specs = detail
    else:
        label = "有声分镜"
        seconds = CUTS["reach"][1] // FPS
        detail = f"前 {seconds} 秒为动画样片，后 {LENGTH - seconds} 秒为试渲定帧。"
        extra = f'<a href="{local(SAMPLE)}" download>首镜样片 · {seconds} 秒 ↓</a>'
        specs = f"{seconds} 秒动态样片 · {LENGTH} 秒有声分镜"
    stems = "".join(
        f'<a href="output/audio/{escape(t["file"])}" download>'
        f'<span class="mono">{i:02}</span> {escape(t["title"])} ↓</a>'
        for i, t in enumerate(mix["tracks"], 1)
    )
    render_page(
        "screening",
        entry,
        data,
        video=local(video),
        poster=poster,
        label=label,
        detail=detail,
        extra=extra,
        stems=stems,
        music=escape(mix["name"]),
        seconds=str(LENGTH),
        wav=local(WAV),
        count=str(len(shots)),
    )
    meta = read(ROOT / "version.json")
    demand(meta == EDITION and meta["state"] == "work", "版本说明已更改")
    meta.update(
        entry=local(entry),
        poster=poster,
        specs=specs,
        movie=local(MOVIE) if final else None,
    )
    save(ROOT / "version.json", meta)
    checksums(OUTPUT / "SHA256SUMS", OUTPUT, [OUTPUT])
    package = [
        entry,
        ROOT / "version.json",
        ROOT / "research",
        ROOT / "studio",
        SCENE,
        PAGES,
        *REVIEW.glob("*.json"),
        *(ROOT / s for s in meta["source"]),
    ]
    if not final:
        package.extend([SAMPLE, BOARD])
    checksums(REVIEW / "SHA256SUMS", ROOT, package)
    catalog = ROOT.parents[1] / "project"
    if ROOT.parent.name == "versions" and catalog.is_file():
        sp.run([catalog, "verify", meta["id"], "--full"], check=True)
        sp.run([catalog, "page"], check=True)
