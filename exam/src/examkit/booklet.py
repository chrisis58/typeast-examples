"""A4 booklets with a binding edge and outside page numbers."""
from docx.enum.text import WD_TAB_ALIGNMENT
from docx.oxml.ns import qn
from docx.shared import Pt
from typeast import LayoutContext, LayoutTarget, renderer

from .word import Align, BLUE, field, font, layout, tag


@renderer.layout(":root", name="booklet", writes=(LayoutTarget.PAGE_MARGINS, LayoutTarget.FOOTER),
                 summary="Mirror the binding edge and place live PAGE fields in the footer.")
def booklet(ctx: LayoutContext) -> None:
    edition = ctx.meta.inject("edition", default="standard")
    doc = ctx.document
    section = ctx.section
    large = edition == "large"
    key = edition == "answers"
    suffix = {"standard": "", "large": " • Modified large print", "answers": " • Teacher key"}[edition]
    doc.core_properties.title = "2024 key stage 2 mathematics • Paper 1: arithmetic" + suffix
    doc.core_properties.author = "Typeast Contributors"
    doc.core_properties.subject = "Independent practice edition, adapted from the Standards and Testing Agency"
    if not key:
        settings = doc.settings.element
        mirrored = settings.find(qn("w:mirrorMargins"))
        if mirrored is None:
            mirrored = tag("mirrorMargins")
            settings.insert_element_before(mirrored, "w:bordersDoNotSurroundHeader", "w:defaultTabStop", "w:compat")
        mirrored.set(qn("w:val"), "1")
        doc.settings.odd_and_even_pages_header_footer = True
        section.different_first_page_header_footer = True
    section.left_margin = Pt(43 if key else 56.7 if large else 47.2)
    section.right_margin = Pt(43 if key else 28.35)
    section.top_margin = Pt(38 if key else 27 if large else 55.7)
    section.bottom_margin = Pt(40 if key else 27 if large else 49)
    section.header_distance = Pt(12)
    section.footer_distance = Pt(16 if large else 25)
    if large:
        imprint = layout(section.first_page_footer.paragraphs[0], 14, align=Align.RIGHT)
        font(imprint.add_run("TYPEAST  /  PRACTICE EDITION"), 10)
    if key:
        p = layout(section.footer.paragraphs[0], 13, align=Align.RIGHT)
        font(p.add_run("PRACTICE   /   TEACHER KEY      "), 9, True, BLUE)
        field(p, "PAGE")
        return
    for even, footer in ((False, section.footer), (True, section.even_page_footer)):
        p = layout(footer.paragraphs[0], 14, left=0 if large else 35, right=0 if large else 35)
        if large:
            p.paragraph_format.tab_stops.add_tab_stop(Pt(510), WD_TAB_ALIGNMENT.RIGHT)
        elif not even:
            p.alignment = Align.RIGHT
        font(p.add_run("Page "), 10 if large else 11.5)
        field(p, "PAGE", size=10 if large else 11.5)
        if large:
            font(p.add_run("\tTYPEAST  /  PRACTICE"), 10)
        else:
            font(p.add_run(" of "), 11.5)
            field(p, "NUMPAGES", size=11.5)
