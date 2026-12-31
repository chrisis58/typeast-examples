"""Entry metadata and a CSV leaf parser. No document layout lives here."""
import csv
from dataclasses import replace
from pathlib import Path
import re

from typeast import ParserContext, PreParseContext, Template, hook, parser
from typeast.builtins import parse_markdown


@hook.pre_parse("author-index", summary="Resolve named affiliations in order of first author use.")
def author_index(ctx: PreParseContext) -> Template:
    params = dict(ctx.template.params)
    units = params.get("affiliations", {})
    if not isinstance(units, dict):
        raise ValueError("affiliations must map local keys to institution names")
    index, authors = {}, []
    for author in params.get("authors", []):
        if not isinstance(author, dict) or not str(author.get("name", "")).strip():
            raise ValueError("Each author needs a name")
        keys = author.get("affiliation", [])
        keys = keys if isinstance(keys, list) else [keys]
        numbers = []
        for key in dict.fromkeys(keys):
            if key not in units or not isinstance(units[key], str) or not units[key].strip():
                raise ValueError(f"Unknown affiliation {key!r} for {author['name']}")
            numbers.append(index.setdefault(key, len(index) + 1))
        authors.append({**author, "numbers": numbers})
    if authors or units:
        params.update(authors=authors, institutions=[units[key] for key in index])
    ctx.report.update(authors=len(authors), institutions=len(index))
    return replace(ctx.template, params=params)


def cell(value, math):
    if not value:
        return []
    if math:
        # Only explicitly opted-in columns accept math. Other cells stay literal.
        return [{"t": "Math", "c": [{"t": "InlineMath"}, value]}]
    parts = re.split(r"(\s+)", value)
    return [{"t": "Space"} if item.isspace() else {"t": "Str", "c": item}
            for item in parts if item]


@parser("csv-table", summary="Read a rectangular UTF-8 CSV with a Markdown caption and optional math columns.",
        docs="articlekit::docs/csv-table.md")
def csv_table(ctx: ParserContext) -> dict:
    template = ctx.template
    params = ctx.meta
    source = Path(params.get("source", ""))
    if source.is_absolute() or source.suffix.lower() != ".csv" or ".." in source.parts:
        raise ValueError("source must be a .csv file in the template folder or a subfolder")
    parent = template.path.parent.resolve()
    path = (parent / source).resolve()
    if not path.is_relative_to(parent) or not path.is_file():
        raise ValueError(f"Missing local CSV: {source}")
    ctx.resources.add(source, field="source")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = [row for row in csv.reader(stream, strict=True) if row]
    if len(rows) < 2:
        raise ValueError(f"{source}: expected a header and at least one data row")
    count = len(rows[0])
    for number, row in enumerate(rows[1:], 2):
        if len(row) != count:
            raise ValueError(f"{source}: row {number} has {len(row)} cells, expected {count}")
    columns = params.get("math-columns", [])
    if not isinstance(columns, list) or any(type(k) is not int or not 1 <= k <= count for k in columns):
        raise ValueError(f"{source}: math-columns must be a list of column numbers in 1..{count}")
    anchor = params.get("anchor", "")
    if anchor and not re.fullmatch(r"tab_[a-zA-Z0-9_]+", anchor):
        raise ValueError("A table anchor must use tab_ followed by letters, digits or underscores")
    # Use the installed Pandoc reader for its current Table schema. Never interpolate
    # CSV values into Markdown: pipes, quoted commas and bracketed text are data.
    heading = "| " + " | ".join(["x"] * count) + " |"
    rule = "| " + " | ".join([":---:"] * count) + " |"
    caption = template.body.strip()
    text = (f": {caption}\n\n" if caption else "") + "\n".join([heading, rule, *([heading] * (len(rows)-1))])
    tree = parse_markdown(text, parent)
    if len(tree["blocks"]) != 1 or tree["blocks"][0]["t"] != "Table":
        raise ValueError("The template body should contain only a single Markdown caption")
    table = tree["blocks"][0]
    _, _, _, head, bodies, _ = table["c"]
    records = [*head[1], *bodies[0][3]]
    for r, (record, values) in enumerate(zip(records, rows, strict=True)):
        for k, (dst, value) in enumerate(zip(record[1], values, strict=True), 1):
            dst[4] = [{"t": "Plain", "c": cell(value, r > 0 and k in columns)}]
    if anchor:
        tree["blocks"] = [{"t": "Div", "c": [[anchor, [], []], [table]]}]
    ctx.report.update(rows=len(rows)-1, columns=count, math_columns=columns)
    return tree
