# 《纸燕过虹桥》放映与制作

[放映页](../index.html)　·　[五分钟正片](../output/Paper-Swallow.mp4)　·　[船桨对照](../review/oars-in-motion.mp4)　·　[分镜表](../output/shots.csv)

从项目根目录进入 `versions/0.3` 运行本页中的制作命令。原来的《虹桥一霎》仍在 `versions/0.2`。本版的 70 秒修复短片、五分钟故事片、慢镜头及制作文件都放在 0.3 目录里。

## 放映

| 文件 | 内容 |
| --- | --- |
| [Paper-Swallow.mp4](../output/Paper-Swallow.mp4) | 05:00，2160 × 1080，24 帧/秒。画面带 23 条中文心声字幕，可单独拷贝播放。 |
| [Paper-Swallow-Share.mp4](../output/Paper-Swallow-Share.mp4) | 同时长的中文字幕分享版，1440 × 720，文件小于 100 MB。保留原有六章和 AAC 音轨。 |
| [Paper-Swallow-Clean.mp4](../output/Paper-Swallow-Clean.mp4) | 同样的剪辑和原声，保留开场片名。放映页用这一版，可选中文、英文、中文含音效或关闭字幕。 |
| [Paper-Swallow.mov](../output/Paper-Swallow.mov) | 10 位 ProRes 422 HQ 剪辑母版。保留开场片名，省去心声字幕。 |
| [Paper-Swallow.wav](../output/Paper-Swallow.wav) | 《三声为约》，48 kHz、24 位双声道。十一条分轨都从 00:00 起对齐，见 [stems](../output/stems/)。 |
| [Rainbow-Bridge.mp4](../output/Rainbow-Bridge.mp4)　[母版](../output/Rainbow-Bridge.mov) | 《虹桥一霎》船桨修复版，01:10，16 个原机位和原声，另有 [短片镜头表](../output/Rainbow-Bridge-shots.csv)。 |

