"""Project-specific command line. Run from ./make."""

import argparse
import sys, os, subprocess
from production import (
    build,
    render,
    stills,
    status,
    geometry,
    STILL,
    ROOT,
    exclusive,
    verify_frames,
    scene_key,
    save,
    REVIEW,
)


def main():
    os.chdir(ROOT)
    p = argparse.ArgumentParser(description="虹桥 · 制作与校验")
    actions = p.add_subparsers(dest="action")
    actions.add_parser("status", help="按镜头查看进度")
    for cmd, help_text in [
        ("build", "构建独立的 Blender 场景"),
        ("preview", "试渲，默认每镜一帧"),
        ("render", "按剪辑表渲染，自动续跑"),
        ("stills", "渲染每个镜头的高分辨率剧照"),
        ("studio", "导出桥、船模型和离线三维查看器"),
        ("atlas", "核对图库、影片记录与索引，生成离线读卷页"),
        ("sound", "合成原创声轨与九个立体声分轨"),
    ]:
        parser = actions.add_parser(cmd, help=help_text)
        parser.add_argument("--force", action="store_true", help="重做所选项目")
        if cmd in {"preview", "render"}:
            parser.add_argument(
                "frames", nargs="*", help="镜头代号、单帧或首尾帧，如 scroll 1 421-431"
            )
        if cmd == "preview":
            parser.add_argument("--height", type=int, default=432)
            parser.add_argument("--samples", type=int, default=6)
    finish = actions.add_parser("finish", help="分镜头降闪、调色，缓存 16 位画面")
    finish.add_argument("shots", nargs="*", help="要处理的镜头代号，默认全部")
    finish.add_argument("--force", action="store_true")
    check = actions.add_parser("sample", help="生成所选镜头的带声音预览")
    check.add_argument("shot", help="剪辑表里的镜头代号")
    actions.add_parser("assemble", help="带章节的成片、剪辑母版及外置字幕")
    actions.add_parser("probe", help="解码检查成片与母版")
    actions.add_parser("screening", help="制作离线放映页，更新版本索引与校验清单")
    geom = actions.add_parser("geometry", help="检查落脚、净空和动作接触")
    geom.add_argument("--stride", type=int, default=1)
    actions.add_parser("frames", help="复核所有帧和镜头切点")
    args = p.parse_args()
    if args.action in ("status", None):
        status()
    elif args.action == "build":
        build(args.force)
    elif args.action == "render":
        print(render(args.frames, force=args.force))
    elif args.action == "preview":
        if args.height < 16 or args.samples < 1:
            p.error("高度至少 16，采样至少 1")
        print(
            render(
                args.frames or list(map(str, STILL.values())),
                "proof",
                args.height,
                args.samples,
                force=args.force,
            )
        )
    elif args.action == "stills":
        stills(args.force)
    elif args.action == "studio":
        with exclusive("studio"):
            from studio import assemble

            assemble(args.force)
    elif args.action == "atlas":
        with exclusive("atlas"):
            from atlas import assemble

            assemble(args.force)
    elif args.action == "sound":
        with exclusive("sound"):
            from audio.mix import build as soundtrack

            soundtrack(args.force)
    elif args.action in {"finish", "sample", "assemble"}:
        with exclusive("finish"):
            if args.action == "finish":
                from dailies import finish_selected

                finish_selected(args.shots, args.force)
            elif args.action == "sample":
                from deliver import sample

                sample(args.shot)
            else:
                from deliver import assemble

                assemble()
    elif args.action == "probe":
        with exclusive("probe"):
            from deliver import inspect

            inspect()
    elif args.action == "screening":
        with exclusive("finish"):
            from screening import publish_screening

            publish_screening()
    elif args.action == "geometry":
        geometry(args.stride)
    elif args.action == "frames":
        with exclusive("review"):
            ledger = verify_frames()
            save(REVIEW / "frames.json", dict(scene_key=scene_key(), frames=ledger))
            print(f"已核对 {len(ledger)} 帧")
    else:
        p.error("未知任务")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as e:
        sys.exit(str(e))
