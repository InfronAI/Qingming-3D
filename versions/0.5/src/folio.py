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
    from story import FILM,VIEW
    from margins import MARGINS
    stops,bridge=decisions()
    notes={r['slug']:r for r in bridge}
    points=[j for j,r in enumerate(stops) if r['image']=='S01']
    items=[]
    for name,shot in FILM.items():
        x,y,width=VIEW[name]
        note=notes.get(name)
        station=note['stop'] if note else min(points,key=lambda j:abs(x-stops[j]['x']))
        if name in ('sedan','retinue','byway'): station=2
        if name in ('stack','tally','tables','inlet','plank','rope'): station=3
        # Distinguish the Song image, the collection entry and the
        # curator's reading of a particular detail.
        ref=['S01',*(note['refs'] if note else [])]
        if name in ('barrow','inn','avenue','coil'):
            ref.append('R04')
        if name in ('brook','reach','look','bow','scroll','step','street','tower','outside','inside','wine','chairs'):
            ref.append('R01')
        ref=list(dict.fromkeys(ref))
        view,additional,_=MARGINS[name]
        items.append(dict(slug=name,name=shot.title,number=f'{shot.order:02}',refs=ref,
                          stop=station,x=x,y=y,width=width,view=view,added=additional))
    return items

