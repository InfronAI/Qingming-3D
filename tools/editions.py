"""Manage independent film projects. No Blender or network required."""

import argparse
from html import escape
from urllib.parse import quote
import datetime
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSIONS = ROOT / "versions"
MANIFESTS = ROOT / "catalog"
CURRENT = ROOT / "current"
NUMBER = re.compile(r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*))?")
DIRS = ("assets", "src", "scenes", "research", "docs", "work", "output", "review")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def version(name):
    if name == "current":
        require(CURRENT.is_symlink(), "尚未选中工作版。请用 ./project use 版本号")
        name = CURRENT.resolve().name
        require(CURRENT.resolve().parent == VERSIONS, "current 指向了版本库以外的目录")
    require(NUMBER.fullmatch(name), f"请使用 0.2 或 0.2.1 格式的版本号，收到 {name!r}")
    p = VERSIONS / name
    require(not p.is_symlink(), f"版本目录不能是符号链接 {p}")
    return p


def checked_child(p, rel):
    require(
        isinstance(rel, str) and rel and not Path(rel).is_absolute(), f"无效路径 {rel}"
    )
    q = p / rel
    require(
        q != p and ".." not in Path(rel).parts and q.resolve().is_relative_to(p),
        f"路径越界 {rel}",
    )
    return q


def load(p):
    src = p / "version.json"
    require(src.is_file() and not src.is_symlink(), f"{p.name} 没有版本说明")
    meta = json.loads(src.read_text(encoding="utf8"))
    require(meta["id"] == p.name and meta["schema"] == 1, f"{p} 版本说明不匹配")
    require(meta["state"] in ("archived", "work"), f"{p} 状态无效")
    for rel in meta["source"] + [
        meta[k] for k in ("entry", "movie", "poster") if meta.get(k)
    ]:
        checked_child(p, rel)
    return meta


def encoded(obj):
    return (json.dumps(obj, indent=2, ensure_ascii=False) + "\n").encode("utf8")


def persist(file, data):
    with tempfile.NamedTemporaryFile(dir=file.parent, delete=False) as temp:
        temp.write(data)
    Path(temp.name).replace(file)


def fingerprint(path):
    if path.is_symlink():
        require(path.exists(), f"失效链接 {path}")
        return "link:" + os.readlink(path)
    h = hashlib.sha256()
    with path.open("rb") as src:
        for part in iter(lambda: src.read(1048576), b""):
            h.update(part)
    return h.hexdigest()


def use(p):
    require(load(p)["state"] == "work", f"{p.name} 已归档，请用 new 从它新建工作版")
    require(
        not CURRENT.exists() or CURRENT.is_symlink(), "current 已被真实目录或文件占用"
    )
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        link = Path(tmp) / "current"
        link.symlink_to(p.relative_to(ROOT), target_is_directory=True)
        link.replace(CURRENT)
    print(f"current → versions/{p.name}")


def create(name, title, base=None, activate=False):
    require(name != "current", "current 不能用作版本号")
    target = version(name)
    require(
        not target.exists() and not (MANIFESTS / f"{name}.json").exists(),
        f"{name} 已存在，不能覆盖",
    )
    require(title.strip(), "片名不能为空")
    source = []
    parent = None
    if base:
        parent = version(base)
        source = load(parent)["source"]
    with tempfile.TemporaryDirectory(dir=VERSIONS) as d:
        root = Path(d) / "workspace"
        root.mkdir()
        for rel in source:
            src = checked_child(parent, rel)
            dest = checked_child(root, rel)
            dest.parent.mkdir(parents=True, exist_ok=True)
            require(not src.is_symlink(), f"源文件不能是外链 {rel}")
            if src.is_dir():
                require(
                    not any(x.is_symlink() for x in src.rglob("*")),
                    f"目录中有符号链接 {rel}",
                )
                shutil.copytree(
                    src,
                    dest,
                    ignore=shutil.ignore_patterns(
                        "__pycache__",
                        ".DS_Store",
                        "*.pyc",
                        "*.blend[1-9]",
                        ".ruff_cache",
                    ),
                )
            else:
                shutil.copy2(src, dest)
        for folder in DIRS:
            (root / folder).mkdir(exist_ok=True)
        (root / ".tools").symlink_to("../../.tools", target_is_directory=True)
        m = {
            "schema": 1,
            "id": name,
            "title": title.strip(),
            "state": "work",
            "date": datetime.date.today().isoformat(),
            "parent": parent.name if parent else None,
            "description": "",
            "entry": None,
            "movie": None,
            "poster": None,
            "source": source or ["src", "assets", "research", "docs"],
        }
        (root / "version.json").write_bytes(encoded(m))
        root.rename(target)
    print(f"已建立 versions/{name}  《{title}》")
    if activate:
        use(target)
    return target


