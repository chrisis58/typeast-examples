"""Native Word formatting for the illustrated handbook."""
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
from docx.shared import Pt, RGBColor, Twips

from typeast import LayoutContext, WriteContext, renderer


def tag(name, **attrs):
    element = OxmlElement("w:" + name)
    for key, value in attrs.items():
        element.set(qn("w:" + key), str(value))
    return element


def space(p, before, after):
    p.style = "Normal"
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)


def spacer(element, after):
    p = tag("p")
    props = tag("pPr")
    props.append(tag("spacing", after=after))
    p.append(props)
    element.addnext(p)


@renderer.write("Table", name="reference-grid",
                summary="Fit equal-width, editable columns to the handbook grid.")
def grid(ctx: WriteContext) -> None:
    table = ctx.native
    # A pipe header with no text becomes an empty TableHead in Pandoc.
    # Preserve the source's blank band, without promoting a data row.
    if not ctx.node["c"][3][1] and table.rows:
        first = table.rows[0]._tr
        first.addprevious(table.add_row()._tr)
    props = table._tbl.tblPr
    props.clear()
    props.append(tag("tblW", type="dxa", w=9360))
    borders = tag("tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        color = "D6DEE8" if side.startswith("inside") else "B6C2D2"
        borders.append(tag(side, val="single", color=color, sz=2))
    props.append(borders)
    width = Twips(9360 // len(table.columns))
    for col in table.columns:
        col.width = width
    for i, row in enumerate(table.rows):
        if not i:
            tr = row._tr.get_or_add_trPr()
            if not tr.xpath("w:tblHeader"):
                tr.append(tag("tblHeader"))
        for cell in row.cells:
            cell.width = width
            tc = cell._tc.get_or_add_tcPr()
            if not i:
                tc.append(tag("shd", fill="E8EDF5", val="clear"))
            margins = tag("tcMar")
            for side, size in (("top", 60), ("left", 100), ("bottom", 60), ("right", 100)):
                margins.append(tag(side, type="dxa", w=size))
            tc.append(margins)
            for p in cell.paragraphs:
                space(p, 1, 1)
                p.paragraph_format.widow_control = False
                for run in p.runs:
                    run.font.size = Pt(9.5)
                    if not i:
                        run.bold = True
    spacer(table._tbl, 200)


@renderer.write("Figure", name="plate", summary="Fit artwork inside a 610 by 720 CSS pixel frame.")
def figure(ctx: WriteContext) -> None:
    for p in ctx.elements:
        if not isinstance(p, Paragraph):
            continue
        pictures = p._p.xpath(".//wp:inline")
        if pictures:
            space(p, 10, 4)
            p.style = "Manual Plate"
            for inline in pictures:
                ext = inline.extent
                scale = min(610 / ext.cx, 720 / ext.cy)
                width, height = round(ext.cx * scale), round(ext.cy * scale)
                # One CSS pixel spans 9525 English Metric Units (96 dpi).
                for box in [ext, *inline.xpath(".//a:xfrm/a:ext")]:
                    box.set("cx", str(width * 9525))
                    box.set("cy", str(height * 9525))
        else:
            space(p, 0, 12)
            for run in p.runs:
                run.italic = True
                run.font.size = Pt(9.5)
                run.font.color.rgb = RGBColor.from_string("4B5563")
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER


@renderer.write("BlockQuote, HorizontalRule, CodeBlock", name="inset",
                summary="Set off notices, dividers and commands.")
def inset(ctx: WriteContext) -> None:
    kind = ctx.node["t"]
    for p in ctx.elements:
        if not isinstance(p, Paragraph):
            continue
        props = p._p.get_or_add_pPr()
        if kind == "CodeBlock":
            props.append(tag("shd", fill="F2F4F7", val="clear"))
            space(p, 0, 0)
            for run in p.runs:
                run.style = "Verbatim Char"
            spacer(p._p, 120)
            continue
        divider = kind == "HorizontalRule"
        border = tag("pBdr")
        props.append(border)
        if divider:
            p.clear()
            border.append(tag("bottom", val="single", color="C4CDD9", sz=6, space=1))
            space(p, 8, 8)
        else:
            border.append(tag("left", val="single", color="D9A441", sz=12, space=8))
            props.append(tag("shd", fill="FAF6EC", val="clear"))
            space(p, 6, 8)
            p.paragraph_format.left_indent = Pt(17)


@renderer.write("BulletList, OrderedList", name="instructions",
                summary="Use the same numbering sequence throughout a manual.")
def listing(ctx: WriteContext) -> None:
    ordered = ctx.node["t"] == "OrderedList"
    sequences = ctx.state.setdefault("manual-lists", {})
    for p in ctx.elements:
        if not isinstance(p, Paragraph):
            continue
        num = p._p.find(qn("w:pPr") + "/" + qn("w:numPr") + "/" + qn("w:numId"))
        if num is None:
            continue
        space(p, 2, 2)
        numbering = p.part.numbering_part.element
        if ordered not in sequences:
            num_id = int(num.get(qn("w:val")))
            abstract = numbering.num_having_numId(num_id).abstractNumId.val
            level = numbering.xpath(f'w:abstractNum[@w:abstractNumId="{abstract}"]/w:lvl')[0]
            indent = level.find(qn("w:pPr") + "/" + qn("w:ind"))
            indent.set(qn("w:left"), "620" if ordered else "720")
            indent.set(qn("w:hanging"), "320" if ordered else "360")
            if not ordered:
                # The marker is a Unicode bullet, not a Symbol font code point.
                fonts = level.find(qn("w:rPr"))
                if fonts is not None:
                    level.remove(fonts)
                level.find(qn("w:lvlText")).set(qn("w:val"), "●")
            sequences[ordered] = num_id
        num.set(qn("w:val"), str(sequences[ordered]))


@renderer.layout(":root", name="handbook-page", summary="Set page margins and repeat the first chapter title and page number.")
def page(ctx: LayoutContext) -> None:
    doc, section = ctx.document, ctx.section
    settings = ctx.meta.get("manual", {})
    section.top_margin = Pt(57)
    section.bottom_margin = Pt(float(settings.get("bottom-margin-pt", 57)))
    section.left_margin = section.right_margin = Pt(51)
    section.header_distance = section.footer_distance = Twips(708)
    doc.core_properties.title = next((p.text for p in doc.paragraphs if p._p.style == "Heading1"), "")
    doc.core_properties.author = settings.get("publisher", "")
    for story, align in ((section.header, WD_ALIGN_PARAGRAPH.RIGHT),
                         (section.footer, WD_ALIGN_PARAGRAPH.CENTER)):
        p = story.paragraphs[0]
        p.clear()
        space(p, 0, 0)
        p.alignment = align
        run = p.add_run()
        run.font.size = Pt(8.5)
        run.font.color.rgb = RGBColor.from_string("8A96A6")
        if align == WD_ALIGN_PARAGRAPH.RIGHT:
            run.text = doc.core_properties.title
        else:
            run._r.append(tag("fldChar", fldCharType="begin"))
            command = tag("instrText")
            command.text = "PAGE"
            run._r.append(command)
            run._r.append(tag("fldChar", fldCharType="separate"))
            run._r.append(tag("fldChar", fldCharType="end"))
