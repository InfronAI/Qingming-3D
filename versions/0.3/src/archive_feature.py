"""Package the reviewed edition in place. Does not archive, change current,
publish content to a service, or remove camera negatives.
"""

import subprocess as sp
from production import (
    REVIEW,
    ROOT,
    OUTPUT,
    EDITION,
    exclusive,
    publish,
    demand,
    save,
    sha,
    scene_key,
)
from story import FILM, NEW, LAST, FPS, WIDTH, HEIGHT
from screening import select_media, CHECK, INDEX
from negatives import read, BRIDGE, STORY_BRIDGE, extra_shots
from printing import WEB, CLEAN
from exhibition import RECEIPT
from overcrank import OUT, DOCUMENT, META
from small_print import REPORT as SHARING, DEST as SMALL, MAX_BYTES
from projection import KEYART, rows

VERSION = ROOT / "version.json"
PAGE = ROOT / "index.html"


def package_paths(entries):
    for item in entries:
        demand(item.exists() and not item.is_symlink(), item)
        for p in item.rglob("*") if item.is_dir() else [item]:
            if p.is_dir() or p.name in ("SHA256SUMS", ".DS_Store"):
                continue
            if any(
                t.startswith(".") or t == "__pycache__"
                for t in p.relative_to(ROOT).parts
            ):
                continue
            if p.suffix in (".pyc", ".blend1") or ".partial." in p.name:
                continue
            demand(
                p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(ROOT),
                p,
            )
            yield p


def checksums(path, base, entries):
    files = sorted(set(package_paths(entries)))
    demand(files and path not in files, path)
    lines = []
    for item in files:
        lines.append(sha(item) + "  " + item.relative_to(base).as_posix() + "\n")
    publish(path, "".join(lines))
    print(path.relative_to(ROOT), len(files), "files", flush=True)


