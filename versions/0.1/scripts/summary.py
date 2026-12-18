"""Publish the measured release report from the actual exported data."""

import json
from pathlib import Path

from album import titles
from film import checksum, clip_count, clip_keys, count, offset, timeline
from pin import verify as verify_inputs
from repeat_pixels import check as check_repeat, picks
from verify_media import entries
import stills
import mezzanine


def read(stem):
    return json.loads(Path("review", stem + ".json").read_text())


def compression(name, frames, data):
    blocks = data[name].values()
    assert sum(row["frames"] for row in blocks) == frames
    psnr = min(row["psnr_y_min_db"] for row in blocks)
    ssim = min(row["ssim_min"] for row in blocks)
    assert psnr > 32 and ssim > 0.94
    return f"{psnr:.2f}", f"{ssim:.4f}"


def movie_rows():
    media = read("media")
    assert set(media) == set(entries)
    scores = read("proof-compression") | read("final-compression")
    assert set(scores) == set(entries) - {"Bian-River-comparison"}
    rows = []
    sounds = {}
    for name in (
        "Bian-River",
        "city",
        "coin",
        "ducks",
        "slowcoin",
        "Bian-River-comparison",
        "gray",
        "environment",
        "city-preview",
        "contact-test",
        "Bian-River-draft",
        "ducks-draft",
        "slowcoin-draft",
    ):
        item = media[name]
        file = Path("output", name + ".mp4")
        seconds, height, *sound = entries[name]
        assert item["sha256"] == checksum(file)
        assert item["height"] == height and item["frames"] == 24 * seconds
        assert item["fps"] == 24 and item["fast_start"] and item["seconds"] == seconds
        assert item["max_pts_error_seconds"] < 1e-6
        assert item["audio"] == (not sound or sound[0])
        if seconds == 60:
            assert {24 * f + 1 for f in offset.values()}.issubset(item["keyframes"])
        assert set(clip_keys(name)) <= set(item["keyframes"])
        snr, similarity = (
            compression(name, item["frames"], scores) if name in scores else ("见下文", "见下文")
        )
        level = peak = "无声"
        if item["audio"]:
            rec = read(name + "-audio")
            key = "mix" if seconds == 60 else name.removesuffix("-preview").removesuffix("-draft")
            assert checksum(Path("output/audio", key + ".wav")) == rec["source_sha256"]
            assert rec["aac_samples"] == 48000 * seconds and rec["mix_correl"] > 0.98
            sounds[name] = rec
            level = f"{rec['decoded']['integrated_LUFS']:.1f}"
            peak = f"{rec['decoded']['true_peak_dBTP']:.1f}"
        rows.append(
            f"| [{name}](../{file}) | {height}p | {item['frames']:,} | {snr} | {similarity} | {level} | {peak} |"
        )
    return rows, sounds, sum(m["frames"] for m in media.values())


def picture_rows():
    quality = read("final-quality")
    assert set(quality) == set(clip_count)
    data = read("stills")
    assert set(clip_count) == set(data)
    rows = []
    for shot, n in clip_count.items():
        q = quality[shot]
        assert q["frames"] == n and not q["static"] and q["min_contrast"] > 5
        assert q["draft_match"]["frames"] == n and not q["draft_match"]["failures"]
        assert q["max_black_area"] < 0.20 and q["max_white_area"] < 0.05
        name = (
            "番外" if shot not in offset else f"{offset[shot] * 24 + 1:,}–{offset[shot] * 24 + n:,}"
        )
        low, high = q["mean_luma_range"]
        fast = "、".join(map(str, q["fast_changes"])) or "—"
        rev = "、".join(map(str, q["single_frame_luma_reversals"])) or "—"
        rows.append(
            f"| [{titles[shot]}]({shot}-audit.json) | {name} | {n} | {low:.1f}–{high:.1f} | {q['max_delta_frame']} | {fast} | {rev} | [{data[shot]['frame']}](../{data[shot]['path']}) |"
        )
    tested = sum(q["draft_match"]["frames"] for q in quality.values())
    worst = max(q["draft_match"]["max_new_black_area"] for q in quality.values())
    return rows, quality["street"]["gate_street_cut"], tested, worst


def assembly():
    rows = []
    for profile, name in (("draft", "预演"), ("proxy", "代理"), ("final", "全清")):
        d = read(profile + "-edit")
        checks = read(profile + "-edit-pixels")
        assert d["relative_paths"] and d["clips"] == len(count) and d["frames"] == 1440
        assert (
            d["audio_tracks"] == 3
            and d["samples_per_channel"] == 2880000
            and not d["padding_samples"]
        )
        assert {715, 1305} <= {q["frame"] for q in checks}
        exact = max(q["max_code_error"] for q in checks if q["alpha"] == 1)
        fade = max(q["max_code_error"] for q in checks if q["alpha"] < 1)
        if profile != "proxy":
            assert exact == 0 and fade <= 2
        rows.append(
            f"| [{name}]({profile}-edit.json) | [{len(checks)}]({profile}-edit-pixels.json) | {exact:.2f} | {fade:.2f} | {d['audio_mix_max_error']:.3g} |"
        )
    return rows


