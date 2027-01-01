"""Candidate forms, instructions and imprint. All words remain selectable."""
from typeast import WriteContext, renderer

from .questions import PITCH, LARGE_WIDTH, squares
from .word import Align, BLUE, INK, PALE, WHITE, border, cell, font, frame, layout, paragraph, row, spacer, table, tag


def band(p, fill):
    props = p._p.get_or_add_pPr()
    props.insert_element_before(tag("shd", val="clear", fill=fill), "w:spacing", "w:ind", "w:jc")


def candidates(labels, large):
    """Use editable cells even for the separate date-of-birth fields."""
    widths = ([130.4, 42, 69, 75, 73, 54, 66.8] if large
              else [102.05, 48.2, 59.5, 48.2, 59.5, 48.2, 59.5])
    form = table(widths, indent=0 if large else 43.6, name="Candidate details")
    labels[0]._p.addprevious(form)
    for index, p in enumerate(labels):
        r = row(form, 48.2 if large else 32.6)
        layout(p, 25 if large else 16, size=18 if large else 12, bold=large, left=0 if large else 8)
        cell(r, widths[0], p, edges=[] if large else frame(), align="bottom" if large else "center")
        if index == 3:
            for i, name in enumerate(("Day", "Month", "Year")):
                label = paragraph(p._parent, name, size=18 if large else 12, leading=24 if large else 16,
                                  bold=large, align=Align.CENTER)
                cell(r, widths[2*i+1], label, edges=[] if large else frame(), align="bottom" if large else "center")
                cell(r, widths[2*i+2], edges=[border("bottom", INK, 15)] if large else frame())
        else:
            cell(r, sum(widths[1:]), span=6, edges=[border("bottom", INK, 15)] if large else frame())


@renderer.write("Div.cover", name="candidate-form", summary="Build a write-in form with separate date fields.")
def cover(ctx: WriteContext) -> None:
    year, level, subject, paper, *labels = ctx.elements
    large = ctx.meta.inject("edition", default="standard") == "large"
    if large:
        spacer(year, 21)
        layout(year, 32, size=24, bold=True)
        layout(level, 57, size=48, bold=True, after=25)
        layout(subject, 32, size=24, bold=True, after=6)
        layout(paper, 50, size=42, bold=True, after=45)
        title = paragraph(year._parent, "MODIFIED LARGE PRINT", size=42, leading=52, after=20, bold=True)
        paper._p.addnext(title._p)
    else:
        layout(year, 40, size=20, bold=True, colour=WHITE, left=-47.2, right=175.5)
        year.runs[0].text = "\u00a0"*8 + year.runs[0].text
        band(year, INK)
        layout(level, 83, size=49, bold=True, colour=WHITE, left=-47.2, right=175.5)
        level.runs[0].text = "\u00a0"*3 + level.runs[0].text
        band(level, BLUE)
        layout(subject, 48, size=35, bold=True, before=40, left=43.6)
        layout(paper, 41, size=27, before=5, after=41, left=43.6)
        imprint = paragraph(year._parent, "TYPEAST     /     PRACTICE EDITION", size=10, leading=14,
                            before=228, align=Align.CENTER, bold=True, colour=BLUE)
        labels[-1]._p.addnext(imprint._p)
    candidates(labels, large)


@renderer.write("Div.markers", name="marker-note")
def markers(ctx: WriteContext) -> None:
    heading, note = ctx.elements
    layout(heading, 24, size=18, before=26)
    layout(note, 16, size=12, right=12)


def enclosure(paragraphs, width, left, colour, height=None, fill=None, weight=10):
    box = table([width], indent=left, edges=frame(colour, weight), fill=fill)
    paragraphs[0]._p.addprevious(box)
    cell(row(box, height), width, *paragraphs, fill=fill, edges=frame(colour, weight))


def standard_instructions(paras):
    title, warning, *rest = paras
    spacer(title, 13, page=True)
    layout(title, 28, size=18, align=Align.CENTER)
    enclosure([title], 472, 22, INK, 38, PALE, 12)
    layout(warning, 22, size=14, align=Align.CENTER, before=18, after=14)
    for j, group in enumerate([rest[:9], rest[9:]]):
        for i, p in enumerate(group):
            layout(p, 18 if i == 0 else 16, size=14 if i == 0 else 12, left=14, right=14,
                   before=11 if i == 0 else 0, after=11 if i == len(group)-1 else 7)
        if j == 0:
            example = table([PITCH]*7, indent=14, edges=[
                *frame("B9B9B9", 4), border("insideH", "B9B9B9", 4), border("insideV", "B9B9B9", 4)])
            for i in range(4):
                squares(row(example, PITCH), 7, 1, i-1)
            group[4]._p.getparent().remove(group[4]._p)
            group[4] = example
            group[5].paragraph_format.space_before = group[5].paragraph_format.space_after
        else:
            spacer(group[0], 17)
        enclosure(group, 471, 23, "555555")


def large_instructions(paras, first_page):
    spacer(paras[0], 8 if first_page else 25, page=True)
    for i, p in enumerate(paras):
        if i == 0 and first_page:
            layout(p, 50, size=36, bold=True, align=Align.CENTER)
            enclosure([p], LARGE_WIDTH-2, 1, INK, 68, weight=24)
            continue
        if i == 2:
            layout(p, 40, size=32, bold=True, after=13)
            continue
        layout(p, 32, before=40 if i == 1 and first_page else 0, after=26 if i == 1 else 22, style="Large Instructions")
        for r in p.runs:
            font(r, 32 if r.bold else 24, True)


@renderer.write("Div.instructions, Div.scoring", name="rubric", summary="Flow the rubric over one or two pages.")
def instructions(ctx: WriteContext) -> None:
    if ctx.meta.inject("edition", default="standard") == "large":
        large_instructions(ctx.elements, ctx.matches("Div.instructions"))
    else:
        standard_instructions(ctx.elements)


@renderer.write("Div.blank, Div.end", name="turn-page")
def turn_page(ctx: WriteContext) -> None:
    first, *rest = ctx.elements
    if ctx.meta.inject("edition", default="standard") == "large":
        spacer(first, 10 if ctx.matches("Div.end") else 1, page=True)
        layout(first, 50, size=36, bold=True, align=Align.CENTER)
        if ctx.matches("Div.end"):
            enclosure([first], 504, 3, INK, 80, weight=32)
    else:
        spacer(first, 320, page=True)
        layout(first, 18, size=11.5, align=Align.CENTER, after=7)
        layout(rest[0], 18, size=11.5, align=Align.CENTER)


@renderer.write("Div.credits", name="attribution", summary="Identify the adapted paper and the OGL terms.")
def credits(ctx: WriteContext) -> None:
    large = ctx.meta.inject("edition", default="standard") == "large"
    paragraphs = ctx.elements
    spacer(paragraphs[0], 290 if large else 297, page=True)
    for i, p in enumerate(paragraphs):
        layout(p, 21 if large else 16, size=15 if large else 11.5, before=15 if i in (2, 4) else 0,
               after=6 if i in (3, 6, 7) else 0, left=0 if large else 14, right=0 if large else 14)
    paragraphs[1].add_run("  •  " + ("Modified large print" if large else "Standard print"))
    for p in (paragraphs[3], paragraphs[7]):
        for link in p.hyperlinks:
            for run in link.runs:
                font(run, 13 if large else 11.5, colour=BLUE)