def recordable(p):
    for base, dirs, files in os.walk(p):
        for sub in list(dirs):
            path = Path(base, sub)
            if sub in {"__pycache__", ".ruff_cache", ".venv"} or path in (
                p / "work",
                p / "research/cache",
            ):
                dirs.remove(sub)
            elif path.is_symlink():
                dirs.remove(sub)
                yield path
        for sub in files:
            if sub != ".DS_Store" and not sub.endswith((".pyc", ".blend1")):
                yield Path(base, sub)


def archive(p):
    m = load(p)
    require(m["state"] == "work", f"{p.name} 已归档")
    require(CURRENT.resolve() != p, "请先创建或切换到新的工作版本，再归档原版本")
    require(m.get("entry") and m.get("movie"), "缺少放映页或正片的路径")
    verify(p, full=True)
    path = MANIFESTS / f"{p.name}.json"
    require(not path.exists(), "归档清单已存在")
    entries = {str(q.relative_to(p)): fingerprint(q) for q in sorted(recordable(p))}
    m.update(state="archived", archived=datetime.date.today().isoformat())
    entries["version.json"] = hashlib.sha256(encoded(m)).hexdigest()
    MANIFESTS.mkdir(exist_ok=True)
    with path.open("xb") as f:
        f.write(encoded(entries))
    try:
        persist(p / "version.json", encoded(m))
    except OSError:
        path.unlink()
        raise
    print(f"{p.name} 归档完成，共 {len(entries)} 项")


def read_hash_list(path, base, project):
    result = {}
    for line in path.read_text(encoding="utf8").splitlines():
        digest, sub = line.split("  ", 1)
        require(re.fullmatch("[a-f0-9]{64}", digest), f"无效的校验值 {path.name}")
        name = str(checked_child(base, sub).relative_to(project))
        require(name not in result, f"重复的校验项 {name}")
        result[name] = digest
    return result


def verify(p, full=False):
    m = load(p)
    path = MANIFESTS / f"{p.name}.json"
    archived = m["state"] == "archived"
    require(archived == path.exists(), f"{p.name} 状态与归档清单不符")
    checks = {}
    for field in ("movie", "entry", "poster"):
        if m.get(field):
            q = checked_child(p, m[field])
            require(q.is_file() and q.stat().st_size, f"{field} 失效 {q}")
    for rel in m["source"]:
        require(checked_child(p, rel).exists(), f"制作源缺失 {rel}")
    if archived:
        saved = json.loads(path.read_text(encoding="utf8"))
        if full:
            checks = saved
        else:
            for rel in (
                "version.json",
                "output/SHA256SUMS",
                "review/locked-inputs.json",
                m.get("movie"),
                m.get("entry"),
                m.get("poster"),
            ):
                if rel and rel in saved:
                    checks[rel] = saved[rel]
            for rel in m["source"]:
                checks.update(
                    (k, v)
                    for k, v in saved.items()
                    if (k == rel or k.startswith(rel + "/"))
                    and "__pycache__" not in k
                    and not k.endswith(".DS_Store")
                )
    else:
        sums = p / "output/SHA256SUMS"
        if sums.is_file():
            checks.update(read_hash_list(sums, sums.parent, p))
        if m.get("movie"):
            require(m["movie"] in checks, f"{p.name} 请在 output/SHA256SUMS 中列入正片")
        sources = p / "review/SHA256SUMS"
        if sources.is_file():
            recorded = read_hash_list(sources, p, p)
            for name, digest in recorded.items():
                require(
                    name not in checks or checks[name] == digest, f"校验值冲突 {name}"
                )
                if full or not name.startswith(("scenes/", "work/")):
                    checks[name] = digest
    issues = []
    for rel, digest in checks.items():
        f = p / rel
        require(
            not Path(rel).is_absolute() and ".." not in Path(rel).parts,
            f"无效路径 {rel}",
        )
        require(f.parent.resolve().is_relative_to(p), f"目录越界 {rel}")
        if (
            not f.exists()
            or (not f.is_symlink() and not f.is_file())
            or fingerprint(f) != digest
        ):
            issues.append(rel)
    require(not issues, f"{len(issues)} 项不匹配 {issues[:8]}")
    print(
        f"{p.name} 版本结构正常"
        + (f"，已校验 {len(checks)} 项" if checks else "，尚未出片")
    )


def editions():
    return sorted(
        (p for p in VERSIONS.iterdir() if p.is_dir() and NUMBER.fullmatch(p.name)),
        key=lambda p: tuple(map(int, p.name.split("."))),
        reverse=True,
    )


def link_to(p, name):
    if not name:
        return None
    file = checked_child(p, name)
    if not file.is_file():
        return None
    return quote(file.relative_to(ROOT).as_posix(), safe="/.-_~")


