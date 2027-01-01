"""Turn a two-column Pandoc series into a self-contained, editable Word chart."""
from datetime import date
from io import BytesIO
from math import ceil

from docx.opc.constants import CONTENT_TYPE as CT, RELATIONSHIP_TYPE as RT
from docx.opc.part import Part
from docx.shared import Pt
from lxml import etree as ET
from lxml.builder import ElementMaker
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font

from typeast import TransformContext, WriteContext, renderer, toolkit

from .issue import MONTHS

CHART = "http://schemas.openxmlformats.org/drawingml/2006/chart"
DRAW = "http://schemas.openxmlformats.org/drawingml/2006/main"
WORD = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
WML = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
C = ElementMaker(namespace=CHART, nsmap={"c": CHART, "a": DRAW, "r": REL})
A = ElementMaker(namespace=DRAW, nsmap={"a": DRAW})
WP = ElementMaker(namespace=WORD, nsmap={"wp": WORD})


def workbook(points, source):
    book = Workbook()
    book.properties.creator = "Typeast Contributors"
    sheet = book.active
    sheet.title = "Series"
    sheet.append(["Month", "Real average hourly earnings, monthly change (%)"])
    for period, value in points:
        sheet.append([period, value])
        sheet.cell(sheet.max_row, 2).number_format = "0.0"
    sheet.column_dimensions["A"].width = 18
    sheet.column_dimensions["B"].width = 56
    sheet.append([])
    sheet.append([source])
    sheet.merge_cells(start_row=sheet.max_row, end_row=sheet.max_row, start_column=1, end_column=2)
    for row in sheet:
        for cell in row:
            cell.font = Font(name="Arial", size=10, bold=cell.row == 1)
            if cell.row == 1 or (cell.column == 1 and cell.row < sheet.max_row):
                cell.alignment = Alignment(horizontal="center")
    output = BytesIO()
    book.save(output)
    return output.getvalue()


def text_props():
    props = A.defRPr(A.solidFill(A.srgbClr(val="000000")), A.latin(typeface="Arial"), sz="1050")
    return C.txPr(A.bodyPr(), A.lstStyle(), A.p(A.pPr(props), A.endParaRPr(lang="en-US")))


def series_data(points):
    count = len(points)

    def ref(col, data, numeric=False):
        cache = C.numCache(C.formatCode("0.0")) if numeric else C.strCache()
        cache.append(C.ptCount(val=str(count)))
        for index, value in enumerate(data):
            cache.append(C.pt(C.v(str(value)), idx=str(index)))
        reference = C.numRef if numeric else C.strRef
        return reference(C.f(f"Series!${col}$2:${col}${count + 1}"), cache)

    return C.ser(C.idx(val="0"), C.order(val="0"), C.tx(C.v("Monthly change (%)")),
                 C.spPr(A.solidFill(A.srgbClr(val="99CCFF")),
                        A.ln(A.solidFill(A.srgbClr(val="000000")), w="7620")),
                 C.cat(ref("A", [p[0] for p in points])),
                 C.val(ref("B", [p[1] for p in points], numeric=True)))


def axis_line():
    return C.spPr(A.ln(A.solidFill(A.srgbClr(val="808080")), w="6350"))


