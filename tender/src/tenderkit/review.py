"""Bind the assembled manuscript, independent of chapter filenames and order."""
import re

from typeast import DiagnosticError, PostParseContext, hook, toolkit

from .data import HELP, capital, inline, money


def link(anchor, text):
    return {"t": "Link", "c": [["", [], []], [inline(text)], [f"#{anchor}", ""]]}


@hook.post_parse("bid-review", docs=HELP, summary="Resolve bid fields and match every requirement to its chapter.")
def review(ctx: PostParseContext) -> None:
    prices = ctx.select("Table.prices")
    matrices = ctx.select("Table.matrix")
    if len(prices) > 1 or len(matrices) > 1:
        raise ValueError("Use at most one price list and one requirements register per entry")
    fields = dict(ctx.meta.get("bid", {}))
    fields["edition"] = ctx.meta.get("edition")
    if prices:
        total = int(dict(prices[0]["c"][0][2])["fen"])
        fields.update(amount=money(total), capital=capital(total))
        ctx.report["total_fen"] = total
    for hit in ctx.view.select("Span.value"):
        attrs, content = hit.node["c"]
        key = dict(attrs[2]).get("key")
        if fields.get(key) in (None, ""):
            raise DiagnosticError("bid_field", f"No value for {key!r}", path=hit.path, field=key)
        content[:] = [inline(str(fields[key]))]

    chapters, answers, ids = [], {}, set()
    chapter = None
    numbers = [0, 0, 0]
    annex = captions = figures = 0
    for hit in ctx.view.select("Div.volume, Div.caption, Figure, Header, Span.answer"):
        node = hit.node
        if node["t"] == "Div":
            if "caption" in node["c"][0][1]:
                captions += 1
                node["c"][1][0]["c"].insert(0, inline(f"表 {numbers[0]}-{captions}　"))
            else:
                chapter = None
        elif node["t"] == "Figure":
            caption = node["c"][1][1]
            if caption and caption[0]["t"] in ("Plain", "Para"):
                figures += 1
                caption[0]["c"].insert(0, inline(f"图 {numbers[0]}-{figures}　"))
        elif node["t"] == "Header":
            level, attr, contents = node["c"]
            if level > 3:
                continue
            if level == 1:
                captions = figures = 0
            if level > 1 and (not chapter or not numbers[level-2]):
                raise DiagnosticError("bid_heading", "Missing parent heading", path=hit.path)
            numbers[level-1] += 1
            numbers[level:] = [0] * (3 - level)
            number = ".".join(map(str, numbers[:level]))
            if level == 1 and "annex" in attr[1]:
                annex += 1
                number = f"附录 {chr(64 + annex)}"
            contents.insert(0, inline(number + "　"))
            if level == 3:
                continue
            anchor = attr[0]
            if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,39}", anchor) or anchor in ids:
                raise DiagnosticError("bid_heading", "Use a unique Word bookmark ID on each indexed heading",
                                      path=hit.path)
            ids.add(anchor)
            chapter = (anchor, number)
            chapters.append({"t": "Para", "c": [link(anchor, toolkit.plain(contents))]})
        else:
            attr, contents = node["c"]
            options = dict(attr[2])
            key = options.get("req")
            status = options.get("status", "满足")
            answer = toolkit.plain(contents).strip()
            if not key or key in answers or not chapter or not answer or status not in ("满足", "优于", "偏离"):
                raise DiagnosticError("bid_answer", f"Invalid or duplicate response for {key!r}",
                                      field="req", path=hit.path)
            answers[key] = (status, answer, chapter, hit.path)
    for index in ctx.select("Div.contents"):
        index["c"][1].extend(chapters)
    pending = set(answers)
    for matrix in matrices:
        rows = matrix["c"][4][0][3]
        missing = []
        for _, cells in rows:
            key = toolkit.plain(cells[0][-1])
            if key not in answers:
                missing.append(key)
                continue
            pending.remove(key)
            status, answer, (anchor, number), _ = answers[key]
            for cell, value in zip(cells[3:], (status, answer, link(anchor, number)), strict=True):
                cell[-1] = [{"t": "Plain", "c": [inline(value)]}]
        if missing:
            raise DiagnosticError("bid_missing", "Missing responses: " + ", ".join(missing), field="req")
    if pending:
        key = sorted(pending)[0]
        raise DiagnosticError("bid_unknown", f"No requirement for {key}", field="req", path=answers[key][3])
    ctx.report.update(chapters=len(chapters), responses=len(answers))
