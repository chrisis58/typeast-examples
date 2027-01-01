"""The release's typography. No dates, data files or values are read in RENDER."""
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH as Align, WD_BREAK, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

from typeast import LayoutContext, LayoutTarget, StyleSet, StyleSpec, WriteContext, renderer


def tag(name, **attrs):
    node = OxmlElement("w:" + name)
    for key, value in attrs.items():
        node.set(qn("w:" + key), str(value))
    return node


def line(p, height=13.8, before=0, after=0):
    p.style = "Normal"
    fmt = p.paragraph_format
    fmt.line_spacing = Pt(height)
    fmt.space_before = Pt(before)
    fmt.space_after = Pt(after)
    return fmt


@renderer.write("Div.masthead", name="nameplate", summary="Set a typographic nameplate and identify the reprint.")
def masthead(ctx: WriteContext) -> None:
    # The BLS emblem and Department seal are deliberately not reproduced.
    rows = (
        ("Nameplate Title", 43, "TYPEAST", "Reprint Mark"),
        ("Nameplate Agency", 15, "INDEPENDENT REPRINT", "Reprint Label"),
        ("Nameplate Department", 11.5, "", None),
    )
    for p, (style, leading, suffix, mark) in zip(ctx.elements, rows, strict=True):
        fmt = line(p, leading, after=33.45 if not suffix else 0)
        fmt.left_indent = Pt(4)
        for run in p.runs:
            run.style = style
        if suffix:
            fmt.tab_stops.add_tab_stop(Pt(503), WD_TAB_ALIGNMENT.RIGHT)
            p.add_run("\t" + suffix, style=mark)
        else:
            border = tag("pBdr")
            border.append(tag("bottom", val="single", sz=15, space=9, color="96BCE4"))
            p._p.get_or_add_pPr().insert_element_before(border, "w:spacing", "w:ind")


@renderer.write("Div.embargo, Div.contacts", name="release-details",
                summary="Use tab stops for the release identifier and contact information.")
def details(ctx: WriteContext) -> None:
    embargo = "embargo" in ctx.node["c"][0][1]
    for i, p in enumerate(ctx.elements):
        fmt = line(p, after=13.8 if embargo and i else 0)
        if embargo and not i:
            fmt.tab_stops.add_tab_stop(Pt(504), WD_TAB_ALIGNMENT.RIGHT)
            p.runs[0].text = p.runs[0].text.rstrip() + "\t"
            if len(p.runs) > 1:
                p.runs[1].text = p.runs[1].text.lstrip()
        if not embargo:
            fmt.tab_stops.add_tab_stop(Pt(115))
            p.runs[0].text = p.runs[0].text.replace(": ", ":\t", 1)
            for run in p.runs:
                if "•" in run.text:
                    run.text = run.text.replace("•", "\u00a0•\u00a0")


@renderer.write("Div.legend, Div.schedule", name="headings",
                summary="Keep legends with their charts and format the release schedule.")
def headings(ctx: WriteContext) -> None:
    p = ctx.native
    if "legend" in ctx.node["c"][0][1]:
        p.style = "Chart Caption"
        if ctx.closest("Div.continuation"):
            p.paragraph_format.space_before = Pt(27.6)
    else:
        line(p, before=27.6)
        p.paragraph_format.keep_together = True
        p.runs[0].text = "___________\n" + p.runs[0].text
        for run in p.runs:
            run.bold = True


@renderer.write("Div.appendix Header, Div.appendix Para", name="table-notes",
                summary="Distinguish a statistical table title from its hanging notes.")
def notes(ctx: WriteContext) -> None:
    p = ctx.native
    if ctx.node["t"] == "Header":
        p.style = "Table Heading"
        p.paragraph_format.left_indent = Pt(2)
        p.paragraph_format.right_indent = Pt(16)
        p.paragraph_format.space_after = Pt(1.1)
    else:
        p.style = "Table Note"
        fmt = p.paragraph_format
        fmt.space_before = Pt(2)
        fmt.left_indent, fmt.first_line_indent = Pt(5.5), Pt(-5.5)


COLUMN_WIDTHS = (288, 63, 63, 63, 63)
CELL_TEXT = {"font": "Arial", "size-pt": 8, "line-spacing-pt": 10.8}
TABLE_STYLES = StyleSet("report.table", (
    StyleSpec("Statistical Cell", kind="paragraph", options=CELL_TEXT),
    StyleSpec("Statistical Label", kind="paragraph", options={
        **CELL_TEXT, "alignment": "left",
        "tab-stops": [{"position-pt": COLUMN_WIDTHS[0] - 5, "alignment": "right", "leader": "dots"}],
    }),
    StyleSpec("Statistical Value", kind="paragraph", options={
        **CELL_TEXT, "alignment": "left", "tab-stops": [{"position-pt": 34, "alignment": "decimal"}],
    }),
))


