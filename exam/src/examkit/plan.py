"""Select the pupil edition or prepare a separate, teacher-only key at PARSE."""
from pathlib import Path
import re

import yaml

from typeast import DiagnosticError, PostParseContext, hook, toolkit


def key(path: Path, ids: list[str]) -> dict[str, str]:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or set(data) != set(ids):
            raise ValueError("Expected one answer for every question ID")
        for name, value in data.items():
            if not isinstance(value, str) or not re.fullmatch(r"[\d,]+(?:\.\d+)?|(?:\d+ )?\d+/[1-9]\d*", value):
                raise ValueError(f"Check the answer for {name}")
    except (OSError, TypeError, ValueError, yaml.YAMLError) as exc:
        raise DiagnosticError("exam_key", str(exc), path=path, field="answers") from exc
    return data


def solution(text):
    if "/" not in text:
        return [{"t": "Str", "c": text}]
    integer, _, fraction = text.rpartition(" ")
    a, b = fraction.split("/")
    prefix = [{"t": "Str", "c": integer}] if integer else []
    return prefix + [{"t": "Math", "c": [{"t": "InlineMath"}, rf"\frac{{{a}}}{{{b}}}"]}]


@hook.post_parse("paper", summary="Select the edition and validate questions, marks and page breaks.")
def paper(ctx: PostParseContext) -> None:
    edition = ctx.meta.inject("edition", default="standard")
    entry = ctx.view.select(":root")[0].path
    if edition not in ("standard", "large", "answers"):
        raise DiagnosticError("exam_edition", "Choose standard, large or answers", field="edition", path=entry)
    items = ctx.view.select("Div.question")
    ids = []
    total = 0
    for number, hit in enumerate(items, 1):
        (name, classes, _), blocks = hit.node["c"]
        if name != f"q{number}" or len(blocks) != 1 or blocks[0]["t"] != "Para":
            raise DiagnosticError("exam_item", f"Expected a single paragraph for q{number}", field=name, path=hit.path)
        ids.append(name)
        text = toolkit.plain(blocks[0]["c"])
        method = "method" in classes
        if method and not re.fullmatch(r"\d{3,4} [×÷] \d\d", text):
            raise DiagnosticError("exam_method", "Check the written operation", field=name, path=hit.path)
        if not method and (text.count("=") != 1 or text.count("□") + int(text.endswith("=")) != 1):
            raise DiagnosticError("exam_gap", "Expected one answer space", field=name, path=hit.path)
        total += 2 if method else 1
    if (len(ids), total) != (36, 40):
        raise DiagnosticError("exam_total", "Expected 36 questions worth 40 marks", path=entry, field="questions")

    ends = ctx.meta.param("page-ends")
    limit = 18 if edition == "answers" else 3
    if (not isinstance(ends, list) or not ends or not all(type(n) is int for n in ends)
            or ends[-1] != len(items) or any(not 1 <= b - a <= limit for a, b in zip([0] + ends, ends))):
        raise DiagnosticError("exam_pagination", "Check the last question on each page", field="page-ends", path=entry)
    if edition == "answers" and ends != [18, 36]:
        raise DiagnosticError("exam_pagination", "The key uses two 18-row tables", field="page-ends", path=entry)
    for i, hit in enumerate(items):
        classes = hit.node["c"][0][1]
        if "method" in classes and edition == "large" and (i not in ends or i+1 not in ends):
            raise DiagnosticError("exam_pagination", f"Reserve a full page for q{i+1}", path=entry, field="page-ends")
        if not i or i in ends:
            classes.append("page-start")

    def include(node):
        if node["t"] != "Div":
            return True
        classes = set(node["c"][0][1])
        if edition == "answers":
            return not classes.intersection({"cover", "standard", "large", "credits"})
        return not classes.intersection({"standard", "large"} - {edition})

    blocks = ctx.ast["blocks"]
    blocks[:] = [block for block in blocks if include(block)]
    if edition == "answers":
        ctx.resources.add("answers.yml", field="answers")
        answers = key(entry.parent / "answers.yml", ids)
        for name, hit in zip(ids, items, strict=True):
            hit.node["c"][1].append({"t": "Para", "c": solution(answers[name])})
