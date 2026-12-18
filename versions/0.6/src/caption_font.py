"""Regenerate the OFL glyph subset embedded in the editing desk."""

import json
from fontTools import subset
from fontTools.ttLib import TTFont
from production import ROOT, REVIEW, demand

dest = ROOT / "assets" / "Voice-Serif.otf"
src = ROOT / ".tools/font.otf"
book = json.loads((ROOT / "output/Third-Note.cues.json").read_text())
seq = book["lines"]
glyphs = set("".join(item[k] for item in seq for k in ("en", "who", "zh")))
glyphs.update("".join(item["cc"] for item in book["cc"]).replace("\n", ""))
glyphs.update(chr(i) for i in range(32, 127))
glyphs.update("，。！？…《》“”‘’、〔〕：—（）－·　")
needed = {ord(t) for t in glyphs}


def verify(path):
    f = TTFont(path)
    missing = [chr(i) for i in needed if i not in f.getBestCmap()]
    demand(not missing, missing)
    return len(f.getBestCmap())


if __name__ == "__main__":
    verify(src)
    font = TTFont(src, recalcTimestamp=False)
    opts = subset.Options()
    opts.layout_features = ["*"]
    opts.name_IDs = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 13, 14, 16, 17]
    reduce = subset.Subsetter(options=opts)
    reduce.populate(unicodes=needed)
    reduce.subset(font)
    # Give the reduced family a separate internal name.
    for i, word in {
        1: "Bian River Third Note",
        2: "Bold",
        3: "Bian River Third Note 0.6",
        4: "Bian River Third Note Bold",
        6: "BianRiverThirdNote-Bold",
        16: "Bian River Third Note",
        17: "Bold",
    }.items():
        ids = {(r.platformID, r.platEncID, r.langID) for r in font["name"].names if r.nameID == i}
        for p, e, lang in ids:
            font["name"].setName(word, i, p, e, lang)
    if "CFF " in font:
        cff = font["CFF "].cff
        top = cff.topDictIndex[0]
        cff.fontNames[0] = "BianRiverThirdNote-Bold"
        top.FullName = "Bian River Third Note Bold"
        top.FamilyName = "Bian River Third Note"
    font.save(dest)
    print("Caption font verified", verify(dest), "glyphs")
    print("Source font", TTFont(src)["name"].getDebugName(4))
