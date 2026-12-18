"""The verified bridge study, with the 0.4 edit clock."""
from folio import read,render_page
from production import ROOT,WORK,REVIEW,CUTS,FPS,EDL,sha,demand
STUDIO = ROOT / "studio"
ASSEMBLY = REVIEW / "studio.json"
MODELS = ("Weave.glb", "Barge.glb")
CACHE = WORK / "study"


def collect(force=False):
    """Use the verified bridge workshop published for this exact scene."""
    from negatives import take
    from production import EDITION
    ref=read(REVIEW/'scene.json')
    asset=read(ASSEMBLY)
    capture=read(CACHE/'capture.json')
    take('hull').verify()
    demand(asset['source']==ref['scene_key']==capture['source'],'Bridge model changed')
    files=[STUDIO/name for name in (*MODELS,'Barge.js','Weave.js')]+[CACHE/'capture.json']
    for path in files:demand(sha(path)==asset['sha256'][path.name],path)
    capture.update(title=EDITION['title'],version=EDITION['id'])
    return capture


def assemble(force=False):
    from story import FILM

    data = collect(force)
    import struct, json

    with (STUDIO / "Weave.glb").open("rb") as src:
        info = src.read(20)
        nodes = json.loads(src.read(struct.unpack("<I", info[12:16])[0]))["nodes"]
    extras = [r["extras"] for r in nodes]
    data["structure"] = {
        "three": next(v["axis_xz"] for v in extras if v["group"] == "three"),
        "four": next(v["axis_xz"] for v in extras if v["group"] == "four"),
        "keys": sorted(v["tie_xz"] for v in extras if v["group"] == "keys"),
    }
    timing = []
    for slug, seconds, name, line in EDL:
        a, b = CUTS[slug]
        timing.append(
            dict(
                slug=slug,
                label=name,
                start=(a - 1) / FPS,
                end=b / FPS,
                filmFrame=FILM[slug].first,
                fps=FPS,
            )
        )
    data.update(timing=timing, roundtrip=read(ASSEMBLY)["roundtrip"])
    render_page("studio", STUDIO / "index.html", data)
