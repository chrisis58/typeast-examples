"""Write a square-grid booklet or a large-print line booklet from the same items."""
import re

from docx.enum.text import WD_UNDERLINE
from docx.oxml.ns import qn
from docx.shared import Pt

from typeast import TransformContext, WriteContext, renderer, toolkit

from .answers import answer
from .word import (Align, BLUE, INK, PALE, WHITE, border, cell, font, fractions, frame, layout,
                   paragraph, row, spacer, table, tag)

PITCH = 19.85
LARGE_WIDTH = 510.2


@renderer.transform("Div.question", name="typeset-question", summary="Choose numeric conventions for print.")
def typeset(ctx: TransformContext) -> None:
    (name, classes, _), blocks = ctx.node["c"]
    ctx.local["number"] = int(name[1:])
    ctx.local["first"] = "page-start" in classes
    ctx.local["marks"] = 2 if "method" in classes else 1
    ctx.local["edition"] = ctx.meta.inject("edition", default="standard")
    if ctx.local["edition"] == "large":
        for item in blocks[0]["c"]:
            if item["t"] == "Str":
                # The modified paper separates thousands and uses raised decimal points.
                item["c"] = item["c"].replace(",", "\u00a0").replace(".", "\u200a·\u200a")
        if "method" in classes and blocks[0]["c"][2].get("c") == "×":
            digits = blocks[0]["c"][0]
            digits["c"] = f"{int(digits['c']):,}".replace(",", "\u00a0")
    elif "method" in classes:
        ctx.local["operation"] = toolkit.plain(blocks[0]["c"]).split()


def gap(p, large):
    """An empty cell keeps the missing operand writable at the correct position."""
    before, after = p.text.split("□")
    parent = p._parent
    size, leading = (32, 47) if large else (18, 23)
    indent = 0 if large else 17.5
    width = (LARGE_WIDTH - 70.85) if large else 21*PITCH - indent
    start = (192 if large else 219.8 - indent) if before else 0
    box = (209.6 if "\u00a0" in after else 167) if large else 99.25
    if large and before:
        upper, _, before = before.partition("=")
        p.clear()
        font(p.add_run(upper + "="), 32, True)
        layout(p, 44, after=17)
        before = before.lstrip()
    left = paragraph(parent, before, size=size, bold=large, leading=leading)
    right = paragraph(parent, after, size=size, bold=large, leading=leading)
    widths = [start, box, width - start - box] if start else [box, width - box]
    holder = table(widths, indent=indent)
    r = row(holder, 56.5 if large else 39.5)
    if start:
        cell(r, start, left)
    cell(r, box, edges=frame(INK if large else BLUE, 24 if large else 16))
    cell(r, widths[-1], right)
    return ([p] if large and start else []) + [holder, paragraph(parent, leading=1)]


def grid_table(name, columns):
    edges = [*frame(), border("insideH", "B9B9B9", 4), border("insideV", "B9B9B9", 4)]
    return table(columns, edges=edges, name=name)


def squares(r, count, x, y, *, grid_text=None, boundaries=()):
    """Merge a 5 by 2 answer area and rule the written calculations."""
    col = 0
    while col < count:
        if col == x and y in (0, 1):
            cell(r, 5*PITCH, span=5, merge="restart" if y == 0 else "continue", edges=frame(BLUE, 16))
            col += 5
            continue
        parts = [grid_text[col]] if grid_text and col in grid_text else []
        edges = [border(side, INK, 13) for side, cols in boundaries if col in cols]
        cell(r, PITCH, *parts, edges=edges)
        col += 1


def method_row(parent, i, operation):
    a, op, b = operation
    labels, boundaries = {}, []
    if op == "×":
        if i in (1, 2):
            value = a if i == 1 else b
            labels.update(enumerate(value, 7 - len(value)))
        if i == 2:
            labels[1] = op
            boundaries = [("bottom", range(2, 7))]
    elif i == 2:
        labels.update(enumerate(b + a, 1))
        boundaries = [("top", range(3, 3+len(a))), ("left", [3])]
    return ({j: paragraph(parent, text, size=18, leading=PITCH, align=Align.CENTER)
             for j, text in labels.items()}, boundaries)


def marking(parent, marks):
    box = table([28.35], indent=12.75)
    cell(row(box, 28.35), 28.35, edges=frame(), fill=WHITE)
    text = "1 mark" if marks == 1 else "2 marks"
    note = paragraph(parent, text, size=10, leading=13, bold=True, before=4, after=15, align=Align.CENTER)
    return [box, note]


