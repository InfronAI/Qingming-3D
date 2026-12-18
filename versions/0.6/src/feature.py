"""汴河人声 · 本地制作入口。用 ./make status 查看，./make --help 列出命令。"""

from __future__ import annotations
import argparse, os, json, sys, subprocess as sp, shutil
from production import ROOT, OUTPUT, REVIEW, demand, exclusive, save, sha
from ensemble import CHANGED, FILM, TRACKS, recipe, report, media
from media5 import WEB, BOOK, PHONE, BRIDGE, PREVIEW, MASTER, PROJECT
import company

RUN = {
    "status": "查看制作和交付进度",
    "stock": "从 0.4 补齐缺少的场景与局部图",
    "voices": "检查对白素材、口型、分轨与时间码",
    "mix": "由已选好的干声与 0.4 分轨重混全片、字幕和分句素材",
    "act": "重新制作互动表演，可指定镜头或 banks / bridge / lanes",
    "render": "仅补拍未完成或已更改的镜头，支持同样的选择",
    "recover": "从已校验的成片恢复逐镜临时视频，不重编码",
    "mux": "合成五分钟影片，可指定 mp4 或 mov",
    "preview": "制作 45 秒双人对白选段",
    "bridge": "制作 70 秒虹桥有声短片",
    "phone": "制作手机横屏分享版",
    "scroll": "制作竖屏画卷对读版",
    "edit": "制作可调音量与字幕的 Blender 剪辑工程",
    "pages": "制作本地放映页、六章选帧和对白对照图",
    "test": "运行独立测试",
    "native": "用本机 AVFoundation 验证播放与定位",
    "web": "复核离线网页、跳转、人声、字幕和逐帧播放",
    "oars": "核对五份交付片中两支桨的桨杆和桨叶",
    "check": "重新解码与复核所有交付件、原声和网页",
    "seal": "依据已通过的检查记录生成版本说明与文件校验表",
    "compact": "核对并释放已完整保存在正片与母版中的临时画面",
    "all": "用现有场景和干声制作交付件，做完整检查和文件校验",
}


def read(p):
    return json.loads(p.read_text())


def run(*cmd):
    print("+", *(str(c) for c in cmd), flush=True)
    sp.run(
        cmd,
        check=True,
        cwd=ROOT,
        env=dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1"),
    )


def script(name, *args):
    run(sys.executable, "-Bu", "src/" + name + ".py", *args)


def status():
    packed = REVIEW / "wrappers.json"
    card = read(packed) if packed.exists() else None
    finished = []
    staged = []
    for name in CHANGED:
        s = FILM[name]
        if not report(s).exists():
            continue
        d = read(report(s))
        if d.get("recipe") != recipe(s):
            continue

        def here(ext):
            m = media(s, ext)
            return m.exists() and m.stat().st_size == d["formats"][ext]["bytes"]

        if all(here(ext) for ext in TRACKS):
            staged.append(name)
        elif not card or not all(
            (OUTPUT / ("Qingming." + ext)).exists()
            and card["records"][ext][name]["sha256"] == d["formats"][ext]["sha256"]
            for ext in TRACKS
        ):
            continue
        finished.append(name)
    print("清明上河图 · 汴河人声　0.5　　05:00　　2160 × 1080　　24 fps")
    a = sum(FILM[name].count for name in finished)
    b = sum(FILM[name].count for name in CHANGED)
    print(f"互动镜头　{len(finished)} / {len(CHANGED)}　　重拍帧　{a} / {b}　　保留画面　{7200 - b} 帧")
    todo = [name for name in CHANGED if name not in finished]
    if todo:
        print("待完成　" + "、".join(todo))
    if len(staged) < len(finished):
        print("部分逐镜缓存已收回，可用 ./make recover 恢复。")
    for f in (WEB, MASTER, PREVIEW, BRIDGE, PHONE, BOOK, OUTPUT / "Qingming.wav", PROJECT):
        print(f"{f.stat().st_size / 1e6:9.1f} MB  {f.name}" if f.is_file() else "        ·     " + f.name)
    if (REVIEW / "qc.json").is_file():
        info = read(REVIEW / "qc.json")
        print("上次检查　", info["status"], "　　", info["actors"]["mouths"], "句对白")
    print("剩余磁盘空间　%.2f GiB" % (shutil.disk_usage(ROOT).free / (1 << 30)))


