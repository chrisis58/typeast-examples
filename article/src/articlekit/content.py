"""Content-level extensions for Markdown, composed chapters and tables."""
from collections import Counter
from pathlib import Path
import re
from math import isfinite
from urllib.parse import unquote, urlsplit

from typeast import StyleSet, StyleSpec, post_parse, pre_render, renderer
from typeast.engine import parse_markdown

EQUATION = StyleSpec("Numbered Equation", kind="paragraph", options={"keep-together": True})
MATH_STYLES = StyleSet("article.math", (EQUATION,))
KINDS = {"fig": "Figure", "eq": "Equation", "tab": "Table"}


def nodes(value):
    if isinstance(value, list):
        for item in value:
            yield from nodes(item)
    elif isinstance(value, dict) and "t" in value:
        yield value
        yield from nodes(value.get("c"))


def numbered(block):
    if block["t"] not in ("Div", "Figure", "Table"):
        return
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


@post_parse("cross-references", docs="articlekit::docs/cross-references.md",
            summary="Check named figures, tables and equations across the assembled tree.")
def cross_references(ctx):
    seq, targets = Counter(), {}
    blocks = ctx.ast["blocks"]
    for block in nodes(blocks):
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
    for node in nodes(blocks):
        if node["t"] != "Link":
            continue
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


@pre_render("local-images", summary="Validate local artwork and supply missing widths from the page settings.")
def local_images(ctx):
    page = ctx.ast["meta"].get("provide", {}).get("page", {})
    width = column_width(page)
    if width <= 0:
        raise ValueError("The page margins leave no room for content")
    count = scaled = 0
    for node in nodes(ctx.ast["blocks"]):
        if node["t"] != "Image":
            continue
        attr, _, (uri, _) = node["c"]
        url = urlsplit(uri)
        if url.scheme in ("http", "https", "data"):
            continue
        path = Path(unquote(uri))
        if not (ctx.resource_base / path).is_file():
            raise ValueError(f"Missing local image: {path.name}")
        count += 1
        if not {"width", "height"}.intersection(dict(attr[2])):
            attr[2].append(["width", f"{width}pt"])
            scaled += 1
    ctx.report.update(images=count, scaled=scaled, column_pt=width)


@renderer("article", section=True, page_break="none", styles=(MATH_STYLES,),
          docs="articlekit::docs/article.md",
          summary="Collect the byline and running title for the current article section.")
def article(ctx):
    if not ctx.params.get("title"):
        raise ValueError("An article needs a title")
    data = {k: ctx.params[k] for k in ("title", "short-title", "authors", "institutions") if k in ctx.params}
    ctx.section.export("article", data)
    ctx.report.update(authors=len(data.get("authors", [])))
    return ctx.blocks


@renderer("section", summary="Create a heading from a reusable Markdown section's heading and level.")
def section(ctx):
    heading = ctx.params.get("heading")
    if not isinstance(heading, str) or not heading.strip() or "\n" in heading:
        raise ValueError("section needs one heading")
    level = int(ctx.params.get("level", 1))
    if not 1 <= level <= 6:
        raise ValueError("level must be between 1 and 6")
    title = parse_markdown("#" * level + " " + heading, ctx.path.parent)["blocks"][0]
    # The enclosing .compose instance supplies an independent target for repeated headings.
    title["c"][1][0] = ""
    ctx.report.update(level=level)
    return [title, *ctx.blocks]


@renderer("data-table", summary="Set proportional column widths on one native Markdown or CSV table.")
def data_table(ctx):
    tables = [n for n in nodes(ctx.blocks) if n["t"] == "Table"]
    if len(tables) != 1:
        raise ValueError("data-table expects one table")
    columns = tables[0]["c"][2]
    weights = ctx.params.get("widths", [1] * len(columns))
    if (not isinstance(weights, list) or len(weights) != len(columns) or
            any(type(w) not in (int, float) or not isfinite(w) or w <= 0 for w in weights)):
        raise ValueError(f"widths needs {len(columns)} positive numbers")
    total = sum(weights)
    for col, value in zip(columns, weights):
        col[1] = {"t": "ColWidth", "c": value / total}
    ctx.report.update(columns=len(columns))
    return ctx.blocks
