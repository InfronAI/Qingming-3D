# 资产、来源与编辑入口

镜头编号采用 [timeline.json](../timeline.json) 中的短名。除参考画、字体和制作软件外，建模、动作、摄像、材质与合成声音均由本工程本地生成。没有调用外部生成服务，也不依赖在线播放。

| 内容 | 生成入口 | 调整位置 |
|---|---|---|
| 参考长卷 | [故宫数字文物库](https://digicol.dpm.org.cn/cultural/detail?id=4e1f69d35f7d419e9f1269e3a5fa2271) · [Wikimedia Commons 扫描件](https://commons.wikimedia.org/wiki/File:Alongtheriver_QingMing.jpg) | docs/scroll.jpg 仅作造型研究 |
| 任务和镜头依据 | [分享对话《视频制作解析与复现》](https://chatgpt.com/share/6b1fe3d9-22d4-83ea-b1a7-a9bdd815f6cf) | docs/design.md 与 docs/storyboard.md |
| 匾额、钱文、画题、图版 | [Noto Serif CJK TC Bold 2.003](https://github.com/notofonts/noto-cjk/blob/main/Serif/OTF/TraditionalChinese/NotoSerifCJKtc-Bold.otf) | [Market.otf](../assets/Market.otf) 用于场景内文字，创建后转为网格。[Labels.otf](../assets/Labels.otf) 用于图版。详见[字形子集声明](../assets/FONT-NOTICE.txt)和 [SIL OFL 1.1](../assets/OFL.txt) |

## 场景与表演

从 [build_scene.py](../build_scene.py) 进入，每个镜头独立保存。下表文件均在 [scripts](../scripts/) 内。可单独改一份场景副本，或改参数后重建相关镜头。[重建说明](workflow.md)列出了命令及顺序。

| 内容 | 脚本 | 可以调整的细节 |
|---|---|---|
| 场景装配 | scenes.py、organize.py、core.py | 命名集合、镜头长度、灯光与场景选择。默认种子 87177 |
| 通用形体与材质 | geom.py、forms.py、palette.py | 扫掠截面、网格、颜色、木纹与纸面 |
| 机位与灰模 | gray.py、camera.py | [配置](../config.json)每行给出帧号、机位 XYZ、目标 XYZ。单位为米，Z 向上 |
| 木拱、驳岸、货栈 | river.py、wharf.py | 28 米木桥、五米起拱、石阶、缆桩、货包、岸后水道 |
| 舟楫 | sampan.py | 船舷、甲板、篾篷、舵桨、绳索、货物与风旗。各船父节点控制船身和船工 |
| 水面 | water.py、surface.py、ripples.py | 四组行波用八个形态键叠加。按水面网格求篙尖及喙部碰水时刻，烘焙圆纹与拖尾 |
| 岸边草木与水禽 | greenery.py、marsh.py、willow.py | 柳条、芦苇、飞燕、浮鸭、近树和远景植被 |
| 水鸭特写 | water_study.py | 在 creek 副本上加 41 mm 机位、跟焦、开喙、眨眼和两次滴水。落水点由水面高度反求 |
| 店铺与街区 | architecture.py、frontage.py、district.py、streetlife.py | 瓦垄、格扇、灯笼、牌匾、幌子、遮棚、酒坛、城门、车辙与落叶 |
| 摊位和行人 | props.py、people.py、market_detail.py | 伞摊、摊主、行旅，逐人设定速度、周期和起始相位。进城和街巷共用连续时钟 |
| 鞋与服装 | footing.py、costume.py | 对桥面或地面求鞋底落点，支撑期固定，迈步时插值。袖部和袍摆随手肘、膝盖改变 |
| 掌指与袖口 | sculpting.py、hands.py、textile.py | 按毫米设计截面，体素融合，指甲、指节、形态键、托举位置、袖带和纹样 |
| 铜钱 | macro.py | 方孔、阳文、指间配合、松指和自由落体。落掌后用接钱的手驱动 |
| 铜钱慢镜 | slowcoin.py、inspect_slowcoin.py | 将关键帧和曲线手柄以第 43 帧为中心展开 12 倍。105 mm 镜头跟焦，复查四字可见度和手势 |
| 梨摊 | orchard.py | 竹篮、果皮、果梗、露珠、两篮共 26 只梨和手中一只梨 |
| 撒粉 | bakery.py | 面团、面条、擀杖、六次抖粉和 1,488 团粉的释放、抛落及附着位置 |
| 笼屉 | steamer.py | 编盖、提手、笼垫、包子收褶、掀盖与双筷夹取 |
| 青瓷与热气 | ceramics.py、vapor.py | 花瓣纹、口沿、圈足、液面弯月、窗影、茶叶与按独立 UV 渐隐的蒸汽 |
| 两人对饮 | kitchen.py、inn.py、banquet.py、friends.py、service.py | 茶楼、挂轴、发饰、表情、衣褶、握杯、茶壶、茶点与碰杯动作 |

## 画面、声音与放映

| 产物 | 入口 | 输入与用途 |
|---|---|---|
| 正片与分轨 | motion_cues.py、audio.py | [外景动作](../assets/movement.json)驱动声像和远近。音乐、动作和环境声均用固定种子合成，分轨之和乘以 [gain.txt](../output/audio/gain.txt) |
| 三支短镜 | clip_audio.py、water_audio.py | 虹桥与递钱独立平衡。双鸭用[水声与鸭鸣时间表](../assets/water-cues.json)，没有配乐 |
| PNG 与视频 | render.py、film.py、studies.py | 正片、预演、灰模、空景、接触测试。修改工程后按场景和设置校验缓存 |
| 剪辑母版 | mezzanine.py | ProRes 4444、中文章节、时间码、24 位 PCM 与逐帧复核 |
| 剪辑 | proxies.py、edit.py、conform.py | 逐帧独立编码的代理、原始 PNG、三条原始声轨和动作标记 |
| 自定义剪辑 | export_cut.py、read_vse.py、check_export.py | [导出另存的剪辑](workflow.md#导出另存的剪辑)，回读切点和混音，测试叠放后切回下层画面 |
| 图版 | stills.py、boards.py、overhead.py、bridge_guide.py | [选帧](../assets/stills.json)、原生 4K 剧照、动作连拍和虹桥俯视运镜图 |
| 初版对照 | compare.py | [各镜放大位置和短注](../assets/comparison.json)，两版同帧，声音沿用精修正片 |
| 离线放映页 | album.py、screening.html、screening.css、screening.js | [动作点](../assets/moments.json)、[字幕](../assets/captions.json)、[机位记录](../review/cameras.json)、缩略图与可缩放剧照 |

## 取舍

人物采用木偶、陶塑造型。衣摆、枝叶、船体与茶面用关键帧、形态键或程序曲面表现。茶面随杯移动，局部叠加涟漪。蒸汽和水纹服务于已拍机位。鞋底、手指和杯沿的测量值用于复核指定姿势，改镜头或动作后需重新检查。几何接触误差的单位是模型毫米，不能据此推断历史实物精度。

钱文、门楼、店号和服饰是美术设定，未逐件进行断代鉴定。影片独立设计，未使用被分析影片的原工程、声音、画面或模型。分享页中指向原对话临时工作区的手册未随网页提供，本项目依据可读取的正文、分镜表与起步任务执行。
