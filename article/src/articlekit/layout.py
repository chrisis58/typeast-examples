"""A single article can use a journal sidebar or a plain reading layout."""
from docx.shared import Pt
from typeast import LayoutContext, LayoutTarget, StyleSet, StyleSpec, renderer

from .furniture import author_block, masthead, sidebar

BYLINE = StyleSpec("Article Byline", kind="paragraph", options={"keep-with-next": True})
AFFILIATIONS = StyleSpec("Article Affiliations", kind="paragraph", options={"keep-with-next": True})
FRONT = StyleSet("article.front", (BYLINE, AFFILIATIONS))


class Page:
    def __init__(self, assets):
        self.assets = assets

    @renderer.layout(":root", name="article-page", styles=(FRONT,),
                     docs="articlekit::docs/article.md",
                     writes=(LayoutTarget.PAGE_MARGINS, LayoutTarget.HEADER, LayoutTarget.FOOTER,
                             "article.byline", "article.sidebar"),
                     summary="Place a byline, running title and optional publication information.")
    def apply(self, ctx: LayoutContext) -> None:
        doc, section = ctx.document, ctx.section
        page = ctx.meta.inject("page", default={})
        for side in ("top", "bottom", "left", "right"):
            setattr(section, side + "_margin", Pt(page.get(side + "-pt", 72)))
        # A standalone fragment needs a page, but has no article byline or masthead.
        data = ctx.exports.get("article")
        if data is None:
            return
        issue = ctx.meta.inject("publication", default={}) or {}
        masthead(section, self.assets, data, issue)
        authors = data.get("authors", [])
        units = data.get("institutions", [])
        ctx.report.update(authors=len(authors), affiliations=len(units), sidebar=bool(issue))
        if not ctx.is_first:
            return
        title = next((p for p in doc.paragraphs if p.style.name == "Title"), None)
        if title is None:
            raise ValueError("article-page needs a title in the document metadata")
        if authors:
            byline, affiliations = author_block(title, authors, units, self.assets)
            byline.style = ctx.styles.display_name(BYLINE)
            if affiliations is not None:
                affiliations.style = ctx.styles.display_name(AFFILIATIONS)
        if issue:
            width = section.left_margin.pt - 39
            if width < 90:
                raise ValueError("A publication sidebar needs a left margin of at least 129 pt")
            sidebar(doc, self.assets, issue, title, width)
        props = doc.core_properties
        props.author = ", ".join(item["name"] for item in authors)
        props.last_modified_by = ""
        props.title = data["title"][:255]
        props.subject = str(issue.get("doi", ""))
        props.comments = ""
