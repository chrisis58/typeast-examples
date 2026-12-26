"""Optional. Recreate the packaged TrueType derivatives from the CTAN NewCM zip."""
from io import BytesIO
from pathlib import Path
import sys
from zipfile import ZipFile

from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable

FONTS = Path(__file__).resolve().parents[1] / "fonts"
SOURCES = [
    ("10-Book", "MEP Sans", "Regular"),
    ("10-Bold", "MEP Sans", "Bold"),
    ("10-BookOblique", "MEP Sans", "Italic"),
    ("08-Book", "MEP Small", "Regular"),
]


def convert(archive, source, family, style):
    key = "newcomputermodern/otf/NewCMSans" + source + ".otf"
    f = TTFont(BytesIO(archive.read(key)), recalcTimestamp=False)
    # The GUST-licensed Sans faces permit editable embedding. Retain fsType.
    if f["OS/2"].fsType not in (0, 8):
        raise ValueError(f"Unexpected embedding setting in {key}")
    order = f.getGlyphOrder()
    gs = f.getGlyphSet()
    glyf = newTable("glyf")
    glyf.glyphOrder = order
    glyf.glyphs = {}
    for name in order:
        target = TTGlyphPen(None)
        gs[name].draw(Cu2QuPen(target, max_err=0.7, reverse_direction=True))
        glyf.glyphs[name] = target.glyph()
    for tag in ["CFF ", "FFTM", "MATH", "PfEd", "DSIG"]:
        if tag in f:
            del f[tag]
    f["glyf"] = glyf
    f["loca"] = newTable("loca")
    f.sfntVersion = "\x00\x01\x00\x00"
    f["maxp"] = maxp = newTable("maxp")
    maxp.tableVersion = 0x10000
    maxp.numGlyphs = len(order)
    maxp.maxZones = 1
    maxp.maxTwilightPoints = maxp.maxStorage = maxp.maxFunctionDefs = 0
    maxp.maxInstructionDefs = maxp.maxStackElements = maxp.maxSizeOfInstructions = 0
    maxp.maxComponentElements = maxp.maxComponentDepth = 0
    f["post"].formatType = 3.0
    f["head"].indexToLocFormat = 0
    f["head"].macStyle = {"Regular": 0, "Bold": 1, "Italic": 2}[style]
    f["OS/2"].fsSelection = {"Regular": 64, "Bold": 32, "Italic": 1}[style]
    f["OS/2"].usWeightClass = 700 if style == "Bold" else 400
    ps = family.replace(" ", "") + "-" + style
    fullname = family if style == "Regular" else family + " " + style
    names = f["name"]
    names.names = [n for n in names.names if n.nameID not in {1,2,3,4,5,6,16,17,18,21,22,25}]
    for k, v in {1: family, 2: style, 3: "MEP-demo-1.0-" + ps,
                 4: fullname, 5: "Version 1.000", 6: ps, 16: family, 17: style,
                 10: "Independent TrueType conversion of NewCMSans" + source +
                     " for the editable MEP typesetting example. Original by Antonis Tsolomitis."}.items():
        names.setName(v, k, 3, 1, 0x409)
        names.setName(v, k, 1, 0, 0)
    f.save(FONTS / (ps + ".ttf"))
    print(ps, len(order))


if __name__ == "__main__":
    with ZipFile(sys.argv[1]) as archive:
        for face in SOURCES:
            convert(archive, *face)
