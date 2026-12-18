"""Export self-contained extracts from the graded negative, with handles
on the soundtrack at extract boundaries. Times refer to the full cut."""

from printing import *
from titles import Printing
from negatives import read
import sys


def sample(start="skim", end="sign", name="opening"):
    t0 = time.monotonic()
    first, last = FILM[start], FILM[end]
    assert first.order <= last.order
    dest = REVIEW / (name + ".mp4")
    temp = FOLD / dest.name
    FOLD.mkdir(parents=True, exist_ok=True)
    overlay = Printing(True)
    keys = []
    parts = sequence()[first.order - 1 : last.order]
    for neg in parts:
        neg.verify()
        keys.append(neg.shot.start - first.start)
    demand(read(REVIEW / "score.json")["mix_sha256"] == sha(TRACK), TRACK)
    label = "纸燕过虹桥 · " + first.title + " — " + last.title
    article = FOLD / (name + ".ffmeta")
    publish(article, ";FFMETADATA1\ntitle=" + label + "\n")
    interval = last.end - first.start
    cmd = command(TRACK, article, temp, None, keys, interval, "三声为约 · 选段")
    cmd[cmd.index("slow")] = "fast"
    cmd[cmd.index(str(TRACK)) - 1 : cmd.index(str(TRACK)) - 1] = [
        "-ss",
        str(first.start),
    ]
    cmd[-1:-1] = ["-af", f"afade=t=in:d=0.1,afade=t=out:st={interval - 0.396}:d=0.396"]
    print("EXTRACT", first.slug, last.slug, flush=True)
    with sp.Popen(cmd, stdin=sp.PIPE, bufsize=1 << 20) as child:
        for neg in parts:
            print(neg.slug, time.monotonic() - t0, flush=True)
            for i, x in raw_images(neg):
                picture = grade(x)
                overlay(neg.shot.first - 1 + i, picture)
                demand(
                    child.stdin.write(memoryview(picture).cast("B")) == BYTES,
                    "Premature EOF",
                )
        child.stdin.close()
        if child.wait():
            raise sp.CalledProcessError(child.returncode, cmd)
    doc = lab.probe(temp)
    expected = interval * FPS
    demand(int(doc["streams"][0]["nb_frames"]) == expected, expected)
    sp.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-threads",
            "3",
            "-i",
            str(temp),
            "-f",
            "null",
            "-",
        ],
        check=True,
    )
    temp.replace(dest)
    print("READY", dest, expected, round(time.monotonic() - t0, 2))


if __name__ == "__main__":
    sample(*sys.argv[1:])
