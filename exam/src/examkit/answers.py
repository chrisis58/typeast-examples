"""Teacher-only answer table. The student pipeline never opens the key."""
from .word import Align, BLUE, WHITE, border, cell, fractions, layout, paragraph, row, table


WIDTHS = (49, 235, 155, 70)
LABELS = ("Q", "Calculation", "Answer", "Marks")


def begin(p, start, end):
    parent = p._parent
    title = paragraph(parent, "Mathematics   /   Paper 1: arithmetic", size=23, leading=30,
                      colour=BLUE, bold=True, page=start != 1)
    p._p.addprevious(title._p)
    sub = paragraph(parent, f"2024 KEY STAGE 2     •     ANSWERS     /     QUESTIONS {start}–{end}     /     40 MARKS IN TOTAL",
                    leading=17, after=9, bold=True, size=10)
    p._p.addprevious(sub._p)
    tbl = table(WIDTHS, edges=[border("insideH", "B2BCCA", 4), border("bottom", BLUE, 9)],
                name=f"Answers for questions {start}–{end}")
    p._p.addprevious(tbl)
    header = row(tbl, 22)
    for label, width in zip(LABELS, WIDTHS, strict=True):
        value = paragraph(parent, label, size=11, leading=15, bold=True, colour=WHITE,
                          align=Align.CENTER if label in ("Q", "Marks") else Align.LEFT)
        cell(header, width, value, fill=BLUE)
    return tbl


def note(parent, last):
    if last:
        text = ("Questions 20, 25, 30 and 36 carry two marks. For an incorrect answer, one mark may be "
                "available for a complete method with at most one arithmetic error. See the formal rules "
                "in the mark schemes, pp. 18–21. The modified large print guidance, p. 4, allows any "
                "appropriate method for visually impaired pupils.")
    else:
        text = ("One exact answer is shown for each question. Accept equivalent fractions, mixed numbers "
                "and exact decimals where allowed. Use the original mark schemes for recurring decimals, "
                "method marks and other marking decisions.")
    return paragraph(parent, text, size=10, leading=12.5, before=9)


def answer(ctx):
    expression, result = ctx.elements
    n = ctx.local["number"]
    parent = expression._parent
    if ctx.local["first"]:
        ctx.state["exam.answer-table"] = begin(expression, n, n + 17)
    tbl = ctx.state["exam.answer-table"]
    if n in (18, 36):
        info = note(parent, n == 36)
        attr = paragraph(parent, "© Crown copyright 2024. Contains material developed by the Standards and "
                         "Testing Agency for 2024 national curriculum assessments and licensed under Open "
                         "Government Licence v3.0\nhttps://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/",
                         size=9, leading=11, before=9)
        result._p.addnext(attr._p)
        result._p.addnext(info._p)
    r = row(tbl, 32)
    for p in (expression, result):
        layout(p, 31, size=13, style="Key Row")
        if p._p.xpath(".//m:f"):
            p.add_run("\u200b")  # Keep a fraction-only answer inline.
        p.paragraph_format.line_spacing = 1.0
        fractions(p, 10)
    name = paragraph(parent, str(n), size=12, leading=17, bold=True, colour=BLUE, align=Align.CENTER)
    score = paragraph(parent, str(ctx.local["marks"]), size=12, leading=17, align=Align.CENTER)
    for width, p in zip(WIDTHS, (name, expression, result, score), strict=True):
        cell(r, width, p, fill="EFF3F8" if n % 2 == 0 else WHITE)