def chart_xml(points, relationship):
    # Fractions of the inline chart rectangle. Label space is outside the plot.
    layout = C.layout(C.manualLayout(C.layoutTarget(val="inner"), C.xMode(val="edge"),
                                    C.yMode(val="edge"), C.x(val="0.056"), C.y(val="0.04"),
                                    C.w(val="0.935"), C.h(val="0.866")))
    labels = C.dLbls(C.numFmt(formatCode="0.0", sourceLinked="0"), text_props(),
                     C.dLblPos(val="outEnd"), C.showLegendKey(val="0"), C.showVal(val="1"),
                     C.showCatName(val="0"), C.showSerName(val="0"))
    bars = C.barChart(C.barDir(val="col"), C.grouping(val="clustered"), C.varyColors(val="0"),
                      series_data(points), labels, C.gapWidth(val="50"), C.axId(val="1"), C.axId(val="2"))
    x_axis = C.catAx(C.axId(val="1"), C.scaling(C.orientation(val="minMax")), C.axPos(val="b"),
                     C.majorTickMark(val="out"), C.minorTickMark(val="none"), C.tickLblPos(val="low"),
                     axis_line(), text_props(), C.crossAx(val="2"), C.crosses(val="autoZero"),
                     C.auto(val="1"), C.lblAlgn(val="ctr"), C.lblOffset(val="30"),
                     C.tickLblSkip(val="1"), C.tickMarkSkip(val="1"))
    limit = max(1, ceil(max(abs(v) for _, v in points) * 1.25))
    y_axis = C.valAx(C.axId(val="2"), C.scaling(C.orientation(val="minMax"),
                     C.max(val=str(limit)), C.min(val=str(-limit))), C.axPos(val="l"),
                     C.numFmt(formatCode="0.0", sourceLinked="0"), C.majorTickMark(val="none"),
                     C.minorTickMark(val="none"), C.tickLblPos(val="low"), axis_line(), text_props(),
                     C.crossAx(val="1"), C.crosses(val="autoZero"), C.crossBetween(val="between"),
                     C.majorUnit(val=str(limit)))
    plot = C.plotArea(layout, bars, x_axis, y_axis,
                      C.spPr(A.noFill(), A.ln(A.solidFill(A.srgbClr(val="000000")), w="7620")))
    space = C.chartSpace(C.lang(val="en-US"), C.roundedCorners(val="0"),
                         C.chart(C.autoTitleDeleted(val="1"), plot, C.plotVisOnly(val="1")),
                         C.spPr(A.noFill(), A.ln(A.noFill())),
                         C.externalData(C.autoUpdate(val="0"), {f"{{{REL}}}id": relationship}))
    return ET.tostring(space, xml_declaration=True, encoding="UTF-8", standalone=True)


def insert_chart(paragraph, points, source, description):
    owner = paragraph.part
    package = owner.package
    sheet = Part(package.next_partname("/word/embeddings/Series%d.xlsx"), CT.SML_SHEET,
                 workbook(points, source), package)
    chart = Part(package.next_partname("/word/charts/chart%d.xml"), CT.DML_CHART, package=package)
    chart._blob = chart_xml(points, chart.relate_to(sheet, RT.PACKAGE))
    rid = owner.relate_to(chart, RT.CHART)
    graphic = A.graphic(A.graphicData(C.chart({f"{{{REL}}}id": rid}), uri=CHART))
    drawing = ET.Element(f"{{{WML}}}drawing")
    drawing.append(WP.inline(WP.extent(cx=str(Pt(512)), cy=str(Pt(212))),
                             WP.docPr(id=str(owner.next_id), name=source, descr=description), graphic))
    paragraph.add_run()._r.append(drawing)


@renderer.transform("Div.trend", name="trend",
                    summary="Keep the monthly observations on their local chart until Word is available.")
def prepare_chart(ctx: TransformContext) -> None:
    table, = ctx.select("Table.observations")
    rows = table["c"][4][0][3]
    points = []
    for i, (_, (month, amount)) in enumerate(rows):
        day = date.fromisoformat(toolkit.plain(month[-1]) + "-01")
        label = MONTHS[day.month - 1][:3]
        if i in (0, len(rows) - 1):
            label += f" '{day.year % 100:02d}"
        points.append((label, float(toolkit.plain(amount[-1]))))
    ctx.local["points"] = points
    ctx.node["c"][1].remove(table)
    ctx.node["c"][1].append({"t": "Para", "c": [{"t": "Str", "c": "Chart"}]})


@renderer.write("Div.trend", name="trend", summary="Embed an editable column chart and its data sheet.")
def write_chart(ctx: WriteContext) -> None:
    units, plot = ctx.elements
    units.style = "Chart Caption"
    units.paragraph_format.left_indent = Pt(5.5)
    kind = dict(ctx.node["c"][0][2])["series"]
    first = kind == "all"
    units.paragraph_format.space_after = Pt(8.5 if first else 0)
    plot.clear()
    plot.style = "Normal"
    plot.paragraph_format.line_spacing = 1.0
    plot.paragraph_format.space_after = Pt(13.3 if first else 22.5)
    index = 1 if first else 2
    source = f"U.S. Bureau of Labor Statistics, Real Earnings, {ctx.local['points'][-1][0]}, Chart {index}"
    population = "all employees" if first else "production and nonsupervisory employees"
    insert_chart(plot, ctx.local["points"], source, f"Monthly percent change in real hourly earnings, {population}")
    ctx.report["observations"] = len(ctx.local["points"])
