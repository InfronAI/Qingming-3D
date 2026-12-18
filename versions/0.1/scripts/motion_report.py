"""Summarise measured render time. Retain telemetry in portable copies without logs."""

import json
from pathlib import Path
import re
import statistics

from film import chosen, clip_count, config, count, folder


def times(f):
    values = {}
    for line in f.read_text(errors="replace").splitlines():
        match = re.match(r"^FRAME (\d+) ([0-9.]+)", line)
        if match:
            values[int(match[1])] = float(match[2])
    return values


def measure(profile, shot, previous):
    dest = folder(profile, shot)
    file = dest / "render.log"
    if not file.exists():
        return previous
    record = dest / "source.json"
    signature = json.loads(record.read_text())
    if signature != config(profile, shot):
        return None
    values = times(file)
    selection = list(chosen(profile, shot))
    if not all(k in values for k in selection):
        return previous if previous and previous.get("source") == signature else None
    samples = [values[k] for k in selection]
    return dict(
        source=signature,
        frames=len(samples),
        samples=signature["settings"][2],
        median_s=statistics.median(samples),
        total_s=round(sum(samples), 3),
        peak_s=max(samples),
        slowest_frame=selection[samples.index(max(samples))],
    )


def stats():
    record = Path("review/timing-data.json")
    results = json.loads(record.read_text()) if record.is_file() else {}
    for profile in ("keys", "draft", "preview", "final"):
        shots = results.setdefault(profile, {})
        for s in clip_count:
            result = measure(profile, s, shots.get(s))
            if result is not None:
                shots[s] = result
            else:
                shots.pop(s, None)
    stills = Path("review/stills.json")
    if stills.exists():
        results["stills"] = {
            key: dict(
                frames=1,
                samples=row["samples"],
                median_s=row["seconds"],
                total_s=row["seconds"],
                peak_s=row["seconds"],
                slowest_frame=row["frame"],
            )
            for key, row in json.loads(stills.read_text()).items()
        }
    record.write_text(json.dumps(results, indent=2))
    return results


def block(name, rows):
    lines = [
        "## " + name,
        "",
        "| 镜头 | 帧数 | 采样 | 单帧中位数 | 最慢帧 | 单帧最长 | 合计 |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for shot, r in rows.items():
        lines.append(
            f"| {shot} | {r['frames']} | {r['samples']} | {r['median_s']:.2f} | "
            f"{r['slowest_frame']} | {r['peak_s']:.2f} | {r['total_s']:.1f} |"
        )
    total = sum(r["total_s"] for r in rows.values())
    n = sum(r["frames"] for r in rows.values())
    lines += ["", f"共 {n:,} 帧，累计渲染用时 {total / 3600:.3f} 小时。", ""]
    return lines


if __name__ == "__main__":
    names = {
        "keys": "分镜检查 · 540p",
        "draft": "正片、番外与慢镜预演 · 360p",
        "preview": "虹桥预览 · 720p",
        "final": "正片 · 1080p",
        "stills": "独立剧照 · 3840 × 2160",
    }
    report = [
        "# 汴水一日 · 精修版渲染计时",
        "",
        "时间单位为秒。Blender 在每次渲染调用前开始计时，写完 PNG 停止。重复帧取最后一次记录。"
        "部分任务并行，累计渲染时间会包含重叠时段。首帧包含本次进程载入网格与着色内核的开销。"
        "建模、启动程序、音频合成、视频编码与复核另计。",
        "",
    ]
    for profile, rows in stats().items():
        if not rows:
            continue
        if profile == "final":
            report += block(names[profile], {k: rows[k] for k in count if k in rows})
            if "ducks" in rows:
                report += block("番外 · 1080p", {"ducks": rows["ducks"]})
            if "slowcoin" in rows:
                report += block("铜钱慢镜 · 1080p", {"slowcoin": rows["slowcoin"]})
        else:
            report += block(names[profile], rows)
    Path("review/timing.md").write_text("\n".join(report))
