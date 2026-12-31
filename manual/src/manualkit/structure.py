"""Conventions of a single-file manual, independent of its product and copy."""
from typeast import TransformContext, renderer


@renderer.transform(":root", name="chapters",
                    summary="Interpret chapter dividers and pair images with standalone bold captions.")
def chapters(ctx: TransformContext) -> None:
    blocks = ctx.node["blocks"]
    for token in ctx.select("Str"):
        token["c"] = token["c"].replace("’", "'")
    # Bare web addresses in instructions use the accent colour. Preserve punctuation.
    for paragraph in ctx.select("OrderedList Plain"):
        inlines = paragraph["c"]
        for index in reversed(range(len(inlines))):
            token = inlines[index]
            if token["t"] != "Str" or not token["c"].startswith(("http://", "https://")):
                continue
            url = token["c"].rstrip(".,;")
            suffix = token["c"][len(url):]
            attr = ["", [], [["custom-style", "Web Address"]]]
            inlines[index] = {"t": "Span", "c": [attr, [{"t": "Str", "c": url}]]}
            if suffix:
                inlines.insert(index + 1, {"t": "Str", "c": suffix})
    result = []
    for block in blocks:
        if block["t"] == "Header" and block["c"][0] == 1:
            if result and result[-1]["t"] == "HorizontalRule":
                result[-1] = {"t": "RawBlock", "c": ["openxml",
                              '<w:p><w:r><w:br w:type="page"/></w:r></w:p>']}
        if block["t"] == "Para" and result and result[-1]["t"] == "Figure":
            inlines = block["c"]
            if len(inlines) == 1 and inlines[0]["t"] == "Strong":
                # Keep the original short alt on Image. Only the visible legend changes.
                caption = {"t": "Plain", "c": inlines[0]["c"]}
                result[-1]["c"][1] = [None, [caption]]
                continue
        if block["t"] == "CodeBlock":
            # The print edition uses monochrome code.
            block["c"][0][1].clear()
        result.append(block)
    blocks[:] = result


@renderer.transform("Quoted", name="straight-quotes",
                    summary="Use straight quotation marks for literal interface labels.")
def straight_quotes(ctx: TransformContext):
    kind, contents = ctx.node["c"]
    mark = '"' if kind["t"] == "DoubleQuote" else "'"
    return [{"t": "Str", "c": mark}, *contents, {"t": "Str", "c": mark}]
