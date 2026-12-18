"""Local entry points. ./make film exposes the complete production pipeline."""

import argparse, sys, os, subprocess
from production import ROOT, STILL, build, render, geometry, exclusive, stills, demand


def main():
    os.chdir(ROOT)
    # These aliases follow the current edition. Keep preview and the small
    # bridge-specific tools usable without making an extra set of negatives.
    args = sys.argv[1:]
    action = (args or ["status"])[0]
    aliases = {
        "status": "status",
        "frames": "negative",
        "finish": "finish",
        "assemble": "finish",
        "screening": "screen",
        "probe": "review",
        "audit": "audit",
        "package": "package",
    }
    if action in aliases:
        return subprocess.run(
            [str(ROOT / "make"), "film", aliases[action], *args[1:]], check=True
        )
    p = argparse.ArgumentParser(description="纸燕过虹桥 · 五分钟三维短片与桥船工坊")
    actions = p.add_subparsers(dest="action", required=True)
    for name, help_text in [
        ("status", "逐镜查看长版完成情况"),
        ("frames", "核对长短两版全部底片"),
        ("finish", "合成长版与剪辑母版"),
        ("assemble", "同 finish"),
        ("probe", "解码复查发行文件"),
        ("screening", "制作离线放映页"),
        ("audit", "离线浏览器与模型检查"),
        ("package", "更新版本说明与校验文件"),
        ("film", "制作工具组，详见 ./make film -h"),
    ]:
        actions.add_parser(name, help=help_text)
    for cmd, help_text in [
        ("build", "构建独立的过桥 Blender 场景"),
        ("preview", "用 Cycles 试拍过桥片场，默认每镜一帧"),
        ("render", "渲染两版底片，可指定镜头代号，自动续跑"),
        ("stills", "用 Cycles 生成过桥短片的试拍剧照"),
        ("studio", "导出桥、船模型和离线三维查看器"),
        ("atlas", "核对图库、影片记录与索引，生成离线读卷页"),
        ("sound", "合成过桥短片与九个立体声分轨，长版用 ./make film sound"),
    ]:
        parser = actions.add_parser(cmd, help=help_text)
        parser.add_argument("--force", action="store_true", help="重做所选项目")
        if cmd == "render":
            parser.add_argument("shots", nargs="*", help="镜头代号，如 hull knock")
        if cmd == "preview":
            parser.add_argument(
                "frames",
                nargs="*",
                help="过桥镜头代号、单帧或范围，如 scroll 1 421-431",
            )
            parser.add_argument("--height", type=int, default=432)
            parser.add_argument("--samples", type=int, default=6)
    sample = actions.add_parser("sample", help="输出选定镜头的带声样片")
    sample.add_argument("shot", help="长版镜头代号")
    geom = actions.add_parser("geometry", help="检查过桥落脚、净空和动作接触")
    geom.add_argument("--stride", type=int, default=1)
    opts = p.parse_args()
    if action == "build":
        build(opts.force)
    elif action == "render":
        from feature import FILM, NEW, RIVER, extra_shots, expose, validate

        for slug in opts.shots:
            demand(slug in FILM, "未知镜头 " + slug)
        if opts.force:
            os.environ["RETAKE"] = "1"
        with exclusive("photography"):
            for group, ids in [
                ("bridge", RIVER),
                ("sets", NEW),
                ("coverage", extra_shots()),
            ]:
                keys = [k for k in ids if k in opts.shots]
                if not opts.shots or keys:
                    expose(keys, group)
            if not opts.shots:
                validate()
    elif action == "preview":
        if opts.height < 16 or opts.samples < 1:
            p.error("高度至少 16，采样至少 1")
        print(
            render(
                opts.frames or list(map(str, STILL.values())),
                "proof",
                opts.height,
                opts.samples,
                force=opts.force,
            )
        )
    elif action == "stills":
        stills(opts.force)
    elif action == "geometry":
        geometry(opts.stride)
    elif action == "sample":
        from sampler import sample, FILM

        demand(opts.shot in FILM, "未知镜头 " + opts.shot)
        with exclusive("sample"):
            sample(opts.shot, opts.shot, "excerpt-" + opts.shot)
    elif action in ("studio", "atlas", "sound"):
        with exclusive(action):
            if action == "studio":
                from studio import assemble
            elif action == "atlas":
                from atlas import assemble
            else:
                from audio.mix import build as assemble
            assemble(opts.force)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as e:
        sys.exit(str(e))
