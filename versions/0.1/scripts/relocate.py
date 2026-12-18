"""Extract each release into a clean path with spaces and check the installed files."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from check_album import check
from film import checksum
from package import flavors, target
from rebuild_test import blender


def extract(file, root):
    if sys.platform == "darwin" and shutil.which("ditto"):
        subprocess.run(["ditto", "-x", "-k", file, root], check=True)
    else:
        with ZipFile(file) as archive:
            for entry in archive.infolist():
                assert (
                    not Path(entry.filename).is_absolute()
                    and ".." not in Path(entry.filename).parts
                )
                dest = Path(archive.extract(entry, root))
                if entry.external_attr >> 16 & 0o111:
                    dest.chmod(dest.stat().st_mode | 0o111)


def relocate(flavor):
    file = target(flavor).resolve()
    info = {"sha256": checksum(file), "bytes": file.stat().st_size}
    with TemporaryDirectory(prefix="汴水一日 " + flavor + " ") as tmp:
        extract(file, tmp)
        root = Path(tmp) / "Qingming-3D"
        sums = (root / "SHA256SUMS").read_text().splitlines()
        for line in sums:
            digest, name = line.split("  ", 1)
            assert checksum(root / name) == digest, name
        info["verified_entries"] = len(sums)
        info["links"] = check(root)["links"]
        log = Path("review/detail", "move-" + flavor + ".log")
        log.parent.mkdir(exist_ok=True, parents=True)

        def run(*args):
            print(flavor, *args, flush=True)
            with log.open("a") as handle:
                subprocess.run(
                    args,
                    cwd=root,
                    env=dict(os.environ, BLENDER=blender()),
                    stdout=handle,
                    stderr=subprocess.STDOUT,
                    check=True,
                )

        py = sys.executable
        if flavor != "viewer":
            run(py, "scripts/pin.py")
            run(py, "scripts/stills.py", "--check")
            run(py, "scripts/check_album.py")
            run(py, "scripts/proxies.py", "--check")
            run(
                "./blend",
                "Edit-proxy.blend",
                "--python-exit-code",
                "1",
                "-P",
                "scripts/check_edit.py",
            )
            run(py, "scripts/edit_pixels.py", "proxy")
            info["proxy_checks"] = len(
                json.loads((root / "review/proxy-edit-pixels.json").read_text())
            )
        if flavor == "source":
            assert (
                not (root / "Edit-final.blend").exists() and not (root / "renders/final").exists()
            )
            run(
                py,
                "scripts/export_cut.py",
                "Edit-proxy.blend",
                "试映 新剪辑.mp4",
                "--frames",
                "701",
                "735",
            )
            info["proxy_export_frames"] = 35
            for name in ("coin", "city", "ducks", "slowcoin"):
                run("./build", name)
                run("./audit", name)
                baseline = Path("review", name + "-audit.json")
                old, new = (json.loads(p.read_text()) for p in (baseline, root / baseline))
                assert new["evaluated_hash"] == old["evaluated_hash"]
                if name == "slowcoin":
                    run("./blend", "--python-exit-code", "1", "-P", "scripts/inspect_slowcoin.py")
                elif name == "ducks":
                    run(
                        "./blend",
                        "ducks.blend",
                        "--python-exit-code",
                        "1",
                        "-P",
                        "scripts/inspect_ducks.py",
                    )
                else:
                    run(
                        "./blend",
                        name + ".blend",
                        "--python-exit-code",
                        "1",
                        "-P",
                        "scripts/check.py",
                    )
            info["reconstructed"] = ["coin", "city", "ducks", "slowcoin"]
        if flavor == "full":
            run(py, "scripts/film.py", "final", "--check")
            run(py, "scripts/film.py", "final", "ducks", "slowcoin", "--check")
            run(py, "scripts/repeat_pixels.py", "--check")
            # A user editing only the screening room should not need to render
            # the overhead camera again after moving the project.
            plan = root / "renders/guide/overhead.png"
            stamp = plan.stat().st_mtime_ns
            regenerated = [
                root / "index.html",
                root / "review/bridge-guide.jpg",
                *sorted(root.glob("output/gallery/*.jpg")),
                *sorted(root.glob("output/*.vtt")),
            ]
            original = {p: checksum(p) for p in regenerated}
            run(py, "scripts/bridge_guide.py")
            assert plan.stat().st_mtime_ns == stamp
            run(py, "scripts/album.py")
            assert all(checksum(p) == digest for p, digest in original.items())
            assert check(root)["links"] == info["links"]
            info["regenerated_files"] = len(regenerated)
            run(
                "./blend",
                "Edit-final.blend",
                "--python-exit-code",
                "1",
                "-P",
                "scripts/check_edit.py",
            )
            run(py, "scripts/edit_pixels.py", "final")
            run(py, "scripts/check_export.py")
            info["recut"] = json.loads((root / "review/edited-export.json").read_text())
            info["edit"] = json.loads((root / "review/final-edit.json").read_text())
            info["picture_checks"] = len(
                json.loads((root / "review/final-edit-pixels.json").read_text())
            )
        print("Extracted and checked", flavor, len(sums), "files", flush=True)
    return info


if __name__ == "__main__":
    report = {flavor: relocate(flavor) for flavor in flavors}
    Path("output/relocation.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print("Relocation verified")
