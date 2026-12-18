"""Two editing lists on the programme's clock. The 54 view groups stay
fixed for chapter routes and source matching. The finer list includes every
additional native camera cut, using zero-based frame offsets within a group.
"""

import csv, io
from story import FILM, LAST, ACTS, FPS
from margins import MARGINS
from production import OUTPUT, REVIEW, publish, save, demand
from ensemble import CHANGED
from scrollbook import window
from folio import text_shots
from exchanges import plan

ANGLES = {
    "train": [69],
    "hamlet": [53],
    "sedan": [71, 139],
    "plank": [75],
    "stack": [48],
    "tally": [39, 111],
    "tables": [63],
    "rigging": [66],
    "pull": [121],
    "bow": [60],
    "haul": [51],
    "out": [27],
    "barrow": [20, 66, 82],
    "canopy": [49, 82],
    "footbridge": [37, 80],
    "outside": [60, 112],
    "counter": [35, 68],
    "stalls": [45, 96],
    "well": [56, 98],
    "pail": [52, 92],
}


def tc(i):
    return f"{i // (FPS * 3600):02}:{i // (FPS * 60) % 60:02}:{i // FPS % 60:02}:{i % FPS:02}"


def cuts(detailed=True):
    segments = []
    for s in FILM.values():
        points = [0, *ANGLES.get(s.slug, []), s.count] if detailed else [0, s.count]
        for i, (a, b) in enumerate(zip(points, points[1:]), 1):
            tag = s.slug + (f"-{i:02}" if detailed else "")
            demand(b > a, tag)
            segments.append((tag, s.first - 1 + a, s.first - 1 + b))
    demand(segments[-1][2] == LAST and sum(z - a for k, a, z in segments) == LAST, "Editing list")
    return segments


def edl(seq, title):
    out = ["TITLE: " + title, "FCM: NON-DROP FRAME", ""]
    for i, (name, first, stop) in enumerate(seq, 1):
        a, b = tc(first), tc(stop)
        out.extend(
            [
                f"{i:03d}  QINGMING V     C        {a} {b} {a} {b}",
                "* FROM CLIP NAME: Qingming.mov",
                "* COMMENT: " + name,
                "",
            ]
        )
    return "\r\n".join(out) + "\r\n"


def build(seq):
    sources = {s["slug"]: s["refs"] for s in text_shots()}
    audio = {k: g for g in plan() for k in g["members"]}
    fields = [
        "镜",
        "章",
        "章节",
        "镜头",
        "代号",
        "起帧",
        "末帧",
        "入点",
        "出点（不含）",
        "时长（秒）",
        "场景",
        "场景起帧",
        "场景末帧",
        "动作",
        "画面可见",
        "动画补足",
        "声音",
        "画卷来源",
        "局部左上 X",
        "局部左上 Y",
        "像素宽",
        "像素高",
        "参考编号",
        "画面版本",
        "镜内切换（正片帧号）",
        "台词编号",
        "人物与对白",
        "单听人声",
    ]
    table = io.StringIO()
    w = csv.writer(table)
    w.writerow(fields)
    rows = []
    join = " ｜ ".join
    for s in FILM.values():
        a, z = tc(s.first - 1), tc(s.last)
        visible, act, fx = MARGINS[s.slug]
        x, y, width, height = window(s.slug)
        refs = list(dict.fromkeys(["S01"] + sources[s.slug]))
        related = [c for c in seq if c["start"] < s.end and c["end"] > s.start]
        clips = list(dict.fromkeys(audio[c["id"]]["file"] for c in related))
        beats = [c["n"] for c in related]
        angles = [s.first + i for i in ANGLES.get(s.slug, [])]
        take = "0.5" if s.slug in CHANGED else "0.4"
        w.writerow(
            [
                s.order,
                s.chapter,
                ACTS[s.chapter - 1][0],
                s.title,
                s.slug,
                s.first,
                s.last,
                a,
                z,
                s.seconds,
                str(s.path.name),
                s.origin,
                s.origin + s.count - 1,
                s.note,
                visible,
                act,
                fx,
                "宋本 S01",
                x,
                y,
                width,
                height,
                " ".join(refs),
                take,
                " ".join(map(str, angles)),
                " ".join(map(str, beats)),
                join(c["who"] for c in related),
                join(clips),
            ]
        )
        rows.append(
            dict(
                index=s.order,
                name=s.title,
                slug=s.slug,
                chapter=s.chapter,
                start=s.first,
                end=s.last,
                in_point=a,
                out_point=z,
                scene=s.path.name,
                local_frame=s.origin,
                seconds=s.seconds,
                action=s.note,
                visible=visible,
                added=act,
                sound=fx,
                reference=refs,
                region=[x, y, width, height],
                picture=take,
                camera=angles,
                lines=beats,
                voices=clips,
            )
        )
    demand({i for r in rows for i in r["lines"]} == set(range(1, len(seq) + 1)), "Omitted line")
    publish(OUTPUT / "shots.csv", "\ufeff" + table.getvalue())
    save(REVIEW / "feature-cut.json", rows)
    publish(OUTPUT / "Qingming.edl", edl(cuts(False), "QINGMING 0.5"))
    publish(OUTPUT / "Camera-cuts.edl", edl(cuts(True), "QINGMING 0.5 - CAMERAS"))
    print(len(rows), "sequences,", len(cuts()), "camera angles")


if __name__ == "__main__":
    from subtext import cues

    build(cues())
