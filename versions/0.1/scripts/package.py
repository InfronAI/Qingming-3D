"""Produce independently testable screening, editable and lossless-frame archives."""

import argparse
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED
import json
import hashlib
import re
import posixpath
from urllib.parse import unquote, urlsplit

from album import movies, data, details
from film import checksum, chosen, clip_count, folder, shotfile, verify
from pin import group, inputs, verify as verify_pin, manifest
import stills
from verify_media import entries
import proxies
import mezzanine

base = Path("Qingming-3D")
flavors = ["viewer", "source", "full"]


def sources():
    return [
        Path("README.md"),
        Path("Edit-proxy.blend"),
        Path("renders/guide/overhead.png"),
        Path("renders/guide/source.json"),
        *(proxies.path(s) for s in proxies.count),
        manifest,
        *inputs(),
        *group("docs/*"),
        *group("review/*.md"),
        *group("review/*.json"),
        *group("review/*.jpg"),
    ]


def screening():
    return [
        Path("index.html"),
        Path("review/master.jpg"),
        Path("output/gallery/cover.jpg"),
        *details(),
        *map(Path, movies.values()),
        *(Path(movies[k]).with_suffix(".zh-Hans.vtt") for k in data()["captions"]),
        *(stills.photo(s) for s in clip_count),
        *(Path("output/gallery", s + ".jpg") for s in clip_count),
    ]


def check_links(paths):
    """Check relative document links against the actual contents of this archive."""
    included = set(paths)
    folders = {d for f in included for d in f.parents}
    checked = 0
    for doc in included:
        if doc.suffix != ".md":
            continue
        for link in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
            parsed = urlsplit(link)
            if parsed.scheme == "https":
                continue
            assert not parsed.netloc and not parsed.scheme, (doc, link)
            dest = (
                Path(posixpath.normpath(doc.parent / unquote(parsed.path))) if parsed.path else doc
            )
            assert dest in included or dest in folders, (doc, link, dest)
            if parsed.fragment:
                headers = {
                    heading.strip()
                    for heading in re.findall(r"^#+[ ]+(.+)$", dest.read_text(), re.M)
                }
                assert unquote(parsed.fragment) in headers, (doc, link)
            checked += 1
    return checked


def paths_for(flavor):
    assert flavor in flavors
    paths = screening()
    if flavor != "viewer":
        paths += sources()
        paths += [Path("output", name + ".mp4") for name in entries]
    if flavor == "full":
        paths.append(Path("Edit-final.blend"))
        for shot in clip_count:
            verify("final", shot)
            paths.extend(shotfile("final", shot, i) for i in chosen("final", shot))
            paths.append(folder("final", shot) / "source.json")
    root = Path.cwd()
    for path in paths:
        assert path.is_file() and path.resolve().is_relative_to(root), path
        assert not path.is_symlink() and not path.is_absolute() and ".." not in path.parts, path
    print("Portable documentation links", flavor, check_links(paths), flush=True)
    return sorted(set(paths))


def target(flavor):
    return Path("output", "Bian-River-" + flavor + ".zip")


def verify_archive(file):
    prefix = base.as_posix() + "/"
    with ZipFile(file) as z:
        names = z.namelist()
        assert len(names) == len(set(names)) and all(x.startswith(prefix) for x in names)
        assert all(".." not in Path(name).parts for name in names)
        sums = z.read(prefix + "SHA256SUMS").decode().splitlines()
        assert len(sums) == len(names) - 1
        for line, name in zip(sums, names[:-1]):
            digest, relative = line.split("  ", 1)
            assert prefix + relative == name, (name, relative)
            # Reading the whole archived entry also checks its ZIP CRC.
            with z.open(name) as f:
                assert hashlib.file_digest(f, "sha256").hexdigest() == digest, name
    return len(names)


def package(flavor):
    paths = paths_for(flavor)
    file = target(flavor)
    temp = file.with_suffix(".partial.zip")
    print("Packing", flavor, len(paths), "files", flush=True)
    lines = []
    compressed = {".jpg", ".png", ".mp4", ".otf"}
    with ZipFile(temp, "w", compression=ZIP_DEFLATED, compresslevel=2, allowZip64=True) as z:
        for path in paths:
            mode = ZIP_STORED if path.suffix in compressed else ZIP_DEFLATED
            lines.append(checksum(path) + "  " + path.as_posix() + "\n")
            z.write(
                path,
                base / path,
                compress_type=mode,
                compresslevel=2 if mode == ZIP_DEFLATED else None,
            )
        z.writestr((base / "SHA256SUMS").as_posix(), "".join(lines))
    assert verify_archive(temp) == len(paths) + 1
    temp.replace(file)
    print(file, len(paths) + 1, file.stat().st_size, checksum(file), flush=True)


def sums():
    files = [*(Path("output", k + ".mp4") for k in entries), *(target(f) for f in flavors)]
    if mezzanine.target.exists():
        assert checksum(mezzanine.target) == json.loads(mezzanine.manifest.read_text())["sha256"]
        files.append(mezzanine.target)
    files.extend(
        [*group("output/*.vtt"), *group("output/audio/*.wav"), *group("output/stills/*.png")]
    )
    lines = [checksum(f) + "  " + f.relative_to("output").as_posix() + "\n" for f in sorted(files)]
    path = Path("output/SHA256SUMS")
    temp = path.with_suffix(".partial")
    temp.write_text("".join(lines))
    temp.replace(path)


def validate():
    verify_pin()
    stills.process()
    proxies.process(False)
    media = json.loads(Path("review/media.json").read_text())
    assert set(media) == set(entries)
    for name, item in media.items():
        assert checksum(Path("output", name + ".mp4")) == item["sha256"], name
    for shot in clip_count:
        assert Path("review", shot + "-audit.json").is_file()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    family = p.add_mutually_exclusive_group()
    for opt in ("full", "viewer", "all", "check"):
        family.add_argument("--" + opt, action="store_true")
    args = p.parse_args()
    if args.check:
        for flavor in flavors:
            print(flavor, verify_archive(target(flavor)))
    else:
        validate()
        if args.all:
            for flavor in flavors:
                package(flavor)
            verify_pin()
            sums()
        else:
            package("full" if args.full else "viewer" if args.viewer else "source")