心声字幕采用小满的第一人称。片中有原创配乐、船工呼应和环境声，没有对白配音。外置 [中文 SRT](../output/captions/Paper-Swallow.zh-Hans.srt) 和 [英文 SRT](../output/captions/Paper-Swallow.en.srt) 可配合无字幕版使用。静音时可选[中文含音效 SRT](../output/captions/Paper-Swallow.zh-Hans.cc.srt) 或 [WebVTT](../output/captions/Paper-Swallow.zh-Hans.cc.vtt)。这条字幕保留 23 句心声，加上 36 条声音提示，木轮和船舷的三声暗号各有标注。播放器用左右箭头逐帧查看，L 循环本镜，C 切换字幕。按片中时间打开指定画面可用 [#frame-3586](../index.html#frame-3586)。

## 六章选看

| 入点 | 篇章 | 镜头 | 画面复核 |
| --- | --- | --- | --- |
| 00:00 | [三声为约](../index.html#chapter-1) | 01–09 | [从柳下等船到点睛](../review/sequence/01-09.jpg) |
| 00:50 | [一双红尾](../index.html#chapter-2) | 10–18 | [双环结、放飞与望城](../review/sequence/10-18.jpg) |
| 01:35 | [追风](../index.html#chapter-3) | 19–27 | [断线、果摊与桥头](../review/sequence/19-27.jpg) |
| 02:17 | [虹桥一霎](../index.html#chapter-4) | 28–46 | [驶近虹桥](../review/sequence/28-37.jpg)　[落桅过桥](../review/sequence/38-46.jpg) |
| 03:39 | [拾燕](../index.html#chapter-5) | 47–54 | [红绸落水，青布补翅](../review/sequence/47-54.jpg) |
| 04:22 | [两人一线](../index.html#chapter-6) | 55–61 | [夕阳下的埠头](../review/sequence/55-61.jpg) |

[选帧总览](../review/story.jpg)取自无字幕版。上表中的七张长图每行展示正式中文字幕版中某一镜的首帧、选帧和末帧。画面从第 1 帧起计，时码从 00:00:00:00 起计。[剪辑表](../output/Paper-Swallow.edl)按 24 帧非丢帧时码写入，每个出点均不含该帧。每个镜头的起点均为关键帧。

## 复查挥桨

- 长版第 30 镜 [橹声](../index.html#shot-hull) 从 02:27 到 02:31，短版对应 00:10 到 00:14。长版第 3586 帧、短版第 298 帧和[船模的 12.375 秒](../studio/index.html#pass-12.375)对应同一时刻。
- 在[看桨](../index.html#oars)中点击 244、250、292、298、310 或 316，左右对照和修复短片会同时停在所选帧。点“逐格看挥桨”可以从这个位置往前或往后看，再用下方的链接跳到正片同一刻。
- [挥桨的六个瞬间](../review/oar-six.jpg)列出原近景中出现偏移的全部六帧。每一行先找到那位船工，再顺着双手看下去。图中的数字是掌心握点与桨柄对应位置在 2160 × 1080 原画上的投影距离，取两手中较大值。[原片](../review/oar-grip-before.json)最高约 210 像素，[修复后](../review/oar-grip-after.json)逐格检查四人的八只手，包含慢镜共 384 个时刻，最高不到 0.36 像素。
- [四处动作对照](../review/repairs.jpg)并排展示挥桨、系红绸、举纸燕和穿过集市四个动作。第一行左侧取自 0.2，后三行左侧取自新增镜头的试片。右侧均取自 5 分钟成片，同一行内两张图的取景范围一致。
- [左右同速对照](../review/oars-in-motion.mp4)取自 0.2 旧片和 0.3 修复短片，裁取相同范围。前 4 秒按原速，接着用 16 秒逐帧慢放，最后 2 秒定格在第 298 帧。它保留了原始帧间距，便于对照。
- [连续慢镜头](../review/oar-detail.mp4)为修复后同一机位的独立重拍。每秒取 96 个场景时刻，以 24 帧/秒播放，完整 16 秒，静音。原有 96 张画面直接取自修复底片，另 288 张从三维场景按 1/96 秒重新求值。水面、摄影机与船上动作共用同一时间。详见[慢镜记录](../review/oar-detail.json)。放映页的[看桨](../index.html#oars)可以打开“逐格看挥桨”。左右键每次移动 1/96 秒。选择“定位第 298 帧”后，点左下方的链接就能回到长片第 3586 帧。
- [旧版](../review/sweeps-before.json)和[本版](../review/sweeps-after.json)均逐帧检查四柄木橹的局部旋转。旧版收桨时部分欧拉角跨过边界，桨叶会在一帧内翻面。现在将转轴方向和翻桨角合成连续四元数，按帧烘焙。短片 1,680 帧中，桨尖偏离设计路径超过 5 厘米的帧数由 101 降至 0。最大单帧转角由约 179.2° 降至 7° 以内。
- 每次曝光只求一个时刻，64 次空间采样共用同一瞬间。关掉运动模糊，逐帧调色，去掉光流混合。长短版的挥桨近景使用同一份底片，调色后、压缩前的画面用 SHA-256 比对。
- [新旧帧号和解码检查](../review/oar-registration.json)还单独列出了旧版桨尖偏离路径的 101 个时刻，包括当时桨不在画面里的时刻。对长短两部 MP4，分别从各自使用的底片重新调色，核对整帧画面及运动边缘的时间位置。
- [成片逐帧复核](../review/oar-pixels.json)覆盖短片两版、长片四版和四倍慢镜头。将近侧两支桨的桨杆、桨叶逐帧投影到画面，取当帧和相邻帧的[取样范围](../review/oar-windows.json)并集。对亮度变化足够明显的像素，分别计算成片与当帧、前一帧和后一帧底片的亮度差。记录中的 `relative_error` 是相对当帧的均方根误差除以相对邻帧的均方根误差。越接近零，运动边缘越贴合当帧。这项检查用于发现错帧或明显的帧间混合，无法排除播放设备自行补帧造成的拖影。

## 有声选段

[开场 27 秒](../review/opening.mp4)从两只燕子掠水飞过，演到爹给小满留下两条红绸。下列四段按正片的顺序单独导出，头尾的声音略作淡入淡出。需要连续剪辑时请使用母版。

| 正片时间 | 选段 | 时长 |
| --- | --- | --- |
| 00:00 – 01:35 | [第一、二章《三声为约》《一双红尾》](../review/first-flight.mp4) | 95 秒 |
| 01:35 – 02:17 | [第三章《追风》](../review/chase.mp4) | 42 秒 |
| 02:17 – 03:39 | [第四章《虹桥一霎》](../review/crossing.mp4) | 82 秒 |
| 03:39 – 05:00 | [第五、六章《拾燕》《两人一线》](../review/reunion.mp4) | 81 秒 |

第四章沿用 70 秒短片的十六镜。小满唤船、船工收绳、小满在桥洞前敲暗号各占 4 秒。两版过桥段的声音也分别编排。

## 场景和原声

[分镜表](../output/shots.csv)列出每一镜的场景文件、场景内的帧号、起止时码和画卷参考。45 个新增镜头各有一个独立的 Blender 文件。另有 [Crossing.blend](../scenes/Crossing.blend) 和 [Continuity.blend](../scenes/Continuity.blend)，分别保留原过桥段、加入小满和纸燕的过桥段。九个能看见新增角色或道具的旧机位取自后一个场景。第 4 章插入的唤船、绳紧和屏息镜头独立计时。不要用固定的时差推算整章船位。

- [动作检查](../review/movement.json)遍历 47 个场景内带动画的旋转及位移通道。快速转动的线轮和橘子也保留在记录里。
- [袖口检查](../review/wardrobe.json)逐一测量近景人物袖口在关键姿势之间的宽窄变化。点睛、系结、举燕和打捞时的袖口改用沿手臂平稳转动的截面。船上挑起纸燕的手逐帧跟随竹钩。
- [相拥时的手臂接触](../review/embrace.json)逐帧比对小满右臂和父亲左臂的表面。她先抬手，爹从下方伸过来接住她。第 58 镜共 144 帧，两条手臂的表面没有穿插。第 32 至 115 帧之间，她手掌和手指上最靠近青袖的一点与袖子的距离始终小于 2 毫米。
- [大手和小手](../review/reunion-study.jpg)对照初拍和重拍的接住、松开和同握。第 60 镜的[线轮检查](../review/reel-hands.json)检查两人同侧的手臂以及父亲双手与轮柄、转盘的间隙。两只小手握住木柄，大手从上面合拢。第 14 帧至第 75 帧之间，两侧手掌和手指的最近距离都在 2 毫米以内。
- [镜头遮挡检查](../review/sightlines.json)检查每帧中心和四周共五条视线。第 12 镜重排了行人经过摊位的时间，避免小满和纸燕被挡住。
- [裁布和补翅的手势](../review/handwork.jpg)取自第 52、53 镜初拍和重拍的同一时刻。食指稳住剪柄，两指跟着剪环开合。缝翅时拇指和食指扶住转动的针，另一只手按住青布。两列都取自调色前的底片。[缝翅选帧](../review/seam.jpg)另列出从进针到提线的 16 个时刻。
- [场面连续性](../review/bridge-poses.json)对照过桥插入镜头和原镜头中保留的 259 位人物。[过桥动作检查](../review/bridge-props.json)逐帧比对九个过桥远景和六个新机位中的船身、父亲和四支桨。小满到达栏杆后检查站位，纸燕被钩住后检查挂点。[接触检查](../review/props.json)记录橘子滚动和换手。[几何复核](../review/geometry.json)包含过桥的落脚、接触和净空检查。
- [原声记录](../review/score.json)列出乐器、音效、时间点与响度。[动作取样](../review/performance.json)将脚步、线轮、落果和水珠与动作对齐。[三声暗号](../review/knocks.json)将木轮和船舷的 24 次敲击逐个与编排时间比较。故事版和短片分别保留独立的 WAV 混音与分轨。

## 续跑

制作使用 Blender 4.5.17 LTS、Python 3.11、Apple Metal、CoreText、FFmpeg 和 ffprobe。普通播放不需要完整制作环境。渲染与中文排字使用本地 macOS 工具链，共享的 `.tools` 提供 Blender 和测试浏览器。可用 `BLENDER`、`PYTHON` 指定其他可执行文件，Python 依赖见 [requirements.txt](../requirements.txt)。本地浏览器回归使用 Node、Playwright Core 1.66、Chrome、WebKit、glTF Validator 和 Swift 的 AVFoundation。

已具备片场、声音与工具链时，可用下列命令检查进度、续渲或重新导出。

```sh
./make status
./make render
./make film finish
./make film share
./make film review
./make film oars
./make film screen
./make film prints
./make film audit
./make film package
```

- `./make render` 检查场景、渲染程序和已有素材的散列，跳过已通过的镜头。也可用 `./make render hull` 或 `./make render choice` 只处理指定镜头。分步拍摄命令是 `./make film bridge`、`./make film render`、`./make film inserts` 和 `./make film negative`。有选择地重拍之后，先执行 `./make frames` 更新底片清单。
- 每镜底片保存在 `work/negative` 或 `work/feature-negative`，为 FFV1 12 位 RGB 4:4:4。渲染器将无损压缩前后的图像逐字节校验。运行中可创建 `work/pause-render` 在帧边界暂停，续拍前移走该标记。续拍时保留 `work` 里的底片和临时帧。
- `./make film measure` 复核两版船桨的运动、掌心和桨柄的对应位置、人物姿势、袖口、橘子和近处遮挡。只在镜头或动作有变时需要重新测量。
- `./make film sound` 合成长版，`./make sound` 合成原过桥段。重拍后可用 `./make film restore` 更新过桥短片，再用 `./make film comparison` 和 `./make film detail` 生成挥桨对照、六帧对照图与高速镜头。对照依赖同一项目下 0.2 的原片和片场。
- `./make film finish` 分别从底片生成中文字幕版和无字幕版。后者和 ProRes 母版从同一条高位深画面流输出。重做整卷可用 `./make film finish again`。单镜试听可用 `./make sample hull`。选段可用 `./make film extract skim higher first-flight`、`./make film extract gust find chase`、`./make film extract reach part crossing` 和 `./make film extract loose home reunion`。
- `./make film share` 用两遍编码生成 720p 分享版，逐帧对照正片，检查章节、关键帧及音轨。参见[分享版记录](../review/transfer.json)。
- `./make film oars` 从 `Crossing.blend` 重新测量轮廓位置，再逐帧核对七份输出的挥桨近景，也会核对十六个机位中原来偏移的 101 个时刻。只检查修复短片时用 `./make film oars --short`，临时结果保存在 `work/qa/oar-short-test.json` 和 `work/qa/oar-plate-registration.json`。
- `./make film review all` 完整解码长短两版，检验色彩标签、时间戳、章节、关键帧、字幕区域以及母版音频与混音的一致性。查看[全片记录](../review/cinema.json)、[短片记录](../review/restoration-check.json)和[播放检查](../review/playback.json)。
- 本机保留了 `work/glove/before` 里的初拍底片。重拍裁布和补翅后，可用 `.venv/bin/python -B src/handwork.py` 更新这两镜的对照图。使用 `.venv/bin/python -B src/handwork.py reunion` 从 `work/hug/before` 和 `work/reel/before` 中保留的初拍底片与新底片生成《大手和小手》。
- `./make film screen` 生成放映页，`./make film prints` 输出七张连续分镜图。本项目中保留了修正前的试片 `work/tailor/before/first-flight.mp4`，制作分镜图时还会用它和 0.2 正片生成四处修复对照。`./make film audit` 实测本地网页和媒体。最后用 `./make film package` 写入版本信息和清单。回到项目根目录，通过 `./project verify 0.3 --full` 复核整个版本。

## 改片

[故事与镜序](../src/story.py)是长版时间线。[过桥剪辑表](../edit.json)保留原片 70 秒的时钟。[字幕](../assets/paper-swallow.json)记录中英文本和秒数。[音效字幕](../assets/sound-captions.json)按原声分轨、动作名称和起音时刻匹配。可用 `./make film proof sign` 试拍，再用 `./make film build sign` 单独生成该镜头的片场。桥上角色或道具变动后，要用 `./make film coverage` 重建长版过桥片场，并重新做动作检查。修改某个镜头的源代码后，先重建相应的 Blender 场景，再渲染。已保存的场景都带原生关键帧，不依赖打开文件时运行脚本。

如需从制作源整体重建，可以运行 `./make film all`。它会重建片场，并从头执行渲染、声音、导出和复核。仅续跑时请使用前一节的命令。
