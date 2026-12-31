"""Build native Pandoc tables. Keep amounts in integer fen throughout."""
import csv
from pathlib import Path
import re

from typeast import DiagnosticError, ParserContext, parser
from typeast.builtins import parse_markdown

HELP = "tenderkit::docs/bid.md"
SCHEMAS = {
    "prices": ("id", "item", "unit", "quantity", "unit_price"),
    "matrix": ("id", "requirement", "check"),
}
DIGITS = "零壹贰叁肆伍陆柒捌玖"
LIMIT = 10**14  # yuan below one trillion, expressed in fen


def money(fen):
    return f"{fen // 100:,}.{fen % 100:02d}"


def capital(fen):
    """Use groups of four digits, suppressing leading and repeated zeros."""
    if not 0 <= fen < LIMIT:
        raise ValueError("amount is outside the supported range")
    yuan, tail = divmod(fen, 100)
    text = ""
    gap = False
    for power, suffix in ((8, "亿"), (4, "万"), (0, "")):
        group = yuan // (10**power) % 10000
        if not group:
            gap = bool(text)
            continue
        for place, unit in ((3, "仟"), (2, "佰"), (1, "拾"), (0, "")):
            digit = group // (10**place) % 10
            if digit:
                text += ("零" if gap else "") + DIGITS[digit] + unit
                gap = False
            else:
                gap = bool(text)
        text += suffix
        gap = False
    text = (text or "零") + "元"
    jiao, cents = divmod(tail, 10)
    if jiao:
        text += DIGITS[jiao] + "角"
    elif cents and yuan:
        text += "零"
    return text + (DIGITS[cents] + "分" if cents else "整")


def records(path, fields):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        if next(reader, None) != list(fields):
            raise DiagnosticError("bid_header", f"Expected {','.join(fields)}", path=path)
        seen = set()
        for row in reader:
            values = [s.strip() for s in row]
            if len(values) != len(fields) or not all(values) or any("\n" in v or "\r" in v for v in values):
                raise DiagnosticError("bid_row", "Expected one nonempty value per column",
                                      path=path, line=reader.line_num)
            key = values[0]
            if key in seen or not re.fullmatch(r"[A-Z][A-Z0-9_-]*", key):
                raise DiagnosticError("bid_id", f"Invalid or duplicate ID {key!r}",
                                      path=path, field="id", line=reader.line_num)
            seen.add(key)
            yield reader.line_num, values
        if not seen:
            raise DiagnosticError("bid_empty", "At least one record is required", path=path)


def quote(path, rows):
    total = 0
    lines = []
    for line, (key, item, unit, qty, rate) in rows:
        if not re.fullmatch(r"[1-9][0-9]{0,8}", qty):
            raise DiagnosticError("bid_quantity", "Expected a positive integer", path=path,
                                  field="quantity", line=line)
        if not re.fullmatch(r"(?:0|[1-9][0-9]{0,11})(?:\.[0-9]{1,2})?", rate):
            raise DiagnosticError("bid_price", "Use a nonnegative CNY price with at most two decimals",
                                  path=path, field="unit_price", line=line)
        whole, _, fraction = rate.partition(".")
        cents = int(whole) * 100 + int(fraction.ljust(2, "0"))
        subtotal = cents * int(qty)
        total += subtotal
        if total >= LIMIT:
            raise DiagnosticError("bid_limit", "Total must be below one trillion yuan", path=path, line=line)
        lines.append([key, item, unit, qty, money(cents), money(subtotal)])
    lines.append(["", "含税合计", "", "", "", money(total)])
    return total, lines


def inline(value):
    if isinstance(value, dict):  # An internal link created by the index or response hook.
        return value
    return {"t": "Str", "c": value}


def table(kind, titles, rows, **attributes):
    """Build the simple one-header, one-body subset of the Pandoc Table schema."""
    def attr():
        return ["", [], []]

    def row(values):
        cells = [[attr(), {"t": "AlignDefault"}, 1, 1,
                  [{"t": "Plain", "c": [inline(v)]}] if v else []] for v in values]
        return [attr(), cells]

    spec = [[{"t": "AlignDefault"}, {"t": "ColWidthDefault"}] for _ in titles]
    return {"t": "Table", "c": [
        ["", [kind], [[k, str(v)] for k, v in attributes.items()]], [None, []], spec,
        [attr(), [row(titles)]], [[attr(), 0, [], [row(values) for values in rows]]], [attr(), []],
    ]}


@parser("bid-data", docs=HELP, summary="Read a local quotation or requirements register as a Word-ready table.")
def bid_data(ctx: ParserContext) -> dict:
    kind = ctx.meta.get("dataset")
    source = Path(ctx.meta.get("source", ""))
    parent = ctx.template.path.parent.resolve()
    path = (parent / source).resolve()
    if (source.is_absolute() or source.suffix.lower() != ".csv"
            or not path.is_relative_to(parent) or not path.is_file()):
        raise DiagnosticError("bid_source", "Expected a local CSV beside the template or below it",
                              path=ctx.template.path, field="source")
    if kind not in SCHEMAS or ctx.template.body.strip():
        raise ValueError("Use dataset: prices or matrix in a metadata-only template")
    ctx.resources.add(source, field="source")
    try:
        rows = list(records(path, SCHEMAS[kind]))
    except (UnicodeError, csv.Error) as err:
        raise DiagnosticError("bid_csv", str(err), path=path) from err
    if kind == "prices":
        total, detail = quote(path, rows)
        block = table(kind, ["编号", "交付项", "单位", "数量", "单价 / 元", "小计 / 元"], detail, fen=total)
    else:
        block = table(kind, ["编号", "采购要求", "核对方式", "判定", "方案响应", "详见"],
                      [[*values, "", "", ""] for _, values in rows])
    ctx.report.update(dataset=kind, records=len(rows))
    tree = parse_markdown("", parent)
    tree["blocks"] = [block]
    return tree
