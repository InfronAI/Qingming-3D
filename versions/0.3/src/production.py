"""Shared paths and source-dependent keys. Ordinary Python, no bpy."""

from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
import subprocess as sp
import tempfile
from collections import deque
from plan import ROOT, CUTS, EDITION, CONF, EDL, FPS, LAST, HEIGHT, LENGTH, WIDTH

MODEL = """
arch banks bazaar build caravan cues deck face fields figure fleet form junk
kinetic lens outskirts paint plan quay river silk spring stride swallows tow
town traffic wake watch
""".split()
SCENE = ROOT / "scenes/Crossing.blend"
REPORT = ROOT / "review/scene.json"
WORK = ROOT / "work"
OUTPUT = ROOT / "output"
REVIEW = ROOT / "review"
STILL = dict(
    zip(
        CUTS,
        (
            94,
            210,
            301,
            426,
            524,
            643,
            668,
            744,
            901,
            967,
            1083,
            1193,
            1297,
            1401,
            1528,
            1620,
        ),
    )
)
INTERVALS = tuple(CUTS.values())


def demand(condition, message):
    if not condition:
        raise ValueError(str(message))


def json_text(data):
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def publish(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        f.write(data.encode("utf8") if isinstance(data, str) else data)
    Path(f.name).replace(path)


def save(path, data):
    publish(path, json_text(data))


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def token(data):
    payload = json.dumps(
        data, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )
    return hashlib.sha256(payload.encode()).hexdigest()


def sources():
    files = [f"src/{module}.py" for module in MODEL] + [
        "assets/Signs.otf",
        "edit.json",
        "production.json",
    ]
    return {rel: sha(ROOT / rel) for rel in sorted(files)}


def scene_key():
    return token([EDITION["id"], EDITION["title"], sources()])


def render_key(height=HEIGHT, samples=CONF["samples"], engine="cycles"):
    return token([scene_key(), sha(ROOT / "src/render.py"), height, samples, engine])


def cache(kind="frames", height=HEIGHT, samples=CONF["samples"], engine="cycles"):
    return WORK / kind / render_key(height, samples, engine)[:18]


def still_path(i):
    return OUTPUT / "stills" / f"{i + 1:02d}-{EDL[i][0]}.png"


def scene_meta():
    if not REPORT.exists():
        return {}
    return json.loads(REPORT.read_text())


def info():
    return {
        "version": EDITION["id"],
        "scene_key": scene_key(),
        "render_key": render_key(),
        "timing": CUTS,
        "frames": LAST,
        "fps": FPS,
        "size": [WIDTH, HEIGHT],
        "directory": str(cache().relative_to(ROOT)),
    }


def active():
    demand(EDITION["state"] == "work", "已归档的版本只读。请从工作版或归档新建版本。")
    demand((ROOT / "version.json").resolve().parent == ROOT, "缺少本版说明。")
    for p in (WORK, OUTPUT, REVIEW, SCENE.parent):
        demand(
            p.resolve().is_relative_to(ROOT) and not p.is_symlink(),
            f"不可写入外部目录 {p}",
        )
        p.mkdir(parents=True, exist_ok=True)


@contextmanager
def exclusive(job):
    active()
    with open(WORK / (job + ".lock"), "a+") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as e:
            raise ValueError(f"{job} 正在运行。") from e
        yield


def blender(job, script, params, scene=None, env=None):
    log = WORK / "log" / (job + ".log")
    log.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["./blend", "-t", os.environ.get("THREADS", "6")]
    if scene:
        cmd.append(str(scene))
    cmd += ["--python-exit-code", "1", "-P", str(script), "--", *map(str, params)]
    options = dict(os.environ, STAGE="world", PYTHONDONTWRITEBYTECODE="1", FORCE="0")
    options.update(env or {})
    print("RUN", " ".join(cmd[:11]), "→", log.relative_to(ROOT))
    last = deque(maxlen=30)
    with (
        sp.Popen(
            cmd,
            cwd=ROOT,
            env=options,
            stdout=sp.PIPE,
            stderr=sp.STDOUT,
            text=True,
            errors="replace",
            bufsize=1,
        ) as proc,
        open(log, "a", encoding="utf8") as file,
    ):
        for line in proc.stdout:
            if line.startswith("Fra:"):
                continue
            if not line.strip():
                continue
            file.write(line)
            last.append(line)
            if line.startswith(
                ("FRAME ", "Built ", "Wrote ", "vertices ", "mesh contact", "DONE")
            ):
                file.flush()
                print(line.rstrip())
    if proc.returncode:
        raise RuntimeError("".join(last))


def build(force=False):
    active()
    with exclusive("build"):
        k = scene_key()
        meta = scene_meta()
        if (
            not force
            and meta.get("scene_key") == k
            and SCENE.is_file()
            and sha(SCENE) == meta.get("sha256")
        ):
            print("场景已就绪", SCENE.relative_to(ROOT), k[:12])
            return meta
        with tempfile.TemporaryDirectory(dir=WORK) as temp:
            tmp = Path(temp) / SCENE.name
            blender("build", "src/build.py", [tmp], env={"FILM_SCENE_KEY": k})
            data = json.loads((WORK / "Crossing.json").read_text())
            demand(
                data["scene_key"] == k == scene_key(),
                "构建时源文件发生了变化。请重新构建。",
            )
            demand(
                data["cameras"] == len(CUTS) and data["frames"] == LAST,
                "摄影机或帧数与剪辑表不符。",
            )
            demand(not data["external"], f"有未打包资产 {data['external']}")
            data.update(sha256=sha(tmp), inputs=sources())
            tmp.replace(SCENE)
            save(REPORT, data)
            if (WORK / "actors.json").exists():
                publish(REVIEW / "limbs.json", (WORK / "actors.json").read_bytes())
        print("场景已构建", SCENE.relative_to(ROOT), k[:12])
        return data


def ranges(specs):
    import re

    for thing in specs or ["1-" + str(LAST)]:
        if thing in CUTS:
            yield CUTS[thing]
        elif re.fullmatch(r"[0-9]+(-[0-9]+)?", thing):
            nums = list(map(int, thing.split("-")))
            demand(1 <= nums[0] <= nums[-1] <= LAST, f"超出帧范围 {thing}")
            yield nums[0], nums[-1]
        else:
            raise ValueError(f"需要镜头代号或帧号，收到 {thing}")


def render(
    specs=(),
    kind="frames",
    height=HEIGHT,
    samples=CONF["samples"],
    engine="cycles",
    force=False,
):
    with exclusive("images"):
        data = build()
        key = data["scene_key"]
        folder = cache(kind, height, samples, engine)
        folder.mkdir(parents=True, exist_ok=True)
        save(
            folder / "job.json",
            dict(
                info(),
                job=kind,
                height=height,
                samples=samples,
                engine=engine,
                directory=str(folder.relative_to(ROOT)),
                render_key=render_key(height, samples, engine),
            ),
        )
        batches = []
        if not specs and kind == "frames":
            # Restart between shots to bound memory use. Jumps at camera
            # cuts are validated again against the native timeline markers.
            batches = [[f"{a}-{b}"] for a, b in INTERVALS]
        else:
            batches = [[f"{a}-{b}" for a, b in ranges(specs)]]
        signature = render_key(height, samples, engine)
        for batch in batches:
            demand(
                signature == render_key(height, samples, engine),
                "制作输入已变，请重新构建。",
            )
            env = {"FILM_SCENE_KEY": key, "FORCE": "1" if force else "0"}
            blender(
                kind,
                "src/render.py",
                [folder, height, samples, engine, *batch],
                SCENE,
                env,
            )
        return folder


def stills(force=False):
    folder = render(
        list(map(str, STILL.values())),
        "stills",
        HEIGHT * 2,
        CONF["still_samples"],
        force=force,
    )
    for i, f in enumerate(STILL.values()):
        publish(still_path(i), (folder / f"{f:04}.png").read_bytes())
    save(REVIEW / "stills.json", dict(STILL))


def verify_frames(only=None):
    folder = cache()
    key = scene_key()
    ledger = []
    for slug, (start, end) in CUTS.items():
        if only is not None and slug not in only:
            continue
        for f in range(start, end + 1):
            p = folder / f"{f:04d}.png"
            m = json.loads((folder / "ledger" / f"{f:04d}.json").read_text())
            demand(m["frame"] == f and m["camera"].endswith(slug), f"镜头错位 {p}")
            demand(
                m["scene_key"] == key and m["engine"] == "cycles" and m["seconds"] > 0,
                f"版本或引擎不符 {p}",
            )
            demand(
                m["height"] == HEIGHT
                and m["depth"] == 16
                and m["samples"] == CONF["samples"],
                p,
            )
            demand(m["sha256"] == sha(p), f"帧发生变化 {p}")
            ledger.append(m)
    return ledger


def geometry(stride=1):
    demand(0 < stride <= LAST, "步长超出范围")
    with exclusive("measure"):
        data = build()
        key = data["scene_key"]
        results = {}
        for label, script, args in [
            ("traffic", "contact", ["crowd"]),
            ("contacts", "contact", []),
            ("headroom", "clearance", []),
            ("footing", "footing", []),
        ]:
            target = WORK / (label + ".json")
            blender("measure", f"src/{script}.py", [target, stride, *args], SCENE)
            results[label] = json.loads(target.read_text())
            print("已测量", label)
        demand(key == scene_key(), "检查时场景已更改。")
        info = dict(scene_key=key, sha256=data["sha256"], stride=stride, tests=results)
        save(
            REVIEW / ("geometry.json" if stride == 1 else "geometry-sample.json"), info
        )
        for label in ("contacts", "traffic"):
            hits = results[label]["intersections"]
            demand(not hits, f"{label} 有需复看的接触 {list(hits)[:5]}")
        minima = results["footing"]["minimum_m"]
        demand(min(v[0] for v in minima.values()) > -0.004, "复查桥面落脚")
        gap = results["headroom"]
        demand(min(v[0] for v in gap["clearance_m"].values()) > 0, "复查桥孔")
        demand(gap["pole_target_residual_max_m"] < 0.01, "复查篙头")
        print("桥船与行人检测通过")


def status():
    stats = info()
    meta = scene_meta()
    folder = cache()
    counted = [0, 0.0]
    print(EDITION["id"], CONF["title"], "·", str(LENGTH) + " 秒", LAST, "帧")
    print(
        "场景",
        "匹配"
        if meta.get("scene_key") == scene_key() and SCENE.exists()
        else "需要重新构建",
    )
    print(stats["directory"])
    for i, (slug, (a, b)) in enumerate(CUTS.items()):
        total = 0
        for f in range(a, b + 1):
            ledger = folder / "ledger" / f"{f:04}.json"
            if ledger.is_file() and (folder / f"{f:04d}.png").is_file():
                row = json.loads(ledger.read_text())
                total += 1
                counted[0] += 1
                counted[1] += row["seconds"]
        print(f"{i + 1:02} {slug:<8} {total:3d}/{b - a + 1:3d}  {EDL[i][2]}")
    n = counted[0]
    print(f"共 {n}/{LAST} 帧。累计渲染 {counted[1] / 3600:.2f} 小时。")
