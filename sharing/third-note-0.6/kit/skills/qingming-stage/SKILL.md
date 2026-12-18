---
name: qingming-stage
description: 用 Blender 4.5 从原生几何、角色动作与语音标记重建《第三声》0.6 新增的九场人物戏。适用于搭建可编辑三维场景、安排对话反应和运镜、试渲静帧、验证击鼓、吹哨、拍肩及道具交接。
---

# 把回应拍清楚

按用户选择重建一场或九场。先查[场次清单](assets/studio/scenes.json)中的场名、帧数、切点和录音编号。初次试做建议用 pact，练习交接用 sale。完整拍肩与交接检查选择 all。

## 建场

用 Python 3.9+ 启动 Blender 4.5。将 SKILL_DIR 替换为本文件所在目录的绝对路径，命令从用户工作目录运行，每次给一个新输出目录。

```sh
python3 "SKILL_DIR/scripts/build.py" pact --still 184 --out willow
python3 "SKILL_DIR/scripts/build.py" all --out nine
```

找不到 Blender 时用 `--blender "可执行文件路径"`。默认以 3 个线程工作，可传 `--threads 2`。单场的 `--still` 使用从 1 起算的帧号，默认用 Cycles 在 CPU 上做低采样构图预览。Apple Silicon Mac 装好 clang++ 后可在用户需要时加 `--engine metal` 编译随包的着色器驱动并输出原尺寸试帧。

## 验收与改编

1. 查 checked.json 和 scenes 下的 .blend，打开相机视图检查。九场合计 3,600 帧。场景含关键帧，不带混音。把动画和配音另行合成。
2. pact 先看 184、195 帧是否落在鼓皮上，再看 225 帧哥哥是否噘嘴。向前后各走两帧，确认有接近、接触、回弹或松唇。检查听者是否先听完再回应。
3. 查看 review/blocking 内的报告。若命令失败，保留日志，报告具体场次和失败条件。九场完成后还要核对 review/interaction.json 的两次拍肩、鼓槌与鼓柄的先后、铜钱落案和反弹。
4. 按[表演与源码](references/acting.md)在副本中调整动作。稽核机位切点、说话者朝向、对白时长、接触间隙。保留原模板用于比较。改过的工程需重新检查，旧报告仅对应旧场景。

示例请求　“重建 pact，给出第一声鼓的静帧和两次鼓槌接触误差，再告诉我从哪一帧切到阿川。”
