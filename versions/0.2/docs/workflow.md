# 《虹桥一霎》制作与续跑

从项目根目录进入 `versions/0.2`。命令中的输入、输出和缓存都按该目录定位。

## 继续渲染

```sh
./make status
tail -n 8 work/log/frames.log
```

`status` 统计当前版本、场景和渲染设置对应的帧。程序按镜头重启 Blender，启动和检查已有画面时日志会暂时停止更新。12 月 16 日至 17 日的续渲记录在 `work/log/resume-film.log`。如果任务已在运行，无需再启动。

如果进程中断，保留 `work`，按顺序续跑。

```sh
./make render && ./make assemble && ./make screening
```

- `render` 按 `edit.json` 逐镜渲染 1,680 帧。Blender 核对已有图像的文件头、尺寸、色深、SHA-256、场景与采样数，跳过有效帧。不要在续跑时使用 `--force`。
- `assemble` 在每个镜头内单独处理相邻帧，再调色、合成和完整解码。中断时可以保留已校验的镜头缓存。成片是 `output/Rainbow-Bridge.mp4`，剪辑母版是 `output/Rainbow-Bridge.mov`。两者均为 2160 × 1080、24 帧/秒、70 秒，含 16 个章节。母版使用 ProRes 422 HQ 与 24 位 PCM。
- `screening` 读取解码记录和媒体散列，提取索引图，更新本版和根目录放映页以及两份校验清单。有正式媒体但校验不全时会停止。出片前可从已有的有声分镜与首镜样片重建预览页。
- 单独运行 `./make frames` 复核原始图像，`./make probe` 全片解码复核。回到项目根目录可用 `./project verify 0.2 --full` 校验本版。

正式渲染用 Cycles、24 采样、16 位 PNG，画面带运动模糊。原始图像和 16 位后期缓存都放在 `work/`，后期缓存共约 23.5 GB。不同场景与采样设置使用独立缓存。正式渲染中请保留场景输入，等待这一轮结束再调整镜头或模型。

## 从制作源重建

本机使用 Blender 4.5.17 LTS、Python 3.11、FFmpeg 与 ffprobe。制作脚本优先使用本版 `.venv`，Blender 优先使用共享的 `.tools`。换机可用 `BLENDER` 指定可执行文件，按 `requirements.txt` 建立 Python 环境。苹果平台默认用 Metal，其他平台默认用 CPU。完整构建顺序如下。

```sh
./make build
./make geometry
./make sound
./make atlas
./make studio
./make render
./make assemble
./make screening
```

`scenes/Rainbow.blend` 内含独立场景、摄影机与角色动画。用 `./make preview scroll` 可试渲“虹桥一霎”一镜，`./make sample reach` 从首镜“汴水来舟”的正式帧生成有声样片。渲染与试渲共用锁。高分辨率剧照另用 `./make stills`。

[分镜与时码](../output/shots.csv)　·　[几何检查](../review/geometry.json)　·　[声音检查](../review/sound.json)　·　[分镜试片记录](../review/storyboard.json)　·　[原始帧记录](../review/frames.json)　·　[母版与正片对照](../review/cinema.json)

## 本地放映检查

本机的 `.tools/browser` 提供 Playwright。进入版本目录运行 `node tests/screening.cjs` 和 `BROWSER=webkit node tests/screening.cjs`，检查 16 个镜头跳转、字幕、循环、离线链接和不同宽度下的布局。读卷与工坊分别使用 `tests/atlas.cjs`、`tests/studio.cjs`。
