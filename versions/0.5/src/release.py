"""Check the connection between the published pages, the sampled frames and
their original sources, then write portable SHA-256 manifests for ./project."""

from functools import lru_cache
from production import ROOT, OUTPUT, REVIEW, demand, sha, save, publish, active
from negatives import read, COMPLETE, take, BRIDGE, sequence
from story import FILM, ACTS, NEW, LAST, LENGTH, OFFSET, FPS
from screening import INDEX, CHECK, select_media
from printing import WEB, MASTER, TRACK, grade_key
from small_print import DEST, REPORT as TRANSFER
from companion import REPORT as PARALLEL, BOOK, verify as verify_parallel
import deliver as lab

digest = lru_cache(None)(sha)


def basis():
    """Record exactly which part of the former edition has been retained."""
    from production import sources

    base = ROOT.parent / "0.2"
    original = base / "edit.json"
    demand(digest(original) == digest(ROOT / "edit.json"), "Different bridge cut list")
    inputs = sources()
    scene = read(REVIEW / "scene.json")
    demand(
        scene["inputs"] == inputs and scene["sha256"] == digest(BRIDGE),
        "Bridge source changed",
    )
    changes = [
        name
        for name, value in inputs.items()
        if not (base / name).is_file() or digest(base / name) != value
    ]
    return dict(
        original="0.2",
        restoration=scene["version"],
        edit=digest(original),
        scene=scene["sha256"],
        source_changes=changes,
        first=FILM["reach"].first,
        last=FILM["part"].last,
    )


def movement():
    data = read(REVIEW / "movement.json")
    fov = read(REVIEW / "field-of-view.json")
    demand(set(data) == set(NEW) | {"bridge"}, "Set audit")
    code = digest(ROOT / "src/motion_check.py")
    for key, row in data.items():
        scene = BRIDGE if key == "bridge" else FILM[key].path
        demand(row["key"] == [digest(scene), code], "Stale movement review " + key)
        if key != "bridge":
            doc = read(REVIEW / "sets" / (key + ".json"))
            demand(
                not doc["external"]
                and doc["frames"] == FILM[key].count
                and doc["sha256"] == digest(scene),
                key,
            )
            demand(not row["flags"], "Inspect motion " + key)
    demand(fov["source"] == digest(BRIDGE), "Field of view")
    for entry, flag in zip(fov["items"], data["bridge"]["flags"], strict=True):
        demand(
            entry["name"] == flag["name"]
            and entry["frames"][2]["plate"] == flag["change"][1],
            flag["name"],
        )
        demand(all(r["offscreen"] or r["hidden"] for r in entry["frames"]), entry)
    return dict(
        sets=len(data),
        tracks=sum(s["animated"] for s in data.values()),
        rotations=sum(s["rotation_tracks"] for s in data.values()),
        offscreen=len(fov["items"]),
        visible_flags=0,
    )


def reading():
    from folio import text_shots
    from scrollbook import window
    from margins import MARGINS
    from assembly import cues
    from parallel_text import LINES
    import csv

    scenes = read(REVIEW / "cart-motion.json")
    demand(scenes["code"] == digest(ROOT / "src/traction.py"), "Traction audit")
    demand(scenes["score"] == digest(REVIEW / "score.json"), "Foley audit")
    demand(
        scenes["frames"] == FILM["balcony"].last - FILM["landing"].first + 1
        and len(scenes["carts"]) == 2
        and scenes["audio"]["hooves"] == 74,
        "Two barrows",
    )
    for slug in ("landing", "barrow", "inn", "balcony"):
        demand(
            digest(FILM[slug].path) == scenes["scenes"][slug], "Changed scene " + slug
        )
    for cart in scenes["carts"]:
        demand(
            cart["max_tread_slip"] < 0.0001
            and cart["max_crossbar_error"] < 0.011
            and cart["max_harness_error"] < 0.012,
            "Trace at harness",
        )
    cuts = read(REVIEW / "feature-cut.json")
    with (OUTPUT / "shots.csv").open(encoding="utf-8-sig", newline="") as stream:
        table = list(csv.DictReader(stream))
    notes = cues()["zh-Hans"]
    cards = read(REVIEW / "scroll.json")
    for s, focus, line, meta, caption in zip(
        FILM.values(), text_shots(), table, cuts, notes, strict=True
    ):
        slug = s.slug
        refs = focus["refs"]
        demand(line["代号"] == meta["slug"] == focus["slug"] == slug, "Shot order")
        demand(
            refs[0] == "S01" and line["参考编号"].split() == meta["reference"] == refs,
            "Refresh ./make lists, references changed at " + slug,
        )
        demand(cards["windows"][slug] == meta["region"] == window(slug), slug)
        demand(
            line["动作"] == s.note == caption[2] == meta["action"], "Caption " + slug
        )
        demand(
            meta["visible"] == focus["view"] == line["画面可见"] == MARGINS[slug][0]
            and meta["added"] == focus["added"] == line["动画补足"] == MARGINS[slug][1],
            slug,
        )
        demand(slug in LINES and all(LINES[slug]), "Companion " + slug)
    return dict(
        song=len(table), carts=scenes["frames"], contacts=scenes["audio"]["hooves"]
    )


