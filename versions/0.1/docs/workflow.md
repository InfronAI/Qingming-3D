# 修改、重建与交付

## 只看影片或剪辑

放映页需要和 `output`、`versions` 一起移动。单独拷贝 MP4 也能播放。精修版和独立短镜的同名 `.zh-Hans.vtt` 文件用于支持外挂字幕的播放器。放映页把字幕数据放在页面内，可直接从本地文件打开。

剪辑工程打开时停在虹桥第 6 帧，时间线为第 126 帧。要从片头看起可按 Shift 加左方向键回到起点。只有虹桥片段被选中，场景组用颜色区分。画面在第 1 通道，环境、动作和音乐分别放在第 2 至 4 通道。镜头标题和动作点都放在时间线标记上。计时以 24 帧/秒为准。第 715 帧就是 29 秒又 18 帧，对应 `coin` 第 43 帧。第 1,305 帧是 54 秒又 8 帧，对应 `cups` 第 33 帧。

先另存一份再改。直接调整画面、剪辑、灯光和材质只需 Blender。修改本地脚本后重建会覆盖同名场景，重出片也会生成新的默认剪辑，另存的副本可保留自己的剪法。

## 制作环境

以下命令都在项目根目录执行。原制作机为 Apple M1 Pro，16 GB 统一内存，macOS arm64。使用 Blender 4.5.17 LTS、Cycles Metal、Python 3.11、FFmpeg 9.0.2 和 ffprobe。安装 Python 3.11 和带 libx264 和 prores_ks 编码器的 FFmpeg 后运行下列命令。

```sh
./scripts/bootstrap.sh
```

脚本创建项目内的 Python 虚拟环境并安装 [requirements.txt](../requirements.txt)。Apple Silicon 上会下载并核对 Blender 官方镜像。其他平台或已有 Blender 时，先将 `BLENDER` 设为 4.5.17 的可执行文件绝对路径。渲染设备从 [config.json](../config.json) 读取，也可以在命令前加 `DEVICE=CPU`、`DEVICE=METAL`、`DEVICE=CUDA` 或 `DEVICE=OPTIX`。设备须由本机 Blender 支持。随包的启动脚本需要 POSIX shell，其他机器和驱动的渲染结果可能略有区别。

## 代理剪辑换回分帧

在完整包中打开 `Edit-proxy.blend`，将自己的剪辑另存到项目根目录，例如 `My-cut.blend`。可以剪切、移动和缩短原速片段，调整声音和叠化透明度。若之前在源文件包工作，将另存的剪辑放到同版完整包根目录再执行。

```sh
./blend My-cut.blend --python-exit-code 1 -P scripts/conform.py -- My-cut-HD.blend
```

脚本按片段实际入点和出点寻找 1080p PNG，保留片段名、轨道、时间标记、淡入淡出曲线与声音，另存为未占用的新文件名。转换后只有剪辑中可见的源帧，需要向前或向后扩展素材时回到原代理工程修改。移动片段后若要让标记跟着动作走，请在代理时间线同时移动标记。变速、倒放、定格、裁切、变换、特效条或嵌套片段不在此转换脚本的支持范围内，这些效果可放到全高清工程再做。

## 导出另存的剪辑

将修改保存到自己的剪辑工程。以下第一行导出轻量剪辑的整个场景范围，第二行只导出全高清剪辑的第 701 到 735 帧，含首尾，共 35 帧。文件名有空格时用引号包住。

```sh
./film export My-cut.blend output/My-cut.mp4
./film export My-cut-HD.blend "output/手部特写 试剪.mp4" --frames 701 735
```

导出读取已保存的时间线，包括剪切、叠放、静音和音量调整。使用场景的起止帧和 100% 分辨率，忽略预览范围。请保持本片的 24 帧/秒、16∶9 完整画幅，宽高均为偶数。代理工程输出 720p，换回分帧后输出 1080p。文件包含 H.264 画面和 48 kHz AAC 立体声。声音和字幕跟随时间线的实际内容，原片外挂字幕不会自动重新对时。

