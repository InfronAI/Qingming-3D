# 清明上河图 · 第三声　0.6

**先双击 index.html。** 戴上耳机看 17 秒，再点一下“第一声”，观察槌头落下时阿梨的手。页面、练习素材与脚本均可离线使用。手机无法直接打开本地网页时，播放 watch/first-call.mp4。

## 第一次动手

在解压后的 Qingming-0.6-Skills 目录打开终端。准备 Python 3.9 或更新版本，无需 pip、账号、模型权重或 API 密钥。若电脑用 python 或 py -3 启动 Python 3，请相应替换命令开头。每次使用新输出名，脚本不会覆盖之前的作品。

```sh
python3 run.py check
python3 run.py plan --out my-plan
python3 run.py demo --audio-only --out my-mix
```

打开 my-plan/script.md 找到“两声鼓，一声哨”。试着读出五句台词，按表格留出两声鼓的时间。打开 my-mix/mix.wav 听原混音，对比 dialogue.wav 里的纯对白。mix.json 里的 match 为 true 表示混音与长卷版第 60 秒起的 17 秒原始 PCM 一致。机位、对白和新增场次音效表另存为六张 CSV。

## 让对白轻一点

把 ffmpeg 和 ffprobe 放入 PATH。可用 `ffmpeg -version` 和 `ffprobe -version` 检查。测试环境为 macOS 与 FFmpeg 9.0.2。

```sh
python3 run.py demo --out my-first
python3 run.py demo --gain three=-6 --out my-second
```

两版 demo.mp4 都有 408 帧、三条可选字幕。轮流听 9 到 12 秒，第二版只调低了哥哥那句“第三声，归我”。[剪辑 Skill](skills/qingming-cut/SKILL.md) 给出五个录音编号及声音处理方法。

## 在 Blender 里看鼓槌

使用 Blender 4.5 LTS。脚本查找 PATH、BLENDER 环境变量和 macOS 常用安装位置，也可在命令末尾加 `--blender "Blender 可执行文件的完整路径"`。已在 macOS 的 Blender 4.5.17 LTS 测试。

```sh
python3 run.py stage pact --still 184 --out willow
python3 run.py stage all --out nine-scenes
```

先做第一条。打开 willow/scenes/pact.blend，跳到第 184、195、225 帧。willow/pact-184.png 是低采样构图预览。第二条耗时较长，建议留出至少 1 GB。它会从源代码生成本版新增九场的可编辑 .blend，共 3,600 帧，连同接触、口型与交接检查报告。场景本身无音轨。[三维 Skill](skills/qingming-stage/SKILL.md) 解释如何修改副本。

## 剪两版全片（选做）

另解压 Qingming-0.6-Reels.zip，把含 order.json 的 Reels 文件夹与 Qingming-0.6-Skills 并排。仍在技能包根目录运行。

```sh
python3 run.py check ../Reels
python3 run.py story --reels ../Reels --out my-story
python3 run.py scroll --reels ../Reels --out my-scroll
```

输出 my-story/story.mp4（4 分钟）和 my-scroll/scroll.mp4（7 分 30 秒）。教学全片由 1280 × 640 分场画面和有损音轨组装。17 秒练习片使用 2160 × 1080 净画面与无损混音。包内提供九场新增戏的建场代码，其余场次通过 Reels 提供已渲染画面。无需重做原版所有渲染。普通话配音已合成，包内没有语音模型。

## 给 Codex 的三个任务（选做）

不安装也可按以上命令练习。若要给自己的项目添加三个 Skills，把下面的路径换成已有项目目录。脚本先校验，再复制到该项目的 .agents/skills。存在同名 Skill 时会停止。

```sh
python3 run.py install "已有项目目录"
```

从目标项目打开新会话，任选一句开始。

- 请用 $qingming-story 导出双版分镜和对白表，找出阿梨从不敢叫卖到敢请全街安静的三个转折。
- 请用 $qingming-stage 建好 pact，试渲第一声鼓，核对两次落槌。
- 请用 $qingming-cut 合成 17 秒样片，再把哥哥那句“第三声，归我”调低 6 dB，另存一版。

原作取景于张择端《清明上河图》卷，人物关系和对白为原创虚构，普通话由 AI 合成。读[戏本](skills/qingming-story/assets/speeches.md)或查看[分镜 Skill](skills/qingming-story/SKILL.md)。字体说明与许可随三维模板存放在 skills/qingming-stage/assets/studio/assets。
