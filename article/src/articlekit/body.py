"""Print styles for a single article. No content matching or page-number rules."""
from io import BytesIO

from docx import Document
from docx.enum.text import WD_TAB_ALIGNMENT
from docx.oxml.ns import qn
from docx.shape import InlineShape
from docx.shared import Pt
from docx.text.run import Run
from typeast import PostRenderContext, WriteContext, hook, renderer

from .content import EQUATION, column_width
from .furniture import TEXT, BLUE, CITATION, BLACK, fit, face, label, node, para
from .layout import BYLINE, AFFILIATIONS


def style_text(p, size, *, bold=False, code=False):
    for e in p._p.xpath("./w:r|./w:hyperlink/w:r"):
        r = Run(e, p)
        if not r.text:
            continue
        kind = e.xpath("./w:rPr/w:rStyle/@w:val")
        kind = kind[0] if kind else ""
        family, pt, color = TEXT, size, BLACK
        italic = r.italic is True or kind == "Emphasis"
        strong = r.bold is True or kind == "Strong" or bold
        if kind == "VerbatimChar" or code:
            pt = size if code else (7.5 if size == 9 else 8)
            family = "Hack"
        if e.getparent().tag == qn("w:hyperlink"):
            anchor = e.getparent().get(qn("w:anchor"), "")
            color = CITATION if anchor.startswith("ref-") else BLUE
        elif code:
            color = {"CommentTok": "56879F", "StringTok": "A1315F",
                     "VariableTok": "161DB5", "FunctionTok": "2029A4",
                     "BuiltInTok": "20389E"}.get(kind, "25286F")
            italic = kind == "CommentTok"
        face(r, pt, family, strong, italic, color)


def numbering(doc):
    # Pandoc supplies native list IDs. Keep them and shrink their tab positions.
    xml = doc.part.numbering_part.element
    for level in xml.xpath(".//w:lvl"):
        depth = int(level.get(qn("w:ilvl")))
        left = 480 * (depth + 1)
        props = level.find(qn("w:pPr"))
        if props is None:
            continue
        for ind in props.findall(qn("w:ind")):
            ind.set(qn("w:left"), str(left))
            ind.set(qn("w:hanging"), "225")
        for tab in props.iter(qn("w:tab")):
            tab.set(qn("w:pos"), str(left))
        if level.find(qn("w:numFmt")).get(qn("w:val")) == "bullet":
            level.find(qn("w:lvlText")).set(qn("w:val"), "–" if depth else "▪")
            for fonts in level.iter(qn("w:rFonts")):
                for key in ("ascii", "hAnsi", "eastAsia", "cs"):
                    fonts.set(qn("w:" + key), "Arial")
        for sz in level.iter(qn("w:sz")):
            sz.set(qn("w:val"), "20")


def equation(p, index, width):
    # Keep the native Word math. Only labelled displays receive numbers.
    formula, = p._p.xpath("./m:oMathPara")
    math, = formula.findall(qn("m:oMath"))
    p._p.remove(formula)
    para(p, 21, 10, 6)
    p.paragraph_format.keep_together = True
    tabs = p.paragraph_format.tab_stops
    tabs.clear_all()
    tabs.add_tab_stop(Pt(width / 2), WD_TAB_ALIGNMENT.CENTER)
    tabs.add_tab_stop(Pt(width), WD_TAB_ALIGNMENT.RIGHT)
    p.add_run("\t")
    p._p.append(math)
    label(p, f"\t({index})", 10)


def rule_table(table, width):
    """Use the proportions supplied by Pandoc or the data-table renderer."""
    table.autofit = False
    weights = [col.width or 1 for col in table.columns]
    widths = [width * w / sum(weights) for w in weights]
    props = table._tbl.tblPr
    for tag in ("tblBorders", "tblCellMar", "tblStyle"):
        for x in props.findall(qn("w:" + tag)):
            props.remove(x)
    rules = node("tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        rules.append(node(edge, val="single" if edge in ("top", "bottom") else "nil",
                          sz=6, color=BLACK))
    props.insert_element_before(rules, "w:tblLayout", "w:tblLook")
    mar = node("tblCellMar")
    for edge in ("top", "left", "bottom", "right"):
        mar.append(node(edge, w=0, type="dxa"))
    props.insert_element_before(mar, "w:tblLook")
    for col, width in zip(table.columns, widths):
        col.width = Pt(width)
    for i, row in enumerate(table.rows):
        props = row._tr.get_or_add_trPr()
        if i == 0 and props.find(qn("w:tblHeader")) is None:
            props.append(node("tblHeader"))
        props.append(node("cantSplit"))
        for cell in row.cells:
            tc = cell._tc
            # Pandoc already supplies the cell spans and column alignments.
            if i == 0:
                borders = tc.get_or_add_tcPr().find(qn("w:tcBorders"))
                if borders is None:
                    borders = node("tcBorders")
                    tc.get_or_add_tcPr().append(borders)
                borders.append(node("bottom", val="single", sz=4, color=BLACK))
            for p in cell.paragraphs:
                align = p.alignment
                para(p, 13, 2, 2)
                p.alignment = align
                if i == 0 or (len(table.rows) <= 6 and i < len(table.rows)-1):
                    p.paragraph_format.keep_with_next = True
                style_text(p, 9.5, bold=i == 0)