请使用新文件名，给目标盘留出临时 PNG、无损混音与 MP4 的空间。本版一分钟全高清剪辑实测临时图像约 3.67 GB，建议至少留 6 GB，改剪后随内容和长度变化。脚本核对画面、声音、切点关键帧及工程文件校验值后才会交付新文件，退出时清理临时目录。`./scripts/master.sh` 用于按原分镜重建默认剪辑，自己的另存版用上面的 `./film export` 导出。

## 剪辑母版

完整包保留正片的原始图像和混音，可以单独生成或检查 `output/Bian-River-master.mov`。源文件包需要先渲染 14 个正片镜头。章节从每一镜的第一帧开始，章节文字标为简体中文，首帧时间码为 00:00:00:00。各播放器对章节的支持不同。

```sh
.tools/venv/bin/python scripts/mezzanine.py
.tools/venv/bin/python scripts/mezzanine.py --check
```

源图像为 8 位 RGB PNG，转换为 BT.709 视频范围的 10 位 4:4:4 输入后，以 ProRes 4444 编码，不含透明通道。较宽的编码位深没有增加原始图像的采样精度。这样可以保留细小彩色纹样的色度分辨率。该格式仍有压缩损失，逐像素修改可用原始 PNG。音频直接取自 `mix.wav`，无损封装为 24 位 PCM。生成后读取章节、时间码与每一帧显示时间，逐帧比较画面，逐字节核对音频。临时序列在系统临时目录创建，检查后自动移除。

## 单镜头试改

`./build` 负责生成，`./film` 负责渲染和拼接。只需要重渲已手工修改的镜头时跳过 build。单独试拍可直接写到新的目录。

```sh
./render city review/trial-bridge 720 CYCLES 8 1 62 120 158 202 240
./render coin review/trial-coin 1080 CYCLES 16 39-45
```

以上命令会略过目标目录内已经存在的帧。重新试验同一帧时请另取目录。下面示范从参数重建虹桥和递钱。

```sh
./build city
./build coin
./audit city coin
./film keys city coin
./film preview city --assemble
./film final city --assemble
./film final coin --assemble
```

[config.json](../config.json) 中的 `bridge_path` 每行依次为帧号、机位 XYZ 和目标 XYZ。修改建筑或人群后也要检查 `market` 和 `return`。重新制作番外时先构建 `creek`，再执行 `./build ducks`。此命令打开小河场景，在副本上加入新机位、喙部动作和水滴。

铜钱慢镜以 `coin.blend` 为起点，另存新机位和动作曲线。原速与慢镜以落掌为对齐点。原速动作改变后一起重建慢镜。

```sh
./build slowcoin
./blend --python-exit-code 1 -P scripts/inspect_slowcoin.py
./film final slowcoin --assemble
```

## 整套重建

[分镜表](../timeline.json) 中的顺序、时长与脚本里的动作和乐句相互配合。若改切点，应同步更新动作时钟、声音、字幕、剧照帧号和检查点。以下命令面向本版分镜。

```sh
./scripts/bench.sh gray environment creek city market fruit flour steam coin soup shop gate street toast cups return ducks slowcoin
./scripts/geometry.sh
./blend --python-exit-code 1 -P scripts/motion_cues.py
.tools/venv/bin/python scripts/audio.py
.tools/venv/bin/python scripts/clip_audio.py
.tools/venv/bin/python scripts/water_audio.py
./scripts/proof.sh
```

`geometry.sh` 逐项检查场景、运动轨迹与接触，并重新提取番外的声音位置。`motion_cues.py` 从七个外景工程导出脚步、船篙和水鸭的动作时刻。正片混音等于三条分轨相加后乘 `output/audio/gain.txt` 中的增益。虹桥、递钱各自调整电平与淡入淡出，双鸭另做一条无配乐水岸声。若改增益，需重新生成剪辑工程。

先检查灰模、空景、720p 虹桥、分镜和全片预演。下一步可先渲递钱这一镜并检查接触测试。该段截取 31–54 帧，覆盖松指前后的完整一秒。

```sh
./film final coin
.tools/venv/bin/python scripts/studies.py coin
```

## 冻结、交付与验证

