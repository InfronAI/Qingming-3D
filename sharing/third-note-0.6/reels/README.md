# 《第三声》0.6　全片剪辑练习素材

配套 Qingming-0.6-Skills 使用。将含 order.json 的 Reels 与 Qingming-0.6-Skills 并排放置。从 Qingming-0.6-Skills 中运行下列命令。需要 Python 3.9+、ffmpeg、ffprobe 和两个尚未创建的输出目录名。

```sh
python3 run.py check ../Reels
python3 run.py story --reels ../Reels --out my-story
python3 run.py scroll --reels ../Reels --out my-scroll
```

pictures 内有 63 段无声画面，每秒 24 帧，1280 × 640。按 order.json 的 story 或 scroll 选择顺序。sound 内有两个版本各自的对白与音乐音效分轨，captions 内有章节元数据和中英、中文音效字幕。故事版选用 26 场，长卷版保留 63 场。素材经过压缩，适合练习剪辑。

人物与对白为原创虚构，普通话由 AI 合成。
