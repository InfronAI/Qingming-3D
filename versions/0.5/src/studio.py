"""The verified boat and bridge studies. Their internal mechanical animation is unchanged."""
from folio import read,render_page
from production import ROOT,WORK,REVIEW,CUTS,FPS,EDL,sha,demand,save
STUDIO = ROOT / "studio"
ASSEMBLY = REVIEW / "studio.json"
MODELS = ("Weave.glb", "Barge.glb")
CACHE = ROOT / "assets" / "reference"


def collect(force=False):
    """Use the verified bridge workshop published for this exact scene."""
    from ensemble import PARENT
    from production import EDITION
    ref=read(PARENT/'review/scene.json')
    original=PARENT/'review'/'studio.json'
    reference={s[66:]:s[:64] for s in (PARENT/'review/SHA256SUMS').read_text().splitlines()}
    demand(sha(original)==reference['review/studio.json'],'Unverified mechanical model')
    asset=read(original)
    capture=read(CACHE/'capture.json')
    demand(asset['source']==ref['scene_key']==capture['source'],'Bridge model changed')
    files=[STUDIO/name for name in (*MODELS,'Barge.js','Weave.js')]+[CACHE/'capture.json']
    for path in files:demand(sha(path)==asset['sha256'][path.name],path)
    save(ASSEMBLY,dict(asset,title=EDITION['title'],version=EDITION['id'],
         upstream='0.4/review/studio.json',upstream_sha256=sha(original)))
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
