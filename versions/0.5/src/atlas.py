"""Check the sources and tile long handscrolls for small offline browsers."""

from io import BytesIO
from urllib.parse import urlsplit
from PIL import Image
import re

from folio import SHELF, render_page, read, decisions, text_shots
from production import REVIEW, ROOT, demand, publish, sha, save, token

PLATES = SHELF / "plates"
SPAN = 1536
ROLLS = ("S01", "M01", "Q01")
REPORT = REVIEW / "atlas.json"


def put(img, target, quality, profile=None):
    stream = BytesIO()
    img.save(stream, "JPEG", quality=quality, subsampling=0, icc_profile=profile)
    publish(target, stream.getvalue())


def render_tiles(record):
    # Keep the raw, cited file untouched. Tiles include two pixels of
    # the next strip to avoid hairline gaps when drawn at fractional zoom.
    name = record["id"]
    with Image.open(SHELF / record["file"]) as src:
        profile = src.info.get("icc_profile")
        if name in ROLLS:
            w, h = src.size
            for i, left in enumerate(range(0, w, SPAN)):
                crop = src.crop((left, 0, min(w, left + SPAN + 2), h))
                put(crop.convert("RGB"), PLATES / f"{name}-{i}.jpg", 96, profile)
            small = src.convert("RGB")
            small.thumbnail((3000, 440), Image.Resampling.LANCZOS)
            put(small, PLATES / f"{name}-map.jpg", 92, profile)
        src.draft("RGB", (600, 336))
        src.thumbnail((600, 336), Image.Resampling.LANCZOS)
        put(src.convert("RGB"), PLATES / f"{name}.jpg", 87, profile)


def external(link):
    url = urlsplit(link)
    demand(url.scheme in ("https", "http") and url.hostname, f"来源缺少网址 {link}")


def catalog():
    images, films, reading = [
        read(SHELF / (s + ".json")) for s in ["images", "films", "reading"]
    ]
    stops, shots = decisions()
    refs = set()
    for r in [*images, *films, *reading]:
        key = r["id"]
        demand(re.fullmatch("[A-Z][0-9]{2}", key) and key not in refs, key)
        refs.add(key)
        external(r.get("url") or r.get("source"))
    for r in images:
        path = SHELF / r["file"]
        demand(path.resolve().is_relative_to(SHELF / "images") and path.is_file(), path)
        demand(sha(path) == r["sha256"], f"图像散列不符 {path}")
        with Image.open(path) as src:
            demand(list(src.size) == r["size"], f"尺寸不符 {path}")
            src.verify()
        external(r["original"])
    for f in films:
        times = f["samples_s"]
        demand(times and min(times) >= 0 and max(times) < f["duration"], f["id"])
    for s in stops:
        demand(s["image"] in ROLLS, s)
        img = next(r for r in images if r["id"] == s["image"])
        demand(0 <= s["x"] < img["size"][0] and 0 <= s["y"] < img["size"][1], s)
    for row in shots:
        demand(set(row["refs"]).issubset(refs), row["slug"])
    return images, films, reading, stops


def assemble(force=False):
    images, films, reading, stops = catalog()
    key = token([sha(ROOT / "src/atlas.py"), sha(SHELF / "images.json")])
    last = read(REPORT) if REPORT.is_file() else {}
    PLATES.mkdir(exist_ok=True)
    cached = last.get("files", {})
    if (
        force
        or key != last.get("key")
        or not cached
        or any(
            not (PLATES / p).is_file() or sha(PLATES / p) != v
            for p, v in cached.items()
        )
    ):
        for row in images:
            render_tiles(row)
    n = sum(len(f["samples_s"]) for f in films)
    counts = dict(
        images=len(images),
        bytes=sum((SHELF / p["file"]).stat().st_size for p in images),
        films=len(films),
        samples=n,
        reading=len(reading),
        stops=len(stops),
    )
    print("资料核对", counts)
    files = {p.name: sha(p) for p in sorted(PLATES.glob("*.jpg"))}
    data = dict(
        images=images,
        reading=reading,
        films=films,
        span=SPAN,
        rolls=ROLLS,
        stops=stops,
        shots=text_shots(),
        counts=counts,
    )
    render_page("atlas", SHELF / "index.html", data)
    save(REPORT, dict(key=key, files=files, counts=counts))