@renderer.write("Table.release", name="statistical-table", styles=(TABLE_STYLES,),
                summary="Align decimals and leaders in a five-column statistical table.")
def grid(ctx: WriteContext) -> None:
    table = ctx.native
    widths = COLUMN_WIDTHS
    props = table._tbl.tblPr
    props.clear()
    props.append(tag("tblW", type="dxa", w=sum(widths)*20))
    borders = tag("tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        visible = side in ("top", "bottom", "insideV")
        borders.append(tag(side, val="single" if visible else "nil", color="231F20",
                           sz=11 if side == "top" else 4))
    props.append(borders)
    table.autofit = False
    margins = tag("tblCellMar")
    for side in ("top", "left", "bottom", "right"):
        margins.append(tag(side, type="dxa", w=40 if side in ("left", "right") else 0))
    props.append(margins)
    for col, width in zip(table.columns, widths, strict=True):
        col.width = Pt(width)
    rows = table.rows
    for i, row in enumerate(rows):
        if not i:
            props = row._tr.get_or_add_trPr()
            if not props.xpath("w:tblHeader"):
                props.append(tag("tblHeader"))
        cells = row.cells
        group = i > 0 and not cells[1].text
        for j, (cell, width) in enumerate(zip(cells, widths, strict=True)):
            cell.width = Pt(width)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = cell.paragraphs[0]
            if not i or group:
                p.style = "Statistical Cell"
            else:
                p.style = "Statistical Label" if not j else "Statistical Value"
            fmt = p.paragraph_format
            fmt.space_before = Pt(5 if group or i == 1 else 0)
            fmt.space_after = Pt(7 if i == len(rows)-1 else 0)
            fmt.alignment = Align.CENTER if not i or group else None
            if not i:
                edge = tag("tcBorders")
                edge.append(tag("bottom", val="single", sz=4, color="231F20"))
                cell._tc.get_or_add_tcPr().append(edge)
                fmt.line_spacing = Pt(9.5)
                row.height = Pt(21)
            elif group:
                for run in p.runs:
                    run.bold = True
            elif not j:
                p.add_run("\t")


@renderer.write("Div.methods Header, Div.columns Para", name="method-text",
                summary="Set the technical note in justified type with an editorial column break.")
def methods(ctx: WriteContext) -> None:
    p = ctx.native
    if ctx.node["t"] == "Header":
        p.style = "Technical Heading"
        p.paragraph_format.space_after = Pt(34.7)
        return
    p.style = "Technical Text"
    parent = ctx.closest("Div.next-column")
    if parent and ctx.node is parent.node["c"][1][0]:
        run = p.add_run()
        run.add_break(WD_BREAK.COLUMN)
        p.runs[0]._r.addprevious(run._r)


@renderer.layout("Div.brief, Div.appendix, Div.methods, Div.columns", name="release-page",
                 writes=(LayoutTarget.PAGE_MARGINS, LayoutTarget.COLUMNS),
                 summary="Vary the measure for narrative, wide tables and the two-column note.")
def page(ctx: LayoutContext) -> None:
    section = ctx.section
    classes = ctx.node["c"][0][1]
    margin = 54 if "brief" in classes else 36 if "appendix" in classes else 66
    section.left_margin = section.right_margin = Pt(margin)
    section.top_margin = Pt(64 if margin == 66 else 34 if "appendix" in classes else 28.9)
    section.bottom_margin = Pt(24)
    section.header_distance = section.footer_distance = Pt(12)
    if "columns" in classes:
        options = section._sectPr.find(qn("w:cols"))
        if options is None:
            options = tag("cols")
            section._sectPr.insert_element_before(options, "w:docGrid")
        options.set(qn("w:num"), "2")
        options.set(qn("w:space"), str(36 * 20))
    if ctx.is_first:
        doc = ctx.document
        doc.core_properties.title = next(p.text for p in doc.paragraphs if p.style.name == "Heading 1")
        doc.core_properties.author = "Typeast Contributors"
        doc.core_properties.subject = "Independent reprint of the U.S. Bureau of Labor Statistics release"