def verify_stages():
    movement = read(REVIEW / "movement.json")
    wardrobe = read(REVIEW / "wardrobe.json")
    views = read(REVIEW / "sightlines.json")
    signal = read(REVIEW / "knocks.json")
    cue = read(REVIEW / "performance.json")
    mix = read(REVIEW / "score.json")
    demand(mix["marks_sha256"] == sha(REVIEW / "performance.json"), "Foley marks")
    demand(
        signal["source"] == mix["mix_sha256"] and signal == read(CHECK)["signal"],
        "Signal",
    )
    demand(views["feature"] == LAST and views["short"] == 1680, "Optics")
    demand(views["three_or_more_hits"] == 0, "Inspect possible foreground occlusion")
    demand(
        set(wardrobe["shots"]) == set(NEW) and wardrobe["minimum_ratio"] > 0.95,
        "Sleeves",
    )
    demand(len(movement) == len(NEW) + 2, "Incomplete motion audit")
    report = read(REVIEW / "negative.json")["takes"]
    for name, record in report.items():
        slug = record["slug"]
        if slug in NEW:
            stage = slug
            demand(
                read(REVIEW / "sets" / (slug + ".json"))["sha256"]
                == record["source_sha"],
                slug,
            )
        else:
            stage = "coverage" if name.endswith("-story") else "bridge"
        demand(movement[stage]["key"][0] == record["source_sha"], name)
        if slug in cue["scene_sha256"]:
            demand(cue["scene_sha256"][slug] == record["source_sha"], name)
        where = "short_shots" if stage == "bridge" else "feature_shots"
        audit = views[where][slug]
        demand(
            audit["source"] == record["source_sha"]
            and audit["exposures"] == record["frames"],
            name,
        )
    touch = read(REVIEW / "embrace.json")
    demand(
        touch["source"] == report["embrace"]["source_sha"]
        and touch["frames"] == FILM["embrace"].count
        and touch["intersection_pairs"] == 0
        and touch["hold_max_m"] < 0.0025,
        "Check contact at the reunion",
    )
    hold = read(REVIEW / "reel-hands.json")
    demand(
        hold["source"] == report["together"]["source_sha"]
        and hold["frames"] == FILM["together"].count
        and not hold["intersections"]
        and hold["contact_max_m"] < 0.002,
        "Check the grip on the reel",
    )
    if (REVIEW / "reunion-study.jpg").exists():
        study = read(REVIEW / "reunion-study.json")
        demand(
            study["image"] == sha(REVIEW / "reunion-study.jpg"), "Reunion comparison"
        )
        for item in study["records"]:
            slug = item["shot"]
            demand(
                item["reshot"] == report[slug]["sha256"]
                and item["feature_frame"] == FILM[slug].first + item["frame"] - 1,
                "Refresh the comparison with src/handwork.py reunion",
            )
    blocking = read(REVIEW / "bridge-props.json")
    demand(blocking["source"]["reference"] == sha(BRIDGE), "Bridge clock")
    demand(blocking["source"]["wide"] == sha(STORY_BRIDGE), "Story clock")
    for label, measurement in blocking["views"].items():
        expected = (
            sum(FILM[k].count for k in extra_shots())
            if label == "wide"
            else FILM[label].count
        )
        if label != "wide":
            demand(blocking["source"][label] == report[label]["source_sha"], label)
        demand(
            measurement["frames"] == expected and measurement["world_max_abs"] < 0.001,
            label,
        )
    if (REVIEW / "handwork.jpg").exists():
        hands = read(REVIEW / "handwork.json")
        demand(hands["image"] == sha(REVIEW / "handwork.jpg"), "Handwork plate")
        demand(hands["detail"] == sha(REVIEW / "seam.jpg"), "Needle plate")
        demand([r["shot"] for r in hands["records"]] == ["patch", "sew"], "Bench takes")
        for item in hands["records"]:
            key = item["shot"]
            demand(
                item["reshot"] == report[key]["sha256"]
                and item["feature_frame"] == FILM[key].first + item["frame"] - 1,
                "Refresh the comparison with src/handwork.py",
            )
    if (REVIEW / "oar-six.jpg").is_file():
        from oar_print import PROOF, PLATE, SHORT, PRIOR, data

        plate = read(PROOF)
        demand(
            plate["before"] == sha(PRIOR)
            and plate["after"] == sha(SHORT)
            and plate["image"] == sha(PLATE)
            and plate["records"] == data(),
            "Refresh the six positions with src/oar_print.py",
        )
    frame_card = REVIEW / "repairs.json"
    if frame_card.exists():
        comparison = read(frame_card)
        demand(
            comparison["feature"]
            and comparison["after"] == [sha(WEB)]
            and comparison["image"] == sha(REVIEW / "repairs.jpg"),
            "Regenerate the repair print",
        )


