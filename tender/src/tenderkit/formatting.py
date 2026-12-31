"""Native Word typography and page furniture for the bid series."""
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor
from docx.text.paragraph import Paragraph

from typeast import LayoutContext, LayoutTarget, TransformContext, WriteContext, renderer

from .data import HELP
from .styles import BODY, FRONT, NOTICE_INK, TABLES

MARGIN = 25
CENTER = WD_ALIGN_PARAGRAPH.CENTER


def element(tag, **attrs):
    node = OxmlElement("w:" + tag)
    for name, value in attrs.items():
        node.set(qn("w:" + name), str(value))
    return node


def style(p, key):
    p.style = key
    # Keep the internal link, letting the paragraph determine its appearance.
    for link in p.hyperlinks:
        for run in link.runs:
            run.style = None
            run.underline = False
            run.font.color.rgb = RGBColor(0, 0, 0)


@renderer.transform("Div.volume", name="bid-volume", docs=HELP,
                    summary="Start one section per volume and pass its label to Layout.")
def volume(ctx: TransformContext) -> None:
    ctx.section.mark(exclusive=True, page_break="before")
    ctx.section.export("running", ctx.meta.get("volume"))
    heads = [h for h in ctx.select("Header") if h["c"][0] == 1]
    if heads:
        heads[0]["c"][1][1].append("volume-start")


@renderer.write("Div.volume Header, Div.volume Para", name="bid-prose", docs=HELP, styles=(BODY,),
                summary="Style numbered clauses, table captions, form fields and signature blocks.")
def prose(ctx: WriteContext) -> None:
    if ctx.closest("Div.cover, Div.contents, Figure, Table"):
        return
    p = ctx.native
    if ctx.node["t"] == "Header":
        level, attrs, _ = ctx.node["c"]
        if level > 3:
            return
        # A bookmark outside the paragraph can precede a Writer section break.
        mark = p._p.getprevious()
        if (mark is not None and mark.tag == qn("w:bookmarkStart")
                and mark.get(qn("w:name")) == attrs[0]):
            p._p.get_or_add_pPr().addnext(mark)
        style(p, ("BidChapter", "BidClause", "BidItem")[level-1])
        if level == 1:
            p.paragraph_format.page_break_before = not ctx.matches("Header.volume-start")
        return
    for selector, key in (("Div.salutation", "BidAddress"), ("Div.caption", "BidCaption"),
                          ("Div.note", "BidNote"), ("Div.form-head", "BidField"), ("Div.unit", "BidUnit")):
        if ctx.closest(selector):
            style(p, key)
            return
    if not ctx.closest("Div.signoff"):
        style(p, "BidBody")


@renderer.write("Div.volume Figure", name="bid-figure", docs=HELP, styles=(BODY,),
                summary="Keep each diagram with its numbered caption.")
def illustration(ctx: WriteContext) -> None:
    for p in ctx.elements:
        if isinstance(p, Paragraph):
            style(p, "BidFigure" if p._p.xpath(".//w:drawing") else "BidFigureCaption")


@renderer.write("Div.signoff", name="bid-signature", docs=HELP, styles=(BODY,),
                summary="Keep the unsigned execution block on a single page.")
def signature(ctx: WriteContext) -> None:
    ps = [p for p in ctx.elements if isinstance(p, Paragraph)]
    for i, p in enumerate(ps):
        style(p, "BidSignature")
        p.paragraph_format.left_indent = Mm(59)
        p.paragraph_format.keep_with_next = i < len(ps) - 1
        if not i:
            p.paragraph_format.space_before = Pt(20)


@renderer.write("Div.cover, Div.contents", name="bid-front", docs=HELP, styles=(FRONT,),
                summary="Set the cover and a two-level linked table of contents with Word page fields.")
def front(ctx: WriteContext) -> None:
    ps = [p for p in ctx.elements if isinstance(p, Paragraph)]
    if ctx.matches("Div.contents"):
        title, *entries = ps
        style(title, "BidContents")
        title.paragraph_format.page_break_before = True
        for p in entries:
            link = p.hyperlinks[0]
            style(p, "BidSubentry" if "." in link.text.split()[0] else "BidEntry")
            p.paragraph_format.tab_stops.add_tab_stop(Mm(210 - 2 * MARGIN), WD_TAB_ALIGNMENT.RIGHT,
                                                     WD_TAB_LEADER.DOTS)
            p.add_run("\t")
            field = element("fldSimple", instr=f" PAGEREF {link.fragment} ", dirty="true")
            field.append(p.add_run("—")._r)
            p._p.append(field)
        return
    project, title, edition, *details, disclaimer = ps
    style(project, "BidProject")
    style(title, "BidTitle")
    style(edition, "BidEdition")
    for p in details:
        style(p, "BidDetails")
    style(disclaimer, "BidDisclaimer")
    disclaimer.paragraph_format.left_indent = Mm(11)
    disclaimer.paragraph_format.right_indent = Mm(11)
    border = element("pBdr")
    border.append(element("top", val="single", sz=5, space=8, color=NOTICE_INK))
    disclaimer._p.get_or_add_pPr().insert_element_before(border, "w:spacing", "w:ind", "w:jc")


def proportions(kind, count):
    special = {
        "opening": (10, 30, 19, 41),
        "deviations": (10, 28, 47, 15),
        "checklist": (18, 41, 24, 17),
        "matrix": (7, 26, 14, 8, 38, 7),
        "prices": (10, 35, 10, 9, 17, 19),
        "payments": (44, 16, 40),
        "calendar": (24, *([9.5] * 8)),
    }
    return special.get(kind, {2: (27, 73), 3: (23, 47, 30), 4: (20, 26, 27, 27)}.get(count, (1,) * count))