def standard(ctx):
    p = ctx.native
    parent = p._parent
    n = ctx.local["number"]
    marks = ctx.local["marks"]
    method = marks == 2
    blank = "□" in p.text
    spacer(p, 1 if ctx.local["first"] else PITCH-1.1, page=ctx.local["first"])
    title = f"Question {n} ({marks} {'marks' if method else 'mark'})"
    grid = grid_table(title, [48.2, *([PITCH]*21), 53.85])
    p._p.addprevious(grid)
    label = paragraph(parent, str(n), size=18, leading=24, before=20.8, align=Align.CENTER, bold=True, colour=BLUE)
    count = 12 if method else 9
    for i in range(count):
        r = row(grid, 3*PITCH if i == 0 and not method else PITCH)
        merge = "restart" if i == 0 else "continue"
        edges = [border("right")]
        parts = [label] if i == 0 else []
        if method and i == 3:
            parts = [paragraph(parent, "Show\nyour\nmethod", size=10, leading=13, style="Method",
                               bold=True, align=Align.CENTER)]
            edges.insert(0, border("top"))
        cell(r, 48.2, *parts, merge="restart" if parts else "continue", edges=edges,
             align="center" if i == 3 and method else "top")
        if not method and i == 0:
            layout(p, 24, size=18, left=16.5, style="Arithmetic")
            p.paragraph_format.line_spacing = 1.0
            fractions(p, 14)
            cell(r, 21*PITCH, *(gap(p, False) if blank else [p]), span=21)
        else:
            text, rules = method_row(parent, i, ctx.local["operation"]) if method else ({}, [])
            squares(r, 21, -1 if blank else 15, i - count + 3, grid_text=text, boundaries=rules)
        cell(r, 53.85, *(marking(parent, marks) if i == 0 else []),
             merge=merge, fill=PALE, align="bottom", edges=[border("left")])
    if method or blank:
        p._p.getparent().remove(p._p)


def answer_line(p, size=32):
    rule = font(p.add_run("\u00a0"*17), size, True)
    rule.underline = WD_UNDERLINE.THICK
    rule._r.get_or_add_rPr().insert_element_before(tag("position", val=9), "w:sz")


def space_operators(p):
    """Optically match the wide arithmetic signs and lighter percentage wording."""
    for run in list(p.runs):
        if " of " in run.text:
            first_text, last_text = run.text.split(" of ")
            run.text = first_text
            font(p.add_run("\u2002\u2005of\u2005\u2002"), 24, True)
            font(p.add_run(last_text), 32, True)
        elif run.text and not run.font.superscript:
            for token in re.split(r"([+×÷−=])", run.text):
                if not token:
                    continue
                segment = font(p.add_run(token.replace(" ", "\u2005\u2006")), 32, True)
                if token in ("+", "×", "÷", "−", "="):
                    scale = 153 if token == "÷" else 111
                    segment._r.get_or_add_rPr().insert_element_before(tag("w", val=scale), "w:sz")
                run._r.addprevious(segment._r)
            p._p.remove(run._r)


def large(ctx):
    p = ctx.native
    parent = p._parent
    n = ctx.local["number"]
    first = ctx.local["first"]
    method = ctx.local["marks"] == 2
    # Allow a fraction to extend above the common baseline in the next slot.
    reserve = 21 if not first else 0
    spacer(p, 1 if first else 0.5, page=first)
    line = table([70.85, LARGE_WIDTH-70.85], name=f"Question {n}")
    p._p.addprevious(line)
    blank = "□" in p.text
    two_lines = blank and not p.text.startswith("□")
    height = 322.7 if two_lines else 256.1
    r = row(line, 752 if method else height - 21 + reserve)
    has_fraction = bool(p._p.xpath(".//m:f"))
    if first:
        ctx.state["exam.baseline"] = 18.4 if has_fraction else 0
    top = ctx.state["exam.baseline"] + reserve
    number = paragraph(parent, f"{n}.", size=24, leading=36, before=0.5 if method else top+8.4, bold=True)
    cell(r, 70.85, number, align="top")
    layout(p, 68 if has_fraction else 44, size=32, bold=True, style="Large Arithmetic")
    fractions(p, 26, True)
    if not blank:
        space_operators(p)
    if method:
        lead = paragraph(parent, "Work out", size=24, leading=36, before=0.5, after=28, bold=True)
        show = paragraph(parent, "Show your method.", size=24, leading=36, before=35, bold=True)
        answer = paragraph(parent, leading=50, before=523)
        answer_line(answer)
        parts = [lead, p, show, answer]
    elif blank:
        parts = gap(p, True)
        if p not in parts:
            parts.insert(0, paragraph(parent, leading=max(1, reserve - 9)))
            p._p.getparent().remove(p._p)
        else:
            p.paragraph_format.space_before = Pt(0)
    else:
        p.paragraph_format.space_before = Pt(max(0, top-18) if has_fraction else top+2)
        font(p.add_run("\u2005\u2006"), 32, True)
        answer_line(p)
        parts = [p]
    cell(r, LARGE_WIDTH-70.85, *parts, align="top")


@renderer.write("Div.question", name="answer-space", summary="Typeset arithmetic in native Word tables.")
def questions(ctx: WriteContext) -> None:
    if ctx.local["edition"] == "standard":
        standard(ctx)
    elif ctx.local["edition"] == "large":
        large(ctx)
    else:
        answer(ctx)
