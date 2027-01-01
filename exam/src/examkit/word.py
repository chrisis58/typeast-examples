"""Native Word building blocks shared by both print formats."""
from docx.enum.text import WD_ALIGN_PARAGRAPH as Align
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor
from docx.text.paragraph import Paragraph

INK = "1C1C1B"
BLUE = "005DA8"
PALE = "C6D2EB"
WHITE = "FFFFFF"
SIDES = ("top", "left", "bottom", "right")


def tag(name, **attrs):
    node = OxmlElement("w:" + name)
    for key, value in attrs.items():
        node.set(qn("w:" + key), str(value))
    return node


def font(run, size, bold=None, colour=None):
    run.font.name = "Arial"
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if colour:
        run.font.color.rgb = RGBColor.from_string(colour)
    return run


def layout(p, leading, *, size=None, bold=None, colour=None, align=Align.LEFT,
           before=0, after=0, left=0, right=0, style="Normal", page=False):
    p.style = style
    fmt = p.paragraph_format
    fmt.alignment = align
    fmt.space_before = Pt(before)
    fmt.space_after = Pt(after)
    fmt.line_spacing = Pt(leading)
    fmt.left_indent = Pt(left)
    fmt.right_indent = Pt(right)
    fmt.first_line_indent = Pt(0)
    fmt.page_break_before = page
    if size:
        for run in p.runs:
            font(run, size, bold, colour)
    return p


def paragraph(parent, text="", *, size=12, leading=16, bold=None, colour=None, **options):
    p = Paragraph(tag("p"), parent)
    if text:
        font(p.add_run(text), size, bold, colour)
    return layout(p, leading, **options)


def border(side, colour=INK, size=8):
    return tag(side, val="single", color=colour, sz=size, space=0)


def frame(colour=INK, size=8):
    return [border(edge, colour, size) for edge in SIDES]


def table(widths, *, edges=(), indent=0, name="", fill=None):
    tbl = tag("tbl")
    props = tag("tblPr")
    widths = [round(20*w) for w in widths]
    props.append(tag("tblW", type="dxa", w=sum(widths)))
    if indent:
        props.append(tag("tblInd", type="dxa", w=round(20*indent)))
    rules = tag("tblBorders")
    rules.extend(edges or [tag(side, val="nil") for side in SIDES])
    props.append(rules)
    if fill:
        props.append(tag("shd", val="clear", fill=fill))
    props.append(tag("tblLayout", type="fixed"))
    padding = tag("tblCellMar")
    for edge in SIDES:
        padding.append(tag(edge, type="dxa", w=0))
    props.append(padding)
    # Pandoc’s default table style adds a bottom rule to the first row.
    props.append(tag("tblLook", val="0600", firstRow=0, lastRow=0, firstColumn=0, lastColumn=0,
                     noHBand=1, noVBand=1))
    if name:
        props.append(tag("tblCaption", val=name))
    tbl.append(props)
    columns = tag("tblGrid")
    columns.extend(tag("gridCol", w=w) for w in widths)
    tbl.append(columns)
    return tbl


def row(tbl, height=None):
    r = tag("tr")
    props = tag("trPr")
    props.append(tag("cantSplit"))
    if height:
        props.append(tag("trHeight", val=round(20*height), hRule="exact"))
    r.append(props)
    tbl.append(r)
    return r


def cell(r, width, *parts, span=1, merge=None, edges=(), fill=None, align="center"):
    tc = tag("tc")
    props = tag("tcPr")
    props.append(tag("tcW", type="dxa", w=round(20*width)))
    if span != 1:
        props.append(tag("gridSpan", val=span))
    if merge:
        props.append(tag("vMerge", val=merge))
    if edges:
        rules = tag("tcBorders")
        rules.extend(edges)
        props.append(rules)
    if fill:
        props.append(tag("shd", val="clear", fill=fill))
    props.append(tag("vAlign", val=align))
    tc.append(props)
    for part in parts:
        tc.append(part._p if isinstance(part, Paragraph) else part)
    if not parts or tc[-1].tag != qn("w:p"):
        tc.append(tag("p"))
    r.append(tc)
    return tc


def spacer(p, height, *, page=False):
    empty = paragraph(p._parent, leading=height, page=page)
    p._p.addprevious(empty._p)
    return empty


def field(p, name, *, size=10):
    node = tag("fldSimple", instr=" " + name + " ")
    run = font(p.add_run("1"), size, bold=True)
    node.append(run._r)
    p._p.append(node)


def fractions(p, size, bold=False):
    """Retain Pandoc's editable Office Math objects, including stacked fractions."""
    for run in p._p.xpath(".//m:r"):
        normal = OxmlElement("m:rPr")
        normal.append(OxmlElement("m:nor"))
        run.insert(0, normal)
        props = run.find(qn("w:rPr"))
        if props is None:
            props = tag("rPr")
            run.insert(1, props)
        props.append(tag("rFonts", ascii="Arial", hAnsi="Arial"))
        props.append(tag("b", val=int(bold)))
        # Word reduces the digits of inline fractions to 71% of the run size.
        props.append(tag("sz", val=round(2*size/0.71)))
    if bold:
        for math in p._p.xpath("./m:oMath"):
            math.addprevious(font(p.add_run("\u200a"), 32, True)._r)
            math.addnext(font(p.add_run("\u2005"), 32, True)._r)