def composition():
    from assembly import check_audio, short_print, same_bridge
    from overcrank import HighSpeed
    from contact_prints import frame
    from scrollbook import SOURCE, window
    from oar_pixels import verify
    from exhibition import verify_presented

    verify_parallel()
    movie = select_media()
    demand(movie == WEB, "Viewer")
    book = read(INDEX)
    record = read(COMPLETE)
    demand(
        book["source"] == digest(COMPLETE) and record["distinct"] == LAST,
        "Exposure records",
    )
    pages = read(REVIEW / "print-Qingming.json")
    demand(
        pages["key"]
        == grade_key(sequence(), TRACK, digest(OUTPUT / "Qingming.ffmeta")),
        "Grade inputs",
    )
    demand(same_bridge(pages, short_print()) == book["bridge"], "Insert")
    check_audio()
    HighSpeed().verify()
    for s in FILM.values():
        meta = take(s.slug).verify()
        demand(record["takes"][s.slug]["sha256"] == meta["sha256"], s.slug)
    for file in ["stills", "scroll", "sequence"]:
        data = read(REVIEW / (file + ".json"))
        for name, check in data["files"].items():
            path = (REVIEW / "scroll" if file == "scroll" else REVIEW) / name
            demand(digest(path) == check, path)
    scroll = read(REVIEW / "scroll.json")
    demand(
        digest(SOURCE) == scroll["source"]["sha256"]
        and scroll["windows"] == {k: window(k) for k in FILM},
        "Song handscroll",
    )
    pairs = read(REVIEW / "sequence.json")
    demand(
        pairs["stills"] == digest(REVIEW / "stills.json")
        and pairs["plates"] == digest(REVIEW / "scroll.json")
        and pairs["frames"] == {k: frame(k) for k in FILM},
        "Pair selection",
    )
    proof = read(REVIEW / "oar-match.json")
    demand(
        proof["proof"] == digest(REVIEW / "oars-in-motion.mp4")
        and proof["right"] == digest(WEB)
        and not proof["study"]
        and proof["from_second"] == FILM["hull"].start,
        "Oar movie",
    )
    six = read(REVIEW / "oar-six.json")
    demand(
        six["image"] == digest(REVIEW / "oar-six.jpg")
        and [e["feature"] - e["frame"] for e in six["records"]] == [OFFSET * FPS] * 6,
        "Six swings",
    )
    detail = read(REVIEW / "oar-detail.json")
    demand(
        detail["sha256"] == digest(REVIEW / "oar-detail.mp4")
        and detail["feature_span"] == [FILM["hull"].start, FILM["hull"].end]
        and detail["frames"] == detail["distinct"] == 384,
        "Oar detail",
    )
    verify()
    edges = read(REVIEW / "edges.json")["files"]
    for file in (WEB, MASTER):
        series = edges[file.name]
        demand(
            series["sha256"] == digest(file)
            and series["pairs"] == LAST - len(FILM)
            and len(series["low_motion"]) + series["sampled"] == series["pairs"]
            and not series["inspect"],
            file,
        )
    edits = read(REVIEW / "edits.json")
    demand(
        edits["source"] == digest(WEB) and len(edits["sheets"]) == len(ACTS),
        "Reprint cuts",
    )
    for page in edits["sheets"]:
        demand(digest(REVIEW / page["file"]) == page["sha256"], page["file"])
    scans = read(REVIEW / "oar-registration.json")
    demand(scans["angles"] == digest(REVIEW / "angles-before.json"), "Angular trace")
    for name, path in [("short", lab.MOVIE), ("feature", WEB)]:
        v = scans[name]
        demand(
            v["source"] == digest(path)
            and v["frames"] == len(v["checks"]) == 101
            and v["worst_ratio"] < 0.5,
            path,
        )
    guide = read(REVIEW / "screening.json")
    demand(
        guide["page"] == digest(ROOT / "index.html")
        and guide["poster"] == digest(REVIEW / "cover.jpg")
        and guide["source"] == digest(REVIEW / "scroll.json")
        and guide["stills"] == digest(REVIEW / "stills.json"),
        "Refresh projection",
    )
    run = read(REVIEW / "playback.json")
    for k, file in dict(
        screen=ROOT / "index.html",
        models=ROOT / "studio/index.html",
        research=ROOT / "research/index.html",
        cinema=CHECK,
        source=INDEX,
        book=PARALLEL,
    ).items():
        demand(run[k] == digest(file), file)
    demand(
        set(run["browsers"])
        == {
            b + "-" + s
            for b in ("chromium", "webkit")
            for s in ("atlas", "studio", "screening", "oar")
        },
        "Browser review",
    )
    native = {row["file"]: len(row["samples"]) for row in run["native"]}
    demand(
        len(native) == 8
        and all(
            native[str(p.relative_to(ROOT))] >= len(FILM) * 2
            for p in (WEB, MASTER, DEST, BOOK)
        ),
        "Native review",
    )
    return dict(
        frames=LAST,
        seconds=LENGTH,
        rate=FPS,
        shots=len(FILM),
        chapters=ACTS,
        restored=book["bridge"],
        basis=basis(),
        movement=movement(),
        reading=reading(),
        native=native,
        presented_per_browser=verify_presented(),
        manifests={
            p.name: digest(p)
            for p in [
                INDEX,
                CHECK,
                COMPLETE,
                TRANSFER,
                PARALLEL,
                REVIEW / "playback.json",
                REVIEW / "presented.json",
                REVIEW / "cart-motion.json",
                REVIEW / "feature-cut.json",
                REVIEW / "oar-registration.json",
                REVIEW / "oar-pixels.json",
                REVIEW / "sequence.json",
                REVIEW / "edges.json",
                REVIEW / "edits.json",
                REVIEW / "score.json",
            ]
        },
    )


