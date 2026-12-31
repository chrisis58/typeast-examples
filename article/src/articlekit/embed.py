"""Embed the supplied editable TrueType faces using Word's standard font parts."""
from io import BytesIO
from uuid import NAMESPACE_URL, uuid5
from zipfile import ZipFile, ZIP_DEFLATED

from docx.oxml.ns import qn
from lxml import etree as ET

PKG = "http://schemas.openxmlformats.org/package/2006/relationships"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/font"
CT = "http://schemas.openxmlformats.org/package/2006/content-types"
FACES = {
    "MEP Sans": ("Regular", "Bold", "Italic"),
    "MEP Small": ("Regular",),
    "Hack": ("Regular", "Italic"),
}


def face_path(directory, family, style):
    return directory / (family.replace(" ", "") + "-" + style + ".ttf")


def emit(node):
    return ET.tostring(node, encoding="UTF-8", xml_declaration=True, standalone=True)


def embed(data, directory):
    with ZipFile(BytesIO(data)) as src:
        parts = {key: src.read(key) for key in src.namelist()}
    settings = ET.fromstring(parts["word/settings.xml"])
    if settings.find(qn("w:embedTrueTypeFonts")) is None:
        flag = ET.Element(qn("w:embedTrueTypeFonts"))
        place = settings.find(qn("w:defaultTabStop"))
        settings.insert(settings.index(place) if place is not None else 0, flag)
        parts["word/settings.xml"] = emit(settings)
    table = ET.fromstring(parts["word/fontTable.xml"])
    types = ET.fromstring(parts["[Content_Types].xml"])
    ET.SubElement(types, "{" + CT + "}Default", Extension="odttf",
                  ContentType="application/vnd.openxmlformats-officedocument.obfuscatedFont")
    rels = ET.Element("{" + PKG + "}Relationships", nsmap={None: PKG})
    for family, faces in FACES.items():
        node = ET.SubElement(table, qn("w:font"), {qn("w:name"): family})
        ET.SubElement(node, qn("w:altName"), {qn("w:val"): "Consolas" if family == "Hack" else "Arial"})
        ET.SubElement(node, qn("w:family"), {qn("w:val"): "modern" if family == "Hack" else "swiss"})
        ET.SubElement(node, qn("w:pitch"), {qn("w:val"): "fixed" if family == "Hack" else "variable"})
        for style in faces:
            path = face_path(directory, family, style)
            name = path.stem
            raw = bytearray(path.read_bytes())
            key = uuid5(NAMESPACE_URL, "urn:typeast:articlekit:" + name)
            for i in range(32):
                raw[i] ^= key.bytes[15 - i % 16]
            rid, target = f"rId{len(rels)+1}", "fonts/" + name + ".odttf"
            ET.SubElement(rels, "{" + PKG + "}Relationship", Id=rid, Type=REL, Target=target)
            ET.SubElement(node, qn("w:embed" + style), {
                qn("r:id"): rid, qn("w:fontKey"): "{" + str(key).upper() + "}", qn("w:subsetted"): "0"})
            parts["word/" + target] = bytes(raw)
    parts["word/fontTable.xml"] = emit(table)
    parts["word/_rels/fontTable.xml.rels"] = emit(rels)
    parts["[Content_Types].xml"] = emit(types)
    target = BytesIO()
    with ZipFile(target, "w", ZIP_DEFLATED) as out:
        for name, blob in parts.items():
            out.writestr(name, blob)
    return target.getvalue()
