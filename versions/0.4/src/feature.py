"""Build, resume and verify the 300-second cut of 清明上河图.
Run ./make or ./make film from the edition directory.
"""

import argparse, os, sys
import subprocess as sp
from story import FILM, NEW, LAST, ROOT
from production import demand, active, exclusive, REVIEW
from negatives import take, BRIDGE, PAUSE, read


def run(*command):
    print("+", " ".join(map(str, command)), flush=True)
    sp.run(command, cwd=ROOT, check=True)


def script(name, *args):
    run(sys.executable, "-Bu", "src/" + name + ".py", *args)


def blender(name, scene, *args):
    opts = [scene] if scene else []
    run(
        "./blend",
        "-t",
        os.environ.get("QING_THREADS", "4"),
        *opts,
        "--python-exit-code",
        "1",
        "-P",
        "src/" + name + ".py",
        "--",
        *map(str, args),
    )


def selection(keys, permitted):
    chosen = keys or list(permitted)
    demand(
        all(k in permitted for k in chosen) and len(chosen) == len(set(chosen)),
        "请选择互不重复的镜头代号。可用 ./make status 查看清单。",
    )
    return chosen


def progress():
    frames = count = 0
    for k, s in FILM.items():
        label = "待建"
        neg = take(k)
        if s.path.is_file():
            label = "已建"
            if neg.can.is_file() and neg.meta.is_file():
                try:
                    data = neg.verify(False)
                    scene = (
                        REVIEW / "scene.json"
                        if s.bridge
                        else REVIEW / "sets" / (k + ".json")
                    )
                    demand(read(scene)["sha256"] == data["source"]["scene_sha256"], k)
                except (OSError, ValueError, KeyError):
                    label = "需核对"
                else:
                    label = "已拍"
                    frames += s.count
                    count += 1
        print(
            f"{s.order:02}  {s.start // 60:02}:{s.start % 60:02}  {s.slug:12}  {s.count:3}  {label}  {s.title}"
        )
    print("素材记录", count, "/", len(FILM), "镜，", frames, "/", LAST, "帧")
    if PAUSE.exists():
        print("已请求暂停。恢复时请移走 work/pause-render。")
    print("用 ./make validate 逐个检查场景、底片和渲染代码的校验值。")


def measure():
    before = ROOT.parent / "0.2/scenes/Rainbow.blend"
    for label, scene, flag in [("before", before, "old"), ("after", BRIDGE, "new")]:
        blender("oar_check", scene, REVIEW / f"sweeps-{label}.json", flag)
        blender("oar_events", scene, label)
        blender("oar_grip", scene)
    blender("oar_windows", BRIDGE)


def motion():
    blender("motion_check", None)
    blender("visibility", BRIDGE)


def pages():
    from studio import assemble as model
    from atlas import assemble as reader
    from projection import screen

    reader()
    model()
    screen()


def bake(names):
    for s in selection(names, NEW):
        blender("tableau", None, s, "bake")


def main():
    actions = {
        "status": "列出镜头、时码、场景和底片状态",
        "prepare": "从 0.3 取回缺少的虹桥修复素材，复核全部 16 镜",
        "bake": "按代号重建新增镜头，省略代号会重建全部 38 镜",
        "proof": "按代号试拍一镜，可附本镜帧号，例如 proof train 1 86 144",
        "camera": "抽查已建镜头的运镜，可用 PACE 控制间隔，默认每 9 帧",
        "stream": "使用较小的临时目录，逐帧直接编码指定的新增镜头",
        "roll": "顺序渲染并续拍所选镜头，不给代号时处理新增的 38 镜",
        "motion": "在 Blender 内复核全部 39 个场景的动作和取景",
        "measure": "从 0.2 原场景和修复场景重测船桨、握点与画面位置",
        "carts": "复查桥头两辆车的挽绳、轮缘和蹄声，先运行 score 生成新混音",
        "validate": "检查 54 份无损底片和逐帧记录",
        "slow": "重拍 96 帧/秒的近景并输出四倍慢镜头",
        "score": "合成原声、分轨并复核响度",
        "lists": "导出分镜表、剪辑表、章节与可选字幕",
        "print": "输出五分钟正片和母版，素材无变化时复用已核对的影片",
        "share": "制作并验证手机分享版",
        "companion": "以原速、原声逐镜配对正片与宋本，输出并核对竖屏对读版",
        "oars": "制作动静对照并检查船桨与相邻帧的差异",
        "proofs": "导出船桨的动静对照",
        "check": "完整解码正片、母版与过桥短片，复核声画",
        "edges": "检查正片和母版中每一对相邻帧的运动边缘",
        "cuts": "按章打印首帧、中帧和末帧",
        "sheets": "提取 54 张正片剧照并排印六章对照图",
        "site": "更新离线放映页、读卷和桥船工坊",
        "tests": "运行单元测试",
        "playback": "复查本机视频寻帧、网页播放与三维模型",
        "sums": "检查发布内容、更新版本说明和校验清单",
    }
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawTextHelpFormatter,
        epilog="\n".join(f"  {k:10}  {v}" for k, v in actions.items()),
    )
    parser.add_argument("job", choices=list(actions), default="status", nargs="?")
    parser.add_argument("args", nargs="*", metavar="slug")
    a = parser.parse_args()
    job, keys = a.job, a.args
    if job not in ("bake", "camera", "roll", "stream", "proof"):
        if keys:
            parser.error("此命令不需要镜头代号")
    if job == "status":
        return progress()
    if job == "tests":
        return run(
            sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-v"
        )
    active()
    if job in ("roll", "stream"):
        names = selection(keys, FILM if keys and job == "roll" else NEW)
        demand(not PAUSE.exists(), "已暂停，恢复时请移走 work/pause-render。")
        script("runroll", *(["--stream"] if job == "stream" else []), *names)
        demand(not PAUSE.exists(), "已在帧之间暂停。")
        return
    if job == "print":
        return script("assembly", "output")
    if job == "lists":
        return script("assembly", "lists")
    if job == "companion":
        return script("companion")
    if job == "share":
        return script("small_print")
    with exclusive("feature"):
        if job == "prepare":
            script("bridgekit")
        elif job == "bake":
            bake(keys)
        elif job == "proof":
            demand(keys, "请给出一个新增镜头的代号。")
            slug = selection(keys[:1], NEW)[0]
            points = list(map(int, keys[1:]))
            demand(all(1 <= n <= FILM[slug].count for n in points), points)
            blender("tableau", None, slug, "proof", *points)
        elif job == "camera":
            for k in selection(keys, NEW):
                blender("contact", FILM[k].path)
        elif job == "validate":
            from negatives import validate

            validate()
        elif job == "motion":
            motion()
        elif job == "measure":
            measure()
        elif job == "carts":
            blender("traction", None)
        elif job == "slow":
            blender("highspeed", BRIDGE, "render")
            script("overcrank")
        elif job == "score":
            script("score")
        elif job in ("oars", "proofs"):
            script("oar_match")
            script("oar_print")
            if job == "oars":
                script("oar_pixels")
                script("oar_registration")
        elif job == "check":
            script("checks", "all")
        elif job == "edges":
            script("edges")
        elif job == "cuts":
            script("cut_sheet")
        elif job == "sheets":
            script("contact_prints")
        elif job == "site":
            pages()
        elif job == "playback":
            script("exhibition", "check")
        elif job == "sums":
            script("release")


if __name__ == "__main__":
    main()