def code_fit(text, width):
    """Estimate the advance of a monospaced run, with a small line-end reserve."""
    lines = text.expandtabs(4).splitlines()
    longest = max((len(line) for line in lines), default=1)
    for size in (8, 7.5, 7):
        percent = int(100 * (width - 2) / (max(1, longest) * size * .61))
        if percent >= 80:
            return size, min(100, percent)
    return 7, 80  # permit wrapping instead of compressing beyond this point


@renderer.write("Div.article Figure", name="figure-alt",
                docs="articlekit::docs/cross-references.md",
                summary="Preserve picture descriptions and the full column width of article figures.")
def figure_alt(ctx: WriteContext) -> None:
    drawings = [inline for block in ctx.elements for inline in block._element.xpath(".//wp:inline")]
    for drawing in drawings:
        alt = drawing.docPr.get("descr")
        if alt:
            for picture in drawing.xpath(".//pic:cNvPr"):
                picture.set("descr", alt)

    # Pandoc truncates the available width to whole points. Only restore
    # that fraction for a single full-width picture, preserving its ratio.
    images = ctx.select("Image")
    if len(images) != 1 or len(drawings) != 1:
        return
    attrs = dict(images[0]["c"][0][2])
    width = column_width(ctx.meta.inject("page", default={}))
    if "height" in attrs or attrs.get("width") != f"{width}pt":
        return
    shape = InlineShape(drawings[0])
    target = Pt(width)
    if 0 < target - shape.width < Pt(1):
        shape.height = round(shape.height * target / shape.width)
        shape.width = target


@renderer.write("Div.article Table, Div.data-table Table", name="article-table",
                docs="articlekit::docs/csv-table.md",
                summary="Format native body tables with three horizontal rules and a repeating header.")
def article_table(ctx: WriteContext) -> None:
    table = ctx.native
    rule_table(table, column_width(ctx.meta.inject("page", default={})))
    ctx.report.update(rows=len(table.rows), columns=len(table.columns))


@hook.post_render("print-styles", summary="Style flowing paragraphs, native equations and code.")
def print_styles(ctx: PostRenderContext) -> bytes:
    doc = Document(BytesIO(ctx.data))
    page = doc.sections[0]
    width = page.page_width.pt - page.left_margin.pt - page.right_margin.pt
    doc.styles["Normal"].font.name = TEXT
    doc.styles["Normal"].font.size = Pt(10)
    for style in doc.styles:
        if style.name not in {"Title", "Source Code", "Image Caption", "Table Caption"} and not style.name.startswith("Heading "):
            continue
        for elem in style.element.xpath(".//w:pBdr|.//w:shd"):
            elem.getparent().remove(elem)
    numbering(doc)
    figs = refs = eq = codes = 0
    previous = None
    for p in doc.paragraphs:
        style = p.style.name
        if style in (BYLINE.key, AFFILIATIONS.key):
            previous = style
            continue
        f = p.paragraph_format
        size, bold = 10, False
        if style == EQUATION.key:
            eq += 1
            equation(p, eq, width)
            previous = style
            continue
        if style == "Title":
            para(p, 23, 15, 2)
            f.keep_with_next = f.keep_together = True
            size = 17
        elif style.startswith("Heading "):
            level = int(style.split()[-1])
            para(p, 18 if level == 1 else 15, 16 if level == 1 else 12, 7)
            f.keep_with_next = f.keep_together = True
            size, bold = (14 if level == 1 else 11.5), True
        elif style == "Compact":
            levels = p._p.xpath(".//w:ilvl/@w:val")
            depth = int(levels[0]) if levels else 0
            para(p, 12, 0 if previous == style else 5, left=24*(1+depth))
            f.first_line_indent = Pt(-12)
            f.tab_stops.add_tab_stop(f.left_indent)
        elif style == "Captioned Figure":
            para(p, 12, 10)
            p.alignment = 1
            f.line_spacing = 1.0
            f.keep_with_next = True
            figs += 1
        elif style in ("Image Caption", "Table Caption"):
            is_table = style == "Table Caption"
            para(p, 11.5, 11 if is_table else 6, 8)
            f.keep_together = True
            if is_table:
                p.alignment = 1
                f.keep_with_next = True
            size = 9
        elif style == "Source Code":
            para(p, 12, 6, 6)
            size, percent = code_fit(p.text, width)
            if percent < 100:
                fit(p, percent)
            if len(p.text.splitlines()) <= 12:
                f.keep_together = True
            codes += 1
        elif style == "Bibliography":
            para(p, 12, 6, left=15)
            f.first_line_indent = Pt(-15)
            f.keep_together = True
            refs += 1
        elif p._p.xpath("./m:oMathPara"):
            para(p, 18, 8, 4)
            f.line_spacing = 1.15
        elif p._p.xpath(".//wp:inline"):
            f.line_spacing = 1.0
        elif p.text.strip() or p._p.xpath(".//m:oMath"):
            para(p, 12.5, 0 if (previous or "").startswith("Heading ") else 6)
            p.alignment = 3
        else:
            continue
        style_text(p, size, bold=bold, code=style == "Source Code")
        previous = style
    ctx.report.update(figures=figs, equations=eq, references=refs, code_blocks=codes)
    result = BytesIO()
    doc.save(result)
    return result.getvalue()