核对随包的 [输入清单](../review/locked-inputs.json) 时执行第一条。改版时请先保存上一份清单和改动前的场景，再在新副本中执行 `scripts/pin.py --freeze`。原清单还在且内容已变化时，冻结命令会退出，避免抹掉先前的记录。

```sh
.tools/venv/bin/python scripts/pin.py
./scripts/master.sh
.tools/venv/bin/python scripts/repeat_pixels.py
.tools/venv/bin/python scripts/rebuild_test.py
.tools/venv/bin/python scripts/summary.py
.tools/venv/bin/python -m unittest discover -s scripts -p 'test_*.py'
```

`master.sh` 复用有效帧、补渲缺帧或损坏的帧，合成母版和独立短镜，重建两份剪辑、两版同步对照、4K 剧照与放映页。校验会覆盖媒体时间戳、关键帧、画面色彩标记、压缩误差、音轨、时间线、相对路径与剧照来源。若修改生成脚本后直接调整了 .blend，脚本重建测试可能与手动作品不同，请保留手工版本。

全高清分帧还会与同一版本的 360p 预演逐帧比对。改动机位或表演后，应先更新预演。程序把画面缩到 160 × 90，再将每个画面分成 16 × 9 个区域。全幅平均 RGB 误差超过 8 级、单区超过 40 级或新增黑区超过全帧的 0.25% 时，检查会列出帧号。天然的运动模糊也会造成差异，复查时请同时查看原图和前后帧。

在 `source.json` 里标有 `"persistent_data": false` 的镜头，批量渲染和补帧都会临时关闭 Cycles 跨帧数据复用，保存的场景不会被改写。推荐用 `./film final 镜头名` 补帧。手工渲染这几段时，也可在渲染属性的性能设置中关掉 Persistent Data。配套检查会重排帧序，在新进程里复拍并与交付的 PNG 比对。

`renders/final/镜头名/frame_0001.png` 是每镜第一张全清分帧。场景、渲染器或设置改变后，旧目录会加上 `-old-` 和时间戳保留。不要让两个任务同时写同一个镜头目录。校验命令只检查现有文件，完整包可在不重渲的情况下运行。

```sh
./film final --check
./film final ducks slowcoin --check
./blend Edit-final.blend --python-exit-code 1 -P scripts/check_edit.py
.tools/venv/bin/python scripts/repeat_pixels.py --check
.tools/venv/bin/python scripts/check_export.py
.tools/venv/bin/python scripts/stills.py --check
.tools/venv/bin/python scripts/verify_media.py
.tools/venv/bin/python scripts/check_album.py
```

三个交付包均用相对路径。每个 ZIP 在写完后会逐个读回文件，检查 CRC、SHA-256 和目录名称。搬迁测试会依次在带中文和空格的新路径解压，核对放映页、校验清单与剪辑，并在源文件包的临时副本中重建虹桥、递钱、双鸭和铜钱慢镜。测试所需临时空间至少应能放下一个解压后的完整包。

两个工程包都带有[虹桥俯视原图](../renders/guide/overhead.png)和机位对应记录。只改放映页文案、界面或字幕时，可以在完整包中运行 `.tools/venv/bin/python scripts/album.py`，再用 `.tools/venv/bin/python scripts/check_album.py` 检查。重出运镜图用 `.tools/venv/bin/python scripts/bridge_guide.py`。只要场景、俯视脚本和底图保持有效，就能复用这张图。

单独短镜的[动作点](../assets/moments.json)也用作视频关键帧。虹桥灰模、空景和成片另含 [config.json](../config.json) 中 `bridge_path` 的六个站位。移动书签帧号后，重新合成对应短镜和放映页，便于播放器直接跳到该帧。灰模和空景的制作命令为 `.tools/venv/bin/python scripts/studies.py gray environment`，没有对应预演分帧时会先补渲。

```sh
.tools/venv/bin/python scripts/package.py --all
.tools/venv/bin/python scripts/relocate.py
(cd output && shasum -a 256 -c SHA256SUMS)
```

制作目录下的 `.tools`、`review/detail` 和历史缓存留在本机。便携包带初版正片用于对照。完整的初版工程、上一轮修订和原始帧另存于本机 `versions`。
