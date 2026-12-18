---
name: qingming-cut
description: 用五句独立普通话对白、环境混音与净画面合成《第三声》的 17 秒练习片，或用配套 Reels 剪出 4 分钟故事版和 7 分 30 秒长卷版。适用于对白增益试听、击鼓和口哨同步、三轨字幕与整片解码验证。
---

# 让观众听懂暗号

先分清用户要试听、练习混音，还是剪出两版全片。将 SKILL_DIR 换为本文件所在目录的绝对路径，在工作区向新目录写入结果。Python 3.9+ 可单独生成 WAV 与字幕，制作视频还需要 PATH 中的 ffmpeg 和 ffprobe。

## 柳树下的混音

```sh
python3 "SKILL_DIR/scripts/cut.py" demo --out reference
python3 "SKILL_DIR/scripts/cut.py" demo --gain three=-6 --out quieter
```

先交付原混音，再按要求试听改版。只有声音需求时加 `--audio-only`。用[逐句入点](assets/take.json)对照第 184、195 帧落槌和第 225 帧的哨声，注意口哨与“第三声，归我”之间的空隙。原版要求 mix.json 中 match 为真。调节音量后应报告哪句变化了，保留基准版。

## 全片剪辑

有配套 Reels 时，将 REELS_DIR 换成含 order.json 的目录。原顺序用于复现成片。自行改顺序应随之重排声音、章节和字幕。

```sh
python3 "SKILL_DIR/scripts/cut.py" story --reels "REELS_DIR" --out short
python3 "SKILL_DIR/scripts/cut.py" scroll --reels "REELS_DIR" --out long
```

逐版核对时长、帧数和字幕。脚本完成解码检查后才会把临时文件改成正式文件名。交付 MP4 和验证结果，说明全片使用 1280 × 640 教学素材。缺少 Reels 时可先完成 17 秒练习。参见[声音与交付](references/mix.md)。

示例请求　“做两版柳树下的样片，只把哥哥说‘第三声，归我’的音量调低 6 dB，鼓和哨声保持原样。”
