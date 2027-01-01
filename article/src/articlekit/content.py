"""Content-level extensions for Markdown, composed chapters and tables."""
from collections import Counter
from math import isfinite
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit
from urllib.request import url2pathname

from docx.shared import Pt
from typeast import PostParseContext, PreRenderContext, StyleSet, StyleSpec, TransformContext, hook, renderer
from typeast.builtins import parse_markdown

EQUATION = StyleSpec("Numbered Equation", kind="paragraph", options={"keep-together": True})
MATH_STYLES = StyleSet("article.math", (EQUATION,))
KINDS = {"fig": "Figure", "eq": "Equation", "tab": "Table"}


def numbered(block):
    anchor = block["c"][0][0]
    prefix = anchor.partition("_")[0]
    if "_" not in anchor or prefix not in KINDS:
        return
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{1,39}", anchor):
        raise ValueError(f"Invalid Word bookmark {anchor!r}. Use at most 40 letters, digits or underscores.")
    obj = block
    if block["t"] == "Div":
        if len(block["c"][1]) != 1:
            raise ValueError(f"{anchor} needs exactly one object")
        obj = block["c"][1][0]
    kind = KINDS[prefix]
    if kind == "Equation":
        if (obj["t"] != "Para" or len(obj["c"]) != 1 or obj["c"][0]["t"] != "Math"
                or obj["c"][0]["c"][0]["t"] != "DisplayMath"):
            raise ValueError(f"{anchor} needs a single display equation")
    elif obj["t"] != kind or not obj["c"][1][1]:
        raise ValueError(f"{anchor} needs a captioned {kind}")
    return anchor, kind, obj


@hook.post_parse("cross-references", docs="articlekit::docs/cross-references.md",
                 summary="Check named figures, tables and equations across the assembled tree.")
def cross_references(ctx: PostParseContext) -> None:
    seq, targets = Counter(), {}
    for block in ctx.select("Div, Figure, Table"):
        item = numbered(block)
        if not item:
            continue
        anchor, kind, obj = item
        if anchor in targets:
            raise ValueError(f"Duplicate anchor: {anchor}")
        seq[kind] += 1
        label = f"{kind}\u00a0{seq[kind]}"
        targets[anchor] = label
        if kind == "Equation":
            block["c"][0][2].append(["custom-style", EQUATION.key])
        else:
            caption = obj["c"][1][1][0]["c"]
            caption[:0] = [{"t": "Strong", "c": [{"t": "Str", "c": label + ":"}]}, {"t": "Space"}]
    links = 0
    for node in ctx.select("Link"):
        _, text, (href, _) = node["c"]
        if not re.match(r"^#(fig|tab|eq)_", href):
            continue
        if href[1:] not in targets:
            raise ValueError(f"Unknown cross-reference: {href}")
        if not text:
            text.append({"t": "Str", "c": targets[href[1:]]})
        links += 1
    ctx.report.update(objects=dict(seq), links=links)


def column_width(page):
    # Shared workspace format is A4. Margins vary by publication and profile.
    return round(210 / 25.4 * 72 - page.get("left-pt", 72) - page.get("right-pt", 72), 1)


@hook.pre_render("local-images", summary="Validate local artwork and supply missing widths from the page settings.")
def local_images(ctx: PreRenderContext) -> None:
    page = ctx.meta.inject("page", default={})
    width = column_width(page)
    if width <= 0:
        raise ValueError("The page margins leave no room for content")
    # Pandoc sizes images against the reference page before Layout runs.
    ctx.ast["meta"].setdefault("docx", {})["margin-cm"] = {
        side: Pt(page.get(side + "-pt", 72)).cm for side in ("top", "bottom", "left", "right")
    }
    count = scaled = 0
    for node in ctx.select("Image"):
        attr, _, (uri, _) = node["c"]
        url = urlsplit(uri)
        if url.scheme == "file":
            if url.netloc not in ("", "localhost"):
                continue
            path = Path(url2pathname(url.path))
        elif url.netloc or (url.scheme and not Path(uri).is_absolute()):
            continue
        else:
            path = Path(unquote(uri.partition("?")[0].partition("#")[0]))
        if not (ctx.resource_base / path).is_file():
            raise ValueError(f"Missing local image: {path.name}")
        count += 1
        if not {"width", "height"}.intersection(dict(attr[2])):
            attr[2].append(["width", f"{width}pt"])
            scaled += 1
    ctx.report.update(images=count, scaled=scaled, column_pt=width)


@renderer.transform("Div.article", name="article", styles=(MATH_STYLES,),
                    docs="articlekit::docs/article.md",
                    summary="Export the byline and running title to the article layout.")
def article(ctx: TransformContext) -> None:
    data = {k: ctx.meta[k] for k in ("title", "short-title", "authors", "institutions") if k in ctx.meta}
    if not isinstance(data.get("title"), str) or not data["title"].strip():
        raise ValueError("An article requires a non-empty title")
    ctx.section.export("article", data)
    ctx.report.update(authors=len(data.get("authors", [])))


@renderer.transform("Div.article-heading", name="article-heading",
                    docs="articlekit::docs/article.md",
                    summary="Insert a heading without starting a new Word section.")
def article_heading(ctx: TransformContext) -> None:
    heading = ctx.meta.param("heading", ctx.meta.get("heading"))
    if not isinstance(heading, str) or not heading.strip() or "\n" in heading:
        raise ValueError("article-heading needs one heading")
    level = int(ctx.meta.param("level", ctx.meta.get("level", 1)))
    if not 1 <= level <= 6:
        raise ValueError("level must be between 1 and 6")
    title = parse_markdown("#" * level + " " + heading, ctx.path.parent)["blocks"][0]
    # Keep the composition's bookmark on the original Div, even for repeated headings.
    title["c"][1][0] = ""
    ctx.node["c"][1].insert(0, title)
    ctx.report.update(level=level)


@renderer.transform("Div.data-table", name="data-table",
                    docs="articlekit::docs/csv-table.md",
                    summary="Assign column proportions to one Markdown or CSV table.")
def data_table(ctx: TransformContext) -> None:
    tables = ctx.select("Table")
    if len(tables) != 1:
        raise ValueError("data-table expects one table")
    columns = tables[0]["c"][2]
    weights = ctx.meta.param("widths", ctx.meta.get("widths", [1] * len(columns)))
    if (not isinstance(weights, list) or len(weights) != len(columns) or
            any(type(w) not in (int, float) or not isfinite(w) or w <= 0 for w in weights)):
        raise ValueError(f"widths needs {len(columns)} positive numbers")
    total = sum(weights)
    for col, value in zip(columns, weights):
        col[1] = {"t": "ColWidth", "c": value / total}
    ctx.report.update(columns=len(columns))
