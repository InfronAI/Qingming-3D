"""Shared offline HTML assembly. Browser access works from a local file URL."""

from pathlib import Path
import json
from html import escape
import re
from production import ROOT, EDITION, CUTS, EDL, FPS, STILL, demand, publish

SHELF = ROOT / "research"
WEB = ROOT / "web"


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def inline(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace(
        "<", "\\u003c"
    )


def render_page(template, dest, data, **tags):
    page = (WEB / (template + ".html")).read_text()
    fields = dict(
        edition=escape(EDITION["id"]),
        title=escape(EDITION["title"]),
        data=inline(data),
        **tags,
    )

    def block(match):
        name = match[1]
        if "." in name:
            return (WEB / name).read_text()
        demand(name in fields, f"模板缺少 {name}")
        return fields[name]

    page = re.sub(r"\{\{([a-z_0-9.]+)\}\}", block, page)
    publish(dest, page)
    print("已生成", dest.relative_to(ROOT))


def decisions():
    guide = read(SHELF / "guide.json")
    seen = set()
    shots = []
    for i, ((slug, _, title, line), note) in enumerate(
        zip(EDL, guide["shots"], strict=True)
    ):
        demand(
            note["slug"] == slug and slug not in seen, f"镜头记录与剪辑不一致 {slug}"
        )
        seen.add(slug)
        first, last = CUTS[slug]
        demand(first <= STILL[slug] <= last, f"剧照超出镜头范围 {slug}")
        place = next(
            (
                j
                for j, row in enumerate(guide["stops"])
                if row["image"] == "S01" and row["title"] == note["place"]
            ),
            None,
        )
        demand(place is not None, f"读卷坐标不存在 {slug}")
        shots.append(
            dict(
                note,
                number=f"{i + 1:02}",
                name=title,
                first=first,
                last=last,
                start=(first - 1) / FPS,
                end=last / FPS,
                frame=STILL[slug],
                line=line,
                stop=place,
            )
        )
    return guide["stops"], shots


def text_shots():
    from story import FILM

    return [
        dict(
            slug=r["slug"],
            name=r["name"],
            number=f"{FILM[r['slug']].order:02}",
            refs=r["refs"],
            stop=r["stop"],
        )
        for r in decisions()[1]
    ]
