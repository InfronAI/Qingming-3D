"""One sequential Metal render at a time. Only render deliberately selected
and already staged shots. Keep the encodings and checksums independent."""

import sys, subprocess as sp, fcntl, datetime
from story import NEW, ROOT, FILM
from negatives import take, read, PAUSE
from production import sha, demand


def clock():
    return datetime.datetime.now().strftime("%F %T")


def render(slugs, stream=False):
    log = ROOT / "work/log"
    log.mkdir(exist_ok=True, parents=True)
    with (ROOT / "work/roll.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        for slug in slugs:
            if PAUSE.exists():
                break
            s = FILM[slug]
            assert s.slug == slug
            if not s.bridge:
                m = read(ROOT / "review/sets" / (slug + ".json"))
                demand(
                    m["frames"] == s.count
                    and m["order"] == s.order
                    and m["sha256"] == sha(s.path),
                    slug,
                )
            print(clock(), s.order, slug, "begin", flush=True)
            script = "stream_roll" if stream and not s.bridge else "rushes"
            cmd = [
                "./blend",
                "-t",
                "4",
                str(s.path),
                "--python-exit-code",
                "1",
                "-P",
                "src/" + script + ".py",
                "--",
                slug,
            ]
            with (log / ("render-" + slug + ".txt")).open("w") as log_file:
                sp.run(cmd, cwd=ROOT, check=True, stdout=log_file, stderr=sp.STDOUT)
            if PAUSE.exists():
                break
            data = take(slug).verify()
            print(
                clock(),
                s.order,
                slug,
                s.count,
                "frames",
                data["seconds"],
                "seconds",
                flush=True,
            )


if __name__ == "__main__":
    args = sys.argv[1:]
    stream = "--stream" in args
    keys = [k for k in args if k != "--stream"] or NEW
    if keys == ["--all"]:
        keys = list(FILM)
    render(keys, stream)
