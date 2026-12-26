"""A single article can use a journal sidebar or a plain reading layout."""
from docx.shared import Pt
from typeast import LayoutTarget, StyleSet, StyleSpec, layout

from .furniture import author_block, masthead, sidebar

BYLINE = StyleSpec("Article Byline", kind="paragraph", options={"keep-with-next": True})
AFFILIATIONS = StyleSpec("Article Affiliations", kind="paragraph", options={"keep-with-next": True})
FRONT = StyleSet("article.front", (BYLINE, AFFILIATIONS))


def validate_metadata(params):
    if not isinstance(params.get("title"), str) or not params["title"].strip():
        raise ValueError("article-page requires a non-empty title")


class Page:
    def __init__(self, assets):
        self.assets = assets

    @layout("article-page", styles=(FRONT,), validate=validate_metadata,
            writes=(LayoutTarget.PAGE_MARGINS, LayoutTarget.HEADER, LayoutTarget.FOOTER,
                    "article.byline", "article.sidebar"),
            summary="Place a byline, running title and optional publication information.")
    def apply(self, ctx):
        doc, section = ctx.document, ctx.section
        data = ctx.exports.get("article")
        if not data:
            raise ValueError("article-page requires an article renderer on this section")
        issue = ctx.inject("publication", default={}) or {}
        page = ctx.inject("page", default={})
        for side in ("top", "bottom", "left", "right"):
            setattr(section, side + "_margin", Pt(page.get(side + "-pt", 72)))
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
