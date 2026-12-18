"""A checked presentation references the outputs that were actually decoded."""

from assembly import META as INDEX
from checks import CINEMA as CHECK
from negatives import read
from printing import WEB, MASTER
from production import demand, sha, REVIEW
from small_print import DEST, REPORT as TRANSFER
from story import ACTS, FILM, FPS, LAST, LENGTH, NEW, OFFSET

RELEASE = (WEB, MASTER)


def certify(meta, qa, transfer, files=(*RELEASE, DEST)):
    web, master, share = files
    required = dict(
        frames=LAST,
        seconds=LENGTH,
        rate=FPS,
        shots=len(FILM),
        new=len(NEW),
        chapters=[list(a) for a in ACTS],
        screening=web.name,
        master=master.name,
    )
    demand(
        all(meta.get(k) == v for k, v in required.items()),
        "The shot list or release names have changed",
    )
    bridge = dict(
        first=OFFSET * FPS + 1,
        last=(OFFSET + 70) * FPS,
        frames=70 * FPS,
        shots=16,
        identical_graded_inputs=True,
    )
    demand(meta.get("bridge") == bridge, "Missing original bridge sequence")
    demand(
        all(qa["bridge"].get(k) == v for k, v in bridge.items()),
        "Unchecked bridge footage",
    )
    pic = qa["picture"]
    demand(
        pic["frames"] == LAST
        and pic["distinct"] == [LAST, LAST]
        and [r["slug"] for r in pic["shots"]] == list(FILM),
        "Missing or repeated shots",
    )
    original = meta["movies"][web.name]
    demand(
        transfer["source"] == original and transfer["comparison"]["frames"] == LAST,
        "Wrong sharing copy",
    )
    for p in files:
        clip = transfer["file"] if p == share else qa["clips"][p.name]
        checksum = sha(p)
        demand(
            clip["frames"] == LAST
            and clip["synchronous_cuts"] == len(FILM)
            and clip["sha256"] == checksum
            and (p == share or meta["movies"][p.name] == checksum),
            "Changed media " + p.name,
        )
    return web


def select_media():
    qa = read(CHECK)
    movie = certify(read(INDEX), qa, read(TRANSFER))
    demand(
        qa["picture"]["frame_log_sha256"] == sha(REVIEW / "frames.json"),
        "Picture report changed",
    )
    demand(
        qa["bridge"]["proof"] == sha(REVIEW / "restoration-check.json"),
        "Oar report changed",
    )
    demand(
        read(REVIEW / "restoration-check.json")["proof_sha256"]
        == sha(REVIEW / "oars-in-motion.mp4"),
        "Comparison movie changed",
    )
    demand(
        read(REVIEW / "oar-six.json")["after"] == sha(movie),
        "Update the six comparisons from the feature",
    )
    demand(read(REVIEW / "stills.json")["file"] == sha(movie), "Regenerate the stills")
    demand(read(REVIEW / "screening.json")["movie"] == sha(movie), "Update the viewer")
    return movie