def tests():
    launch = [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-p", "test*.py"]
    out = sp.run(launch, cwd=ROOT, stdout=sp.PIPE, stderr=sp.STDOUT, text=True)
    print(out.stdout, flush=True)
    import re

    ran = re.search(r"Ran (\d+) tests?", out.stdout)
    demand(out.returncode == 0 and ran and int(ran[1]) >= 23, "Test failures")
    save(
        REVIEW / "tests.json",
        dict(
            ok=True,
            count=int(ran[1]),
            files={f.name: sha(f) for f in sorted((ROOT / "tests").glob("test*.py"))},
        ),
    )


def restore(keys=()):
    from retake_store import recover

    recover(company.selection(keys))


def mix():
    for task in ("soundstage", "subtext", "exchanges", "takes5", "soundcheck5"):
        script(task)


def act(keys):
    from edition5 import stock

    stock()
    company.act(keys)
    if all((REVIEW / "acting" / (p.stem + ".json")).exists() for p in company.by_set([])):
        script("company", "audit")


def render(keys):
    restore(keys)
    company.expose(keys)


def mux(formats):
    restore()
    demand(not (set(formats) - set(TRACKS)), "只可指定 mp4 或 mov")
    script("conform5", *(formats or list(TRACKS)))


def studio(only_read=False):
    script("takes5")
    if not only_read:
        company.blender("dubbing_desk", None)
    company.blender("dubbing_desk", PROJECT, "--read")
    script("release_check", "--desk")


def anchor():
    from retake_store import pack, LIST

    old = read(LIST) if LIST.exists() else None
    if not old or old["movies"] != {ext: sha(OUTPUT / ("Qingming." + ext)) for ext in TRACKS}:
        pack()


def check():
    tests()
    anchor()
    studio(True)
    script("oar_check5")
    script("playback5")
    script("release_check")


def everything():
    from edition5 import stock, seal

    stock()
    mix_files = ROOT / "assets/actors/marks"
    demand(len(list(mix_files.glob("*.json"))) == 47, "请先完成对白制作")
    for task in ("soundstage", "subtext", "exchanges", "takes5"):
        script(task)
    missing = [
        names[0]
        for p, names in company.by_set([]).items()
        if not p.is_file() or not (REVIEW / "acting" / (p.stem + ".json")).is_file()
    ]
    if missing:
        company.act(missing)
    script("company", "audit")
    render([])
    mux([])
    script("excerpt")
    script("excerpt", "bridge")
    script("transfer5")
    script("transfer5", "scroll")
    studio()
    script("edition5", "pages")
    check()
    seal()
    status()


def dispatch(key, args):
    if key not in ("act", "render", "recover", "mux"):
        demand(not args, "多余参数")
    if key == "act":
        act(args)
    elif key == "render":
        render(args)
    elif key == "recover":
        restore(args)
    elif key == "mix":
        mix()
    elif key == "mux":
        mux(args)
    elif key == "edit":
        studio()
    elif key == "voices":
        script("soundcheck5")
        from takes5 import check as validate

        print(validate())
    elif key == "test":
        tests()
    elif key == "check":
        check()
    elif key == "preview":
        script("excerpt")
    elif key == "bridge":
        script("excerpt", "bridge")
    elif key == "phone":
        script("transfer5")
    elif key == "scroll":
        script("transfer5", "scroll")
    elif key in ("pages", "seal", "stock"):
        script("edition5", key)
    elif key in ("web", "native"):
        script("playback5", key)
    elif key == "oars":
        script("oar_check5")
    elif key == "compact":
        from retake_store import compact

        demand(read(REVIEW / "qc.json")["status"] == "passed", "请先完成复核")
        compact()
    elif key == "all":
        everything()
    else:
        raise ValueError(key)


def main():
    p = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawTextHelpFormatter,
        epilog="\n".join(f"{n:<12}{desc}" for n, desc in RUN.items()),
    )
    p.add_argument("task", nargs="?", default="status", choices=list(RUN), metavar="命令")
    p.add_argument("items", nargs="*", metavar="镜头或格式")
    opt = p.parse_args()
    if opt.task == "status":
        status()
    else:
        demand(read(ROOT / "version.json")["id"] == "0.5", "本入口用于 0.5")
        with exclusive("dialogue"):
            dispatch(opt.task, opt.items)


if __name__ == "__main__":
    main()
