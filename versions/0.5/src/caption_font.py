"""Regenerate the OFL glyph subset embedded in the editing desk."""

import json
from fontTools import subset
from fontTools.ttLib import TTFont
from production import ROOT, REVIEW, demand

dest = ROOT / "assets" / "Voice-Serif.otf"
src = ROOT / ".tools/font.otf"
seq = json.loads((REVIEW / "cues.json").read_text())
glyphs = set("".join(item[k] for item in seq for k in ("en", "who", "zh")))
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
        1: "Bian River Dialogue",
        2: "Bold",
        3: "Bian River Dialogue 0.5",
        4: "Bian River Dialogue Bold",
        6: "BianRiverDialogue-Bold",
        16: "Bian River Dialogue",
        17: "Bold",
    }.items():
        ids = {(r.platformID, r.platEncID, r.langID) for r in font["name"].names if r.nameID == i}
        for p, e, lang in ids:
            font["name"].setName(word, i, p, e, lang)
    if "CFF " in font:
        cff = font["CFF "].cff
        top = cff.topDictIndex[0]
        cff.fontNames[0] = "BianRiverDialogue-Bold"
        top.FullName = "Bian River Dialogue Bold"
        top.FamilyName = "Bian River Dialogue"
    font.save(dest)
    print("Caption font verified", verify(dest), "glyphs")
    print("Source font", TTFont(src)["name"].getDebugName(4))
