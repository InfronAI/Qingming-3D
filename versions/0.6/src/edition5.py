"""Staging, screening stills, index and local checksums for the dialogue edition."""

import sys, subprocess as sp, json, re, shutil
from urllib.parse import urlsplit, unquote
from html.parser import HTMLParser
from production import sha, save, demand, publish, ROOT, REVIEW, OUTPUT
from ensemble import PARENT, CHANGED, FILM
from media5 import WEB, BOOK, PROJECT


def read(path):
    return json.loads(path.read_text())


def signatures(path):
    return {line[66:]: line[:64] for line in path.read_text().splitlines() if line}


def stock():
    """Acquire absent versioned assets, protecting both the parent and active files."""
    refs = signatures(PARENT / "review/SHA256SUMS")
    sets = {s.path for s in FILM.values() if s.slug not in CHANGED and not s.bridge}
    carry = {str(p.relative_to(ROOT)) for p in sets}
    carry.update("studio/" + name for name in ("Barge.js", "Weave.js", "Barge.glb", "Weave.glb"))
    carry.update(
        "review/" + name
        for name in ("oar-six.jpg", "oars-in-motion.mp4", "oar-detail.mp4", "scroll.json", "atlas.json")
    )
    carry.update(k for k in refs if k.startswith(("research/plates/", "review/scroll/")))
    total = 0
    for k in sorted(carry):
        src = PARENT / k
        p = ROOT / k
        if p.is_file():
            continue
        demand(not p.is_symlink() and src.is_file() and sha(src) == refs[k], src)
        p.parent.mkdir(exist_ok=True, parents=True)
        if sys.platform == "darwin" and sp.run(["cp", "-c", str(src), str(p)]).returncode == 0:
            pass
        else:
            shutil.copy2(src, p)
        demand(sha(p) == refs[k], p)
        total += 1
    print("Prepared", total, "absent source files,", len(carry), "available.")


def sample():
    """Single portrait reference with the live caption and the cup in motion."""
    file = REVIEW / "reading-sample.jpg"
    args = [
        "ffmpeg",
        "-v",
        "error",
        "-nostdin",
        "-xerror",
        "-y",
        "-threads:v",
        "2",
        "-ss",
        "267",
        "-i",
        str(BOOK),
        "-filter_threads",
        "2",
        "-vf",
        "select=eq(n\\,4),scale=1080:1920:in_range=tv:out_range=pc:in_color_matrix=bt709:out_color_matrix=bt601,format=yuvj444p",
        "-frames:v",
        "1",
        "-q:v",
        "2",
        str(file),
    ]
    sp.run(args, check=True)
    demand(file.stat().st_size > 50000, file)


def pages():
    import projection, atlas, studio
    from pairs5 import leaflet
    from contact_prints import frames, sheets
    from scrollbook import details

    stock()
    details()
    frames()
    sheets()
    leaflet()
    sample()
    studio.assemble()
    atlas.assemble()
    projection.screen()
    links()
    print("Screening room ready", ROOT / "index.html", flush=True)


class Local(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.targets = set()
        self.ids = set()
        self.path = source

    def handle_starttag(self, tag, attrs):
        for k, v in attrs:
            if not v:
                continue
            if k == "id":
                demand(v not in self.ids, ("Duplicate id", self.path, v))
                self.ids.add(v)
            if k not in ("href", "src", "poster"):
                continue
            link = urlsplit(v)
            if link.netloc or link.scheme:
                continue
            if not link.path:
                continue
            p = (self.path.parent / unquote(link.path)).resolve()
            demand(
                p.is_relative_to(ROOT.parent.parent) and p.is_file() and p.stat().st_size > 0,
                ("Missing target", self.path, v),
            )
            self.targets.add(p)


def links():
    names = {}
    for name in ["index.html", "research/index.html", "studio/index.html"]:
        p = ROOT / name
        page = p.read_text()
        demand(
            "纸燕过虹桥" not in page
            and "小满" not in page
            and "work/web/" not in page
            and "Workprint.mp4" not in page,
            name,
        )
        guard = Local(p)
        guard.feed(page)
        guard.close()
        names[name] = dict(sha256=sha(p), direct_files=len(guard.targets))
    for name in ["docs/workflow.md", "output/Dialogue.md"]:
        p = ROOT / name
        md = p.read_text()
        before = 0
        for url in re.findall(r"\]\(([^\n)]+)\)", md):
            link = urlsplit(url)
            if link.netloc or link.scheme or not link.path:
                continue
            target = p.parent / unquote(link.path)
            demand(target.is_file(), ("Dead link", name, url))
            before += 1
        names[name] = dict(sha256=sha(p), direct_files=before)
    return names


def metadata():
    filename = ROOT / "version.json"
    fields = read(filename)
    demand(fields["id"] == "0.5" and fields["parent"] == "0.4" and fields["state"] == "work", fields["id"])
    fields.update(
        entry="index.html",
        movie="output/Qingming.mp4",
        poster="review/cover.jpg",
        description="篱边有人问路，轿夫招呼同伴慢半步。虹桥上传来一声“船家！当心桅杆！”船头的人仰起脸，伸手指了指。沿街走到城门，挑担人给出城的驼队让了路。",
        specs="5 分钟　·　2160 × 1080　·　普通话对白",
    )
    save(filename, fields)


def public(folder):
    for p in sorted(folder.rglob("*")):
        if not p.is_file() or p.is_symlink():
            continue
        rel = p.relative_to(ROOT)
        if any(x.startswith(".") or x == "__pycache__" for x in rel.parts):
            continue
        if p.suffix in (".pyc", ".blend1", ".log", ".tmp") or ".part." in p.name:
            continue
        if p.name == "SHA256SUMS":
            continue
        yield p


def write_sums(base, paths, target):
    records = []
    for p in sorted(set(paths)):
        name = str(p.relative_to(base))
        demand((p.stat().st_size or p.name == "__init__.py") and "\n" not in name and "\r" not in name, p)
        records.append(sha(p) + "  " + name + "\n")
    publish(target, "".join(records))
    return len(records)


def seal():
    report = read(REVIEW / "qc.json")
    demand(report["status"] == "passed" and report["links"] == links(), "Local checks are not current")
    for record in report["media"]:
        p = OUTPUT / record["name"]
        demand(sha(p) == record["sha256"], p)
    demand(sha(PROJECT) == report["editor"]["project"], PROJECT)
    demand(sha(WEB) == report["editor"]["video"] and sha(WEB) == read(REVIEW / "browsers.json")["movie"], WEB)
    a = write_sums(OUTPUT, public(OUTPUT), OUTPUT / "SHA256SUMS")
    metadata()
    extensive = []
    for kind in ("src", "assets", "docs", "web", "research", "studio", "tests", "scenes", "review"):
        extensive.extend(public(ROOT / kind))
    for k in (
        "index.html",
        "version.json",
        "production.json",
        "edit.json",
        "requirements.txt",
        "blend",
        "make",
        "output/SHA256SUMS",
    ):
        extensive.append(ROOT / k)
    b = write_sums(ROOT, extensive, REVIEW / "SHA256SUMS")
    print("Checksum receipts:", a, "deliveries,", b, "edition files", flush=True)


if __name__ == "__main__":
    key = sys.argv[1]
    {"stock": stock, "pages": pages, "seal": seal, "links": links}[key]()