def verified():
    demand(EDITION == read(VERSION) and EDITION["state"] == "work", "Edition changed")
    demand(select_media() == CLEAN, "No screening copy")
    proof = read(RECEIPT)
    for name, file in [
        ("screen", PAGE),
        ("models", ROOT / "studio/index.html"),
        ("research", ROOT / "research/index.html"),
        ("source", INDEX),
        ("cinema", CHECK),
    ]:
        demand(proof[name] == sha(file), f"{file.name} changed after playback check")
    demand(
        len(proof["browsers"]) == 6 and len(proof["native"]) >= 13,
        "Missing playback check",
    )
    transfer = read(SHARING)
    demand(
        transfer["source"] == sha(WEB)
        and transfer["file"]["sha256"] == sha(SMALL)
        and SMALL.stat().st_size < MAX_BYTES
        and transfer["comparison"]["frames"] == LAST,
        SMALL,
    )
    high = read(DOCUMENT)
    demand(
        high["sha256"] == sha(OUT)
        and high["source"] == sha(META)
        and high["distinct"] == 384,
        OUT,
    )
    demand(
        high["identical_graded_inputs"] == read(CHECK)["oars"]["grade_sha256"],
        "Oar take changed",
    )
    if (REVIEW / "oar-pixels.json").is_file():
        from oar_pixels import verify as verify_oars

        verify_oars()
    if (REVIEW / "oar-registration.json").is_file():
        from deliver import MOVIE

        register = read(REVIEW / "oar-registration.json")
        demand(
            register["angles"] == sha(REVIEW / "angles-before.json"), "Old blade poses"
        )
        for cut, path in (("short", MOVIE), ("feature", WEB)):
            checks = register[cut]
            demand(
                checks["source"] == sha(path)
                and checks["frames"] == len(checks["checks"]) == 101
                and checks["worst_ratio"] < 0.5,
                "Check registered exposures for " + cut,
            )
    verify_stages()
    props = read(REVIEW / "props.json")
    demand(
        props["spill"]["orange_separation_m"] > 0 and props["choice"]["shared_frames"],
        "Props",
    )
    scene = read(REVIEW / "scene.json")
    demand(scene["scene_key"] == scene_key() and scene["sha256"] == sha(BRIDGE), BRIDGE)
    demand(
        read(REVIEW / "geometry.json")["sha256"] == scene["sha256"],
        "Outdated geometry check",
    )
    demand(
        read(REVIEW / "continuity.json")["sha256"] == sha(STORY_BRIDGE), STORY_BRIDGE
    )
    demand(
        all(
            r["max_abs_error"] < 0.001
            for r in read(REVIEW / "bridge-poses.json").values()
        ),
        "Continuity",
    )
    texture = read(REVIEW / "stills.json")
    demand(
        texture["source"] == sha(CLEAN) and len(texture["pictures"]) == len(FILM),
        "Stills",
    )
    for s in rows():
        image = texture["pictures"][s["slug"]]
        demand(
            s["frame"] == image["frame"]
            and sha(ROOT / s["picture"]) == image["sha256"],
            s["picture"],
        )
    sequence = read(REVIEW / "sequence/index.json")
    demand(sequence["source"] == sha(WEB), "Contact prints")
    ids = []
    for page in sequence["pictures"]:
        demand(sha(ROOT / page["file"]) == page["sha256"], page["file"])
        ids += page["frames"]
    demand(
        ids == [s[j] for s in rows() for j in ("first", "frame", "last")],
        "Contact print frame list",
    )
    demand((ROOT / "review/story.jpg").stat().st_size > 20000, "Overview")
    demand((ROOT / "docs/workflow.md").stat().st_size > 1200, "Workflow")
    return proof


def publish_edition():
    with exclusive("package"):
        verified()
        fields = dict(EDITION)
        fields.update(
            entry="index.html",
            movie=str(WEB.relative_to(ROOT)),
            poster=str(KEYART.relative_to(ROOT)),
            specs=f"5 分钟　·　{WIDTH} × {HEIGHT}　·　{FPS} 帧/秒",
            description="小满扎了一只红尾纸燕，等爹的船过虹桥。风向一转，手里的线断了。",
        )
        checksums(OUTPUT / "SHA256SUMS", OUTPUT, [OUTPUT])
        save(VERSION, fields)
        checksums(
            REVIEW / "SHA256SUMS",
            ROOT,
            [
                VERSION,
                PAGE,
                ROOT / "research",
                ROOT / "studio",
                ROOT / "scenes",
                REVIEW,
                *(ROOT / entry for entry in fields["source"]),
            ],
        )
        tool = ROOT.parents[1] / "project"
        if ROOT.parent.name == "versions" and tool.exists():
            sp.run([tool, "verify", fields["id"], "--full"], check=True)
            sp.run([tool, "page"], check=True)
    print(
        "READY",
        fields["title"],
        LAST,
        "frames",
        len(FILM),
        "shots",
        len(extra_shots()),
        "alternate views",
    )


if __name__ == "__main__":
    publish_edition()