def article(p, current):
    m = load(p)
    title = escape(m["title"])
    series, divider, episode = title.partition(" · ")
    heading = f"<span>{series}</span> <span>· {episode}</span>" if divider else title
    cover = MANIFESTS / "covers" / (m["id"] + ".jpg")
    poster = (
        cover.relative_to(ROOT).as_posix()
        if cover.is_file()
        else link_to(p, m.get("poster"))
    )
    href = link_to(p, m.get("entry"))
    movie = link_to(p, m.get("movie"))
    story = None
    if movie:
        main = Path(m["movie"])
        story = link_to(p, main.with_name(main.stem + "-Story.mp4").as_posix())
    state = "归档" if m["state"] == "archived" else "工作版"
    label = "当前" + state if current else state
    count = escape(str(m.get("specs", "")))
    actions = []
    if href:
        actions.append(
            f'<a class="open" href="{href}">'
            + ("进入放映" if movie else "查看进展")
            + " <span>↗</span></a>"
        )
    for url, name in (
        (story, "故事版 MP4"),
        (movie, "长卷版 MP4" if story else "正片 MP4"),
        (link_to(p, "review/One-Minute.mp4") if movie else None, "一分钟预告"),
        (link_to(p, "research/index.html"), "读卷"),
        (link_to(p, "studio/index.html"), "桥船工坊"),
    ):
        if url:
            actions.append(f'<a href="{url}">{name}</a>')
    pic = (
        f'<img src="{poster}" alt="《{title}》画面">'
        if poster
        else '<span class="empty">新卷待启</span>'
    )
    art = (
        f'<a class="art" href="{href}" aria-label="打开《{title}》">{pic}</a>'
        if href
        else f'<div class="art">{pic}</div>'
    )
    desc = escape(m.get("description", "")) or "制作准备中。"
    badge = f'<span class="number">{m["id"]}</span><span>{label}</span>'
    return f"""<article class="{"now" if current else "old"}">
    {art}
    <div class="text">
      <div class="edition">{badge}</div>
      <h2>{heading}</h2>
      <p class="desc">{desc}</p>
      <p class="spec">{count}</p>
      <nav aria-label="{title}">{" ".join(actions)}</nav>
    </div>
    </article>"""


def foyer(explicit=False):
    layout = ROOT / "tools" / "foyer.html"
    if not explicit and not layout.exists():
        return
    page = ROOT / "index.html"
    if page.exists() and "<!-- editions:generated -->" not in page.read_text(
        encoding="utf8"
    ):
        if explicit:
            raise ValueError("根目录的 index.html 已有其他内容，保留原文件。")
        return
    items = [version(p.name) for p in editions()]
    active = CURRENT.resolve()
    top = next((p for p in items if p == active), None)
    head = article(top, True) if top else ""
    rest = [article(p, False) for p in items if p != top]
    if rest:
        head += (
            "<section><h3>历次版本 <small>／ "
            + str(len(rest)).zfill(2)
            + "</small></h3>"
            + "".join(rest)
            + "</section>"
        )
    text = layout.read_text(encoding="utf8").replace("<!-- cards -->", head)
    persist(page, text.encode("utf8"))
    if explicit:
        print(f"已生成 index.html，共 {len(items)} 个版本")


def main():
    parser = argparse.ArgumentParser(description="清明上河图 · 影片版本管理")
    commands = parser.add_subparsers(dest="action")
    commands.add_parser("list", help="列出全部作品")
    commands.add_parser("page", help="重新生成根目录版本放映页")
    new = commands.add_parser("new", help="新建独立工作版，按源文件清单继承")
    new.add_argument("id")
    new.add_argument("--title", required=True)
    new.add_argument("--from", dest="base")
    new.add_argument("--use", action="store_true", help="完成后设为当前工作版")
    commands.add_parser("use", help="选择当前工作版").add_argument("id")
    commands.add_parser("archive", help="归档已完成的非当前版本").add_argument("id")
    check = commands.add_parser("verify", help="检查版本目录和归档校验和")
    check.add_argument("id", default="current", nargs="?")
    check.add_argument(
        "--full", action="store_true", help="复核整个归档，包括旧渲染文件"
    )
    args = parser.parse_args()
    if args.action == "new":
        create(args.id, args.title, args.base, args.use)
    elif args.action == "use":
        use(version(args.id))
    elif args.action == "verify":
        verify(version(args.id), args.full)
    elif args.action == "archive":
        archive(version(args.id))
    elif args.action == "page":
        foyer(True)
    else:
        for p in editions():
            m = load(version(p.name))
            state = {"archived": "已归档", "work": "制作中"}[m["state"]]
            print(
                "*" if CURRENT.resolve() == p else " ",
                p.name,
                state,
                m["title"],
                m.get("entry") or "",
            )

    if args.action in {"new", "use", "archive"}:
        try:
            foyer()
        except (OSError, ValueError, KeyError) as e:
            print(f"版本变更已保存。放映页待更新。{e}", file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as e:
        sys.exit(str(e))
