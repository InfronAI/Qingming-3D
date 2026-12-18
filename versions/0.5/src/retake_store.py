"""Store the original video-only headers so verified rushes can be rebuilt
from either complete movie. No transcoding or loss of original metadata.
Only scratch media whose exact SHA-256 can be reconstructed are disposable.
"""

from __future__ import annotations
from base64 import b64decode, b64encode
import hashlib, json, shutil, tempfile
from pathlib import Path
from production import save
from ensemble import OUTPUT, WORK, ROLL, REVIEW, TRACKS, FILM, CHANGED, media, report, recipe, demand, sha

LIST = REVIEW / "wrappers.json"


def load(path):
    return json.loads(path.read_text())


def wrap(shot, ext):
    import av
    from conform5 import valid, vcheck

    src = media(shot, ext)
    description = load(report(shot))
    target = description["formats"][ext]
    demand(description["recipe"] == recipe(shot), ("out of date", src))
    demand(
        src.is_file()
        and not src.is_symlink()
        and src.stat().st_size == target["bytes"]
        and sha(src) == target["sha256"],
        src,
    )
    with av.open(str(src)) as f:
        (v,) = f.streams.video
        vcheck(v, ext)
        index = [(p.pos, p.size) for p in valid(f.demux(v))]
    demand(
        len(index) == shot.count and all(c == a + b for (a, b), (c, _) in zip(index, index[1:])),
        ("expected contiguous packets", src),
    )
    a, b = index[0][0], sum(index[-1])
    demand(0 < a < b and src.stat().st_size - b + a < 65536, src)
    with src.open("rb") as file:
        front = b64encode(file.read(a)).decode("ascii")
        file.seek(b)
        end = b64encode(file.read()).decode("ascii")
    return dict(front=front, end=end, sha256=target["sha256"], size=target["bytes"], payload=b - a)


def prepare(names=CHANGED):
    return {ext: {k: wrap(FILM[k], ext) for k in names} for ext in TRACKS}


def parent(ext, signature):
    path = OUTPUT / ("Qingming." + ext)
    demand(path.exists() and sha(path) == signature, path)
    return path


def visit(path, ext, part, write=False):
    """Recover or test each reel. Reads encoded samples in decoding order."""
    import av
    from conform5 import valid, stamp, vcheck

    pending = dict(part)
    if not pending:
        return
    if write:
        ROLL.mkdir(parents=True, exist_ok=True)
        needed = sum(record["size"] for record in pending.values())
        demand(
            shutil.disk_usage(WORK).free > needed + 768_000_000, "Not enough disk space to restore takes"
        )
    with av.open(str(path)) as source:
        (video,) = source.streams.video
        vcheck(video, ext)
        seq = valid(source.demux(video))
        for s in FILM.values():
            rec = pending.pop(s.slug, None)
            out = media(s, ext)
            temp = None
            try:
                if rec:
                    size = 0
                    h = hashlib.sha256()
                    if write:
                        demand(not out.exists(), out)
                        temp = tempfile.NamedTemporaryFile(prefix="restore-", dir=ROLL, delete=False)

                    def add(data):
                        h.update(data)
                        if temp:
                            temp.write(data)

                    add(b64decode(rec["front"], validate=True))
                for n in range(s.count):
                    p = next(seq)
                    if not rec:
                        continue
                    stamp(p, s.first + n - 1, s.slug, ext)
                    demand(s.first - 1 <= p.pts // 1000 < s.last, s.slug)
                    add(memoryview(p))
                    size += p.size
                if rec:
                    add(b64decode(rec["end"], validate=True))
                    target = load(report(s))["formats"][ext]
                    demand(
                        size == rec["payload"] and rec["sha256"] == target["sha256"] == h.hexdigest(), out
                    )
                    if write:
                        temp.close()
                        file = Path(temp.name)
                        demand(file.stat().st_size == rec["size"] and sha(file) == h.hexdigest(), file)
                        file.replace(out)
                        print("Recovered", out.name, flush=True)
            finally:
                if temp:
                    temp.close()
                    Path(temp.name).unlink(missing_ok=True)
            if not pending:
                break
    demand(not pending, list(pending))


def pack():
    records = prepare()
    hashes = {}
    for ext in TRACKS:
        ledger = load(REVIEW / ("packets-" + ext + ".json"))
        hashes[ext] = ledger["sha256"]
        path = parent(ext, hashes[ext])
        visit(path, ext, records[ext])
        print("Recovered all", ext, "headers and streams in memory", flush=True)
    data = dict(movies=hashes, records=records)
    save(LIST, data)
    return data


def recover(names=CHANGED, formats=TRACKS):
    if not LIST.exists():
        return
    book = load(LIST)
    for ext in formats:
        todo = {}
        for k in names:
            s = FILM[k]
            if media(s, ext).exists() or not report(s).exists():
                continue
            old = book["records"][ext][k]
            current = load(report(s))
            if current["recipe"] == recipe(s) and old["sha256"] == current["formats"][ext]["sha256"]:
                todo[k] = old
        if not todo:
            continue
        container = OUTPUT / ("Qingming." + ext)
        if not container.exists():
            continue
        path = parent(ext, book["movies"][ext])
        visit(path, ext, todo, True)


def compact():
    """Drop only V5 scratch packets fully duplicated by the published movies."""
    demand(ROLL.resolve() == ROLL.absolute() and ROLL.parent == WORK, ROLL)
    # Re-check the saved wrappers against the finished movies. This also
    # covers a repeated compact or a later restore of just one shot.
    if LIST.is_file():
        record = load(LIST)
        for ext in TRACKS:
            path = parent(ext, record["movies"][ext])
            refs = record["records"][ext]
            demand(set(refs) == set(CHANGED) and all(refs.values()), ext)
            visit(path, ext, refs)
    else:
        record = pack()
    # Validate the entire selection before freeing any individual take.
    todo = []
    for ext in TRACKS:
        for k in CHANGED:
            src = media(FILM[k], ext)
            demand(not src.is_symlink(), src)
            if src.exists():
                info = record["records"][ext][k]
                demand(src.is_file() and sha(src) == info["sha256"], src)
                todo.append((src, src.stat()))
    count = 0
    for src, identity in todo:
        demand(not src.is_symlink() and src.stat() == identity, src)
        count += identity.st_size
        src.unlink()
    print("Freed", count, "bytes of temporary duplicates", flush=True)
    return count