@renderer.write("Div.volume Table", name="bid-table", docs=HELP, styles=(TABLES,),
                summary="Fit native tables to the page and repeat the heading on continuation pages.")
def grid(ctx: WriteContext) -> None:
    t = ctx.native
    kind = next(iter(ctx.node["c"][0][1]), "")
    for marker in ("calendar", "payments", "opening", "deviations", "checklist"):
        if ctx.closest("Div." + marker):
            kind = marker
            break
    header_rows = 2 if kind == "opening" else 1
    wide = ctx.closest("Div.volume").meta.get("wide")
    width = (297 if wide else 210) - MARGIN * 2
    weights = proportions(kind, len(t.columns))
    widths = [Mm(width * w / sum(weights)) for w in weights]
    t.autofit = False
    props = t._tbl.tblPr
    for name in ("tblStyle", "tblBorders", "tblCellMar"):
        for old in props.findall(qn("w:" + name)):
            props.remove(old)
    t.style = "BidGrid"
    padding = element("tblCellMar")
    for edge in ("top", "left", "bottom", "right"):
        padding.append(element(edge, w=0 if edge in ("top", "bottom") else 92, type="dxa"))
    props.insert_element_before(padding, "w:tblLook")
    for col, length in zip(t.columns, widths, strict=True):
        col.width = length
    rows = list(t.rows)
    for i, row in enumerate(rows):
        tr = row._tr.get_or_add_trPr()
        if tr.find(qn("w:cantSplit")) is None:
            tr.insert_element_before(element("cantSplit"), "w:trHeight", "w:tblHeader")
        heading = i < header_rows
        if heading and tr.find(qn("w:tblHeader")) is None:
            tr.append(element("tblHeader"))
        total = kind == "prices" and i == len(rows) - 1
        for j, (cell, length) in enumerate(zip(row.cells, widths, strict=True)):
            cell.width = length
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for p in cell.paragraphs:
                if heading:
                    style(p, "BidColumn")
                elif kind == "prices" and j >= 4:
                    style(p, "BidAmount")
                else:
                    style(p, "BidMatrix" if wide else "BidCell")
                if heading or total or kind == "opening":
                    p.alignment = CENTER
                    for run in p.runs:
                        run.bold = heading or total
                if total and j == len(widths) - 1:
                    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                if (kind == "prices" and j in (0, 2, 3) or kind == "matrix" and j in (0, 3, 5)
                        or kind == "calendar" and j or kind == "payments" and j == 1
                        or kind == "deviations" and j in (0, 3) or kind == "checklist" and j in (0, 2)):
                    p.alignment = CENTER
                if wide:
                    p.paragraph_format.line_spacing = Pt(15)
                    p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(2)
                if kind in ("checklist", "opening") and not heading:
                    p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(9)
                # Keep short forms together. Long matrices flow with repeating headers.
                p.paragraph_format.keep_with_next = heading or (not wide and i < len(rows) - 1)
        if total:
            label = row.cells[1].text
            merged = row.cells[0].merge(row.cells[-2])
            merged.text = label
            style(merged.paragraphs[0], "BidColumn")
            merged.paragraphs[0].paragraph_format.keep_with_next = False
    if kind == "opening":
        t.cell(0, 2).merge(t.cell(0, 3))
        for col in (0, 1):
            t.cell(0, col).merge(t.cell(1, col))
    ctx.report.update(rows=len(rows) - header_rows, columns=len(weights))


@renderer.layout("Div.volume", name="bid-page", docs=HELP,
                 writes=(LayoutTarget.HEADER, LayoutTarget.FOOTER, LayoutTarget.PAGE_SIZE, LayoutTarget.PAGE_MARGINS),
                 summary="Apply A4 portrait or landscape with a running section label and folio.")
def stationery(ctx: LayoutContext) -> None:
    section = ctx.section
    wide = ctx.meta.get("wide")
    section.orientation = WD_ORIENT.LANDSCAPE if wide else WD_ORIENT.PORTRAIT
    section.page_width = Mm(297 if wide else 210)
    section.page_height = Mm(210 if wide else 297)
    section.left_margin = section.right_margin = Mm(MARGIN)
    section.top_margin = section.bottom_margin = Mm(MARGIN)
    section.header_distance = section.footer_distance = Mm(14)
    section.different_first_page_header_footer = bool(ctx.select("Div.cover"))
    section.header.is_linked_to_previous = section.footer.is_linked_to_previous = False
    label = ctx.exports["running"]
    bid = ctx.root.meta["bid"]
    header = section.header.paragraphs[0]
    header.clear()
    header.style = ctx.document.styles["Normal"]
    header.add_run(f'{bid["project"]}投标文件　{label}')
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    header.runs[0].font.name = "宋体"
    header.runs[0].font.size = Pt(9)
    border = element("pBdr")
    border.append(element("bottom", val="single", sz=4, color="000000", space=3))
    header._p.get_or_add_pPr().insert_element_before(border, "w:spacing", "w:ind", "w:jc")

    footer = section.footer.paragraphs[0]
    footer.clear()
    footer.style = ctx.document.styles["Normal"]
    footer.alignment = CENTER
    footer._p.append(element("fldSimple", instr="PAGE"))
    ctx.report.update(volume=label, landscape=bool(wide))
