# 汴水一日　精修版

顺着柳湾的水声穿过虹桥，停在一桩早点买卖前。等到楼上两盏茶轻轻一碰，再隔着柳梢回望来路。

[打开离线放映页](index.html)　·　[直接播放正片](output/Bian-River.mp4)　·　[两版同步对照](output/Bian-River-comparison.mp4)

![从柳湾到虹桥，再从街市转入茶楼](review/master.jpg)

## 观看

正片共 14 个镜头，60 秒，1920 × 1080，24 帧/秒。人物采用木偶和陶塑的造型。河桥段取意于《清明上河图》，故事、建筑尺度、器物细部与表演均含艺术设定。

解压整个文件夹，在浏览器里打开 `index.html`。放映页不需要服务器。切换精修版、初版、同步对照时保留当前位置。用左右方向键逐帧查看，用 L 循环当前镜头，用 C 开关画面与声音说明。原片没有烧入文字。禁用脚本时可以使用浏览器原生播放器，影片与剧照也都提供直接链接。

| 片段 | 值得停下来的地方 | 工程与剧照 |
|---|---|---|
| [舟过虹桥 · 10 秒](output/city.mp4) | 选独立短镜，点俯视图定位。灰模、空景、成片可同帧切换 | [场景](city.blend) · [运镜图](review/bridge-guide.jpg) · [4K 剧照](output/stills/02-city.png) |
| [掌中钱 · 3 秒](output/coin.mp4) | 第 41 帧松指，第 43 帧落掌 | [场景](coin.blend) · [动作拆解](review/coin.jpg) · [4K 剧照](output/stills/07-coin.png) |
| [掌中钱 · 1/12 速](output/slowcoin.mp4) | 另用 105 mm 机位拍四分之一秒。第 15 帧离手，第 43 帧落掌。无声 | [场景](slowcoin.blend) · [慢镜拆解](review/slowcoin.jpg) · [4K 剧照](output/stills/16-slowcoin.png) |
| [双鸭戏水 · 5 秒](output/ducks.mp4) | 第 49 帧和 77 帧各有一滴水悬在空中。只留水岸声音 | [场景](ducks.blend) · [动作拆解](review/ducks.jpg) · [4K 剧照](output/stills/15-ducks.png) |

虹桥和递钱是正片里的独立选段。双鸭和铜钱慢镜单独放映，正片时长保持一分钟。16 张剧照由同一批三维场景按 3840 × 2160 另行渲染，放映页内点图可以按原尺寸查看。

[初版正片](versions/edition-01/output/Bian-River.mp4)　·　[中文字幕](output/Bian-River.zh-Hans.vtt)　·　[全部剧照](output/stills/)　·　[镜头索引](review/story.jpg)

## 剪辑母版

单独提供的 `output/Bian-River-master.mov` 为 1080p ProRes 4444，带 14 个中文章节、24 fps 时间码和 24 位 PCM 立体声。适合在剪辑软件里直接切分或调色。三个压缩包不重复收录这份大文件。用完整包可以[从原始图像重出](docs/workflow.md#剪辑母版)。

## 打开工程

| 文件包 | 适合用途 | 内容 |
|---|---|---|
| `Bian-River-viewer.zip` | 展示、对照与保存剧照 | 放映页、正片、初版、对照片、独立短镜、灰模、空景、字幕和 4K 剧照 |
| `Bian-River-source.zip` | 修改场景，重剪短片 | 再含 18 个可编辑场景、720p 代理剪辑、生成脚本、独立音轨、制作说明与检查记录 |
| `Bian-River-full.zip` | 逐帧精修与全清剪辑 | 再含 1,440 张正片 PNG、120 张水鸭 PNG、72 张慢镜 PNG 和全高清剪辑工程 |

- 剪辑打开时停在虹桥。按 Shift + ← 可回到片头。
- [轻量剪辑](Edit-proxy.blend) 用 14 段逐帧独立编码的 720p 代理视频，淡入淡出可改。音频沿用原始分轨。
- 完整包中的全高清剪辑 `Edit-final.blend` 引用 `renders/final` 中的图像序列。完整包还可以把剪过的轻量工程重新关联到原始分帧，见[剪辑与还原](docs/workflow.md#代理剪辑换回分帧)。
- 编辑前请先另存。配置制作环境后，用 `./film export My-cut.blend output/My-cut.mp4` [导出另存的剪辑](docs/workflow.md#导出另存的剪辑)，保留改动过的切点和声音。
- 每个同名镜头工程都可独立打开。镜头本地帧号从 1 开始，与放映页标题旁的数字一致。移动剪辑工程时保留原目录结构。
- [环境](output/audio/ambience.wav)、[动作](output/audio/foley.wav)、[配乐](output/audio/music.wav) 和[正片混音](output/audio/mix.wav)均为 48 kHz、24 位、双声道。独立短镜另有[虹桥](output/audio/city.wav)、[递钱](output/audio/coin.wav)、[双鸭](output/audio/ducks.wav)混音。

## 制作与检查

[参考与布局](docs/design.md)　·　[分镜与预算](docs/storyboard.md)　·　[素材与脚本索引](docs/assets.md)　·　[各轮修改](docs/changes.md)　·　[重建操作](docs/workflow.md)

[灰模](output/gray.mp4)　·　[空景](output/environment.mp4)　·　[虹桥 720p 预览](output/city-preview.mp4)　·　[接触测试](output/contact-test.mp4)　·　[全片预演](output/Bian-River-draft.mp4)　·　[番外预演](output/ducks-draft.mp4)　·　[慢镜预演](output/slowcoin-draft.mp4)

[质量复核](review/summary.md)　·　[逐帧回看](review/sequence-review.jpg)　·　[放映页实测](review/playback.json)　·　[实测耗时](review/timing.md)　·　[冻结输入](review/locked-inputs.json)　·　[媒体记录](review/media.json)

工程使用 Blender 4.5.17 LTS。日常打开场景、剪辑或放映无需执行构建脚本。需要改参数和重新生成时，请先另存副本。每个压缩包的根目录都附有 `SHA256SUMS`，可在解压后用 `shasum -a 256 -c SHA256SUMS` 核对文件。