def summary():
    pin = verify_inputs()
    stills.process()
    pictures, seam, tested, worst_black = picture_rows()
    films, sounds, decoded = movie_rows()
    album = read("album")
    assert album["index_sha256"] == checksum("index.html")
    rebuild = read("rebuild")
    assert set(rebuild["scenes"]) == set(clip_count) | {"gray", "environment"}
    assert all(not v["differences"] for v in rebuild["scenes"].values()) and all(
        rebuild["audio"].values()
    )
    conform = read("conform")
    assert len(conform) == 4 and max(q["max_linear_difference"] for q in conform) < 1e-7
    edited = read("edited-export")
    for name, h in (("proxy", 720), ("final", 1080)):
        recut = edited[name]
        assert recut["height"] == h and recut["frames"] == 35
        assert {1, 15, 30} <= set(recut["keyframes"])
        assert recut["max_frame_mean_rgb_difference"] < 5
        assert max(abs(gain - 0.37) for gain in recut["solo_foley_gain"]) < 0.0037
        assert min(recut["channel_correlation"]) > 0.99
    corr = min(min(row["channel_correlation"]) for row in edited.values())
    prores = read("prores")
    assert checksum(mezzanine.target) == prores["sha256"]
    assert prores["frames"] == 1440 and len(prores["chapters"]) == len(timeline)
    assert prores["chapter_language"] == "zh-Hans"
    pair = read("comparison")
    assert pair["worst_region_mean_error"] < 4
    rec = sounds["Bian-River"]
    events = []
    for action, label in (
        ("lid", "提盖"),
        ("bamboo", "夹住包子"),
        ("cash", "落掌"),
        ("toast", "碰盏"),
    ):
        e = rec["events"][action]
        near = offset[e["shot"]] * 24 + e["frame"]
        assert 0 <= e["decoded_transient_ms"] <= 21 and abs(e["decoded_lag_samples"]) <= 1
        events.append(
            f"| [{label}]({e['shot']}.jpg) | {e['shot']} · {e['frame']} | {near:,} | {e['seconds']:.3f} | {e['decoded_transient_ms']:.1f} | {e['decoded_lag_samples']} |"
        )
    repeat = read("repeat-pixels")
    repeat_rows = []
    for shot in picks:
        check_repeat(shot, repeat[shot])
        tests = repeat[shot]["tests"]
        frames = "、".join(str(q["frame"]) for q in tests)
        peak = max(q["max_code_error"] for q in tests)
        mean = max(q["mean_code_error"] for q in tests)
        repeat_rows.append(f"| {titles[shot]} | {frames} | {peak} | {mean:.7f} |")
    lines = [
        "# 汴水一日 · 精修版检查记录",
        "",
        f"正片 {len(timeline)} 镜、{sum(count.values()):,} 帧。双鸭番外另有 {clip_count['ducks']} 帧，慢镜头 {clip_count['slowcoin']} 帧。下列数字来自本版媒体与工程的实际检测。逐帧扫描由程序完成，构图和动作另看[分镜](story.jpg)、[动作拆解](coin.jpg)与[两版同步对照](../output/Bian-River-comparison.mp4)。",
        "",
        "## 出片",
        "",
        f"FFmpeg 解码 {len(films)} 个视频，共 {decoded:,} 帧。逐帧核对 24 fps 显示时间及先后顺序，各分钟版本在每个切点都有关键帧。画面为 H.264、BT.709、视频范围。有声版为 48 kHz 双声道 AAC。",
        "",
        "四个独立短镜的动作书签均对应视频关键帧。虹桥的灰模、空景和成片在第 1、45、62、120、158、202、221、240 帧都有关键帧，覆盖全部路线站位和动作书签。",
        "",
        "| 视频 | 高度 | 帧数 | 最低 PSNR-Y / dB | 最低 SSIM | LUFS | dBTP |",
        "|---|---:|---:|---:|---:|---:|---:|",
        *films,
        "",
        "两项压缩指标将 MP4 逐帧与经过同样色彩转换和淡入淡出的源序列对比。音量和真峰值测自解码音轨。各指标取值可能来自不同帧。详见[媒体清单与哈希](media.json)、[正片压缩记录](final-compression.json)及[预演压缩记录](proof-compression.json)。",
        "",
        f"对照片从两版正片重组抽验 {pair['frames']} 帧，逐帧核对两侧全景、局部和文字五个区域。最大的区域亮度平均绝对误差为 {pair['worst_region_mean_error']:.3f} 级。AAC 码流哈希与精修正片相同。[对照记录](comparison.json)",
        "",
        f"单独提供的 QuickTime 文件由原始 PNG 转为 4:4:4，逐帧编码，含 {len(prores['chapters'])} 个中文章节和从零开始的 24 fps 时间码。解码验证全部 {prores['frames']:,} 帧，最低亮度 PSNR 为 {prores['psnr']['y']['min_db']:.2f} dB。两声道各 {prores['samples_per_channel']:,} 个 24 位 PCM 采样与原始混音逐字节一致。[ProRes 记录](prores.json)",
        "",
        "## 原始分帧",
        "",
        "镜内帧从 1 开始。亮度取缩小至 256 × 144 后的单帧均值，范围为 0–255。「最大变化」是与上一帧平均灰度差最大的帧。「突变」指变化量超过局部中位数的 2.1 倍且大于 1.5 级。「反转」指均值偏离前后帧各超过 2 级且方向相反。这两列用于挑选回看片段，快速运动也会入列。",
        "",
        "| 镜头 | 正片帧位 | 帧数 | 亮度 | 最大变化 | 突变 | 反转 | 4K 帧 |",
        "|---|---:|---:|---:|---:|---|---|---:|",
        *pictures,
        "",
        f"各镜内部没有相邻帧在缩图亮度比较中完全重复。穿越城门时，切点两帧的差为周围帧间差中位数的 {seam['ratio']:.3f} 倍，平均亮度变化 {seam['mean_luma_shift']:+.3f} 级。见[门洞连拍](passage.jpg)和[逐镜统计](final-quality.json)。",
        "",
        f"另将 {tested:,} 张全高清分帧与有相同切点的低清预演对齐，计入片头、片尾淡变。两边均缩至 160 × 90，逐帧比较全幅和 16 × 9 个区域的 RGB。预演中三通道均值高于 45、成片中三通道均低于 12 的面积，最坏一帧占 {worst_black:.3%}。此项用于发现大块变黑、材质失效或明显错位，细线另用原尺寸重渲检查。",
        "",
        "## 音画对位",
        "",
        "| 动作 | 本地帧 | 正片帧 | 秒 | 起音距帧首 / ms | 解码偏移 / 采样 |",
        "|---|---|---:|---:|---:|---:|",
        *events,
        "",
        f"起音取解码后波形的瞬态，偏移是相对原始混音同一窗口的互相关结果。正片解码音轨与原始混音的全长相关系数为 {rec['mix_correl']:.6f}。[正片音轨](Bian-River-audio.json) · [独立递钱](coin-audio.json) · [双鸭的传播延迟](ducks-audio.json)",
        "",
        "## 剪辑与还原",
        "",
        "在 Blender 中重新读入剪辑，检查 14 段画面和三路声音的相对路径、时长、标记及淡入淡出，导出片段首中尾和接触帧，与对应素材比较。图像结果是 8 位 RGB 单通道的最大绝对误差。音轨结果是 24 位无损混音相对参考 WAV 的最大绝对幅值差，满幅为 1。",
        "",
        "| 工程 | 抽验帧数 | 全亮画面 | 淡入淡出 | 音轨 |",
        "|---|---:|---:|---:|---:|",
        *assembly(),
        "",
        "在临时副本中分割、挪动和缩短片段，再换回全高清分帧。对照递钱和碰杯的四个源帧，同时核对音量、淡入淡出曲线与标记。[重新关联测试](conform.json)",
        "",
        f"另从实际改剪的副本导出第 701–735 帧。在递钱上叠放 15 帧举杯画面，确认导出的两个分辨率都在片段第 15 帧切入、第 30 帧切回。将全部 35 帧缩至 320 × 180，逐帧对照源图。只留动作声，音量设为 0.37，解码后与原动作声的最低单声道相关系数为 {corr:.6f}。[重剪测试](edited-export.json)",
        "",
        "## 乱序重渲与重建",
        "",
        f"为 {len(picks)} 个镜头分别另起 Blender 进程，打乱帧序重渲 {sum(map(len, picks.values()))} 帧。将原尺寸 RGB 与交付分帧逐通道对比。最大值和平均值两列分别列出各镜最差一帧的误差，单位均为 8 位色阶。",
        "",
        "| 镜头 | 渲染顺序 | 最大误差 | 平均误差 |",
        "|---|---|---:|---:|",
        *repeat_rows,
        "",
        f"从空白工作目录重建 {len(rebuild['scenes'])} 个场景。指定帧的几何与变换检查结果一致，声音时刻表、增益和七份 WAV 与原件字节一致。冻结清单含 {len(pin)} 个输入。放映页检查 {album['links']} 条文件路径、{album['bookmarks']} 个动作点、{album['stills']} 张剧照。",
        "",
        "[重渲误差](repeat-pixels.json) · [重建检查](rebuild.json) · [剧照来源](stills.json) · [输入校验](locked-inputs.json) · [放映页](album.json) · [实测用时](timing.md) · [重建步骤](../docs/workflow.md)",
        "",
        "本记录描述所列设备、镜头、采样和帧位。其他驱动可能产生不同像素值。改动角色、材质或机位后请重新检查。",
        "",
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    report = summary()
    dest = Path("review/summary.md")
    temporary = dest.with_suffix(".partial.md")
    temporary.write_text(report)
    temporary.replace(dest)
    print("Published", dest)