def choose(home):
    for p in sorted(home.rglob("*")):
        if (
            p.name.startswith(".")
            or p.name == "SHA256SUMS"
            or "__pycache__" in p.parts
            or p.suffix in (".pyc", ".blend1")
        ):
            continue
        if p.is_file() and not p.is_symlink():
            yield p


def manifest(target, base, items):
    paths = sorted(set(items))
    for p in paths:
        demand(p.is_file() and not p.is_symlink() and p != target, p)
    publish(target, "".join(f"{digest(f)}  {f.relative_to(base)}\n" for f in paths))
    print(target.relative_to(ROOT), len(paths), "files", flush=True)


def release():
    active()
    report = composition()
    version = ROOT / "version.json"
    meta = read(version)
    demand(meta["id"] == "0.4", "Name the new edition before publication")
    meta.update(
        description="城外小桥后，一队驴驮着货物走来。沿汴河看脚夫卸货、漕船落桅过虹桥，再穿过城门，走进汴京街市。",
        entry="index.html",
        movie=str(WEB.relative_to(ROOT)),
        poster="review/cover.jpg",
        specs="5 分钟　·　2160 × 1080　·　24 帧/秒",
    )
    save(REVIEW / "release.json", report)
    out = OUTPUT / "SHA256SUMS"
    manifest(out, OUTPUT, choose(OUTPUT))
    save(version, meta)
    projects = [ROOT / "index.html", version, out]
    for entry in sorted(
        set(meta["source"] + ["scenes", "studio", "review", "research"])
    ):
        path = ROOT / entry
        projects.extend(choose(path) if path.is_dir() else [path])
    manifest(REVIEW / "SHA256SUMS", ROOT, projects)


if __name__ == "__main__":
    release()
