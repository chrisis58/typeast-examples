"""Read one vintage and materialize its prose and tables during PARSE."""
from datetime import date
from math import isfinite
from pathlib import Path
import re

import yaml

from typeast import DiagnosticError, PostParseContext, hook, toolkit

MONTHS = "January February March April May June July August September October November December".split()
DAYS = "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()
INDICATORS = {
    "real_hourly": "Real average hourly earnings",
    "real_weekly": "Real average weekly earnings",
    "cpi": "Consumer Price Index for ",
    "hourly": "Average hourly earnings",
    "hours": "Average weekly hours",
    "weekly": "Average weekly earnings",
}
POPULATIONS = {"all": "All Urban Consumers", "production": "Urban Wage Earners and Clerical Workers"}
PANELS = {"levels": "", "monthly": "OVER-THE-MONTH PERCENT CHANGE", "annual": "OVER-THE-YEAR PERCENT CHANGE"}


def read_issue(path: Path) -> dict:
    try:
        issue = yaml.safe_load(path.read_text(encoding="utf-8"))
        date.fromisoformat(issue["period"] + "-01")
        for field in ("published", "next_release"):
            date.fromisoformat(issue[field])
        if not re.fullmatch(r"\d{2}-\d{4}", issue["number"]):
            raise ValueError("Expected a USDL release number")
    except (OSError, ValueError, KeyError, TypeError, yaml.YAMLError) as exc:
        raise DiagnosticError("report_input", f"Cannot read issue: {exc}", path=path, field="report-data") from exc
    for name in POPULATIONS:
        for panel in PANELS:
            for key in INDICATORS:
                size = 13 if (panel, key) == ("monthly", "real_hourly") else 4
                try:
                    row = issue[name][panel][key]
                except (KeyError, TypeError):
                    row = None
                if (not isinstance(row, list) or len(row) != size
                        or not all(type(x) in (int, float) and isfinite(x) for x in row)):
                    raise DiagnosticError("report_series", f"Expected {size} finite numbers", path=path,
                                          field=f"{name}.{panel}.{key}")
    return issue


def months(period):
    end = date.fromisoformat(period + "-01")
    # Include the same month last year and one month beyond the printed range.
    return [date(*divmod_month(end.year * 12 + end.month - 1 + offset), 1) for offset in range(-12, 2)]


def divmod_month(serial):
    year, index = divmod(serial, 12)
    return year, index + 1


def stamp(day):
    return f"{MONTHS[day.month - 1]} {day.year}"


def trend(value):
    if not value:
        return "were unchanged"
    return f"{'increased' if value > 0 else 'decreased'} {abs(value):.1f} percent"


def change(value, adjective=False):
    if not value:
        return "no change"
    direction = "increase" if value > 0 else "decrease"
    if adjective:
        return f"a {abs(value):.1f}-percent {direction}"
    article = "an" if value > 0 else "a"
    return f"{article} {direction} of {abs(value):.1f} percent"


def fields(issue, dates):
    published = date.fromisoformat(issue["published"])
    scheduled = date.fromisoformat(issue["next_release"])

    def full(day):
        return f"{MONTHS[day.month - 1]} {day.day}, {day.year}"

    values = {
        "bulletin": "USDL- " + issue["number"],
        "released": f"{DAYS[published.weekday()]}, {full(published)}",
        "scheduled": full(scheduled), "period": stamp(dates[-2]), "next": stamp(dates[-1]),
        "month": MONTHS[dates[-2].month - 1], "previous": MONTHS[dates[-3].month - 1],
        "yearago": stamp(dates[0]), "span": stamp(dates[0]) + "–" + stamp(dates[-2]),
    }
    for name in POPULATIONS:
        monthly, annual = issue[name]["monthly"], issue[name]["annual"]
        values.update({
            name + ".hourly": trend(monthly["real_hourly"][-1]),
            name + ".nominal": change(monthly["hourly"][-1], name == "production"),
            name + ".prices": change(monthly["cpi"][-1]),
            name + ".weekly": trend(monthly["real_weekly"][-1]),
            name + ".hours": change(monthly["hours"][-1]),
            name + ".year": trend(annual["real_hourly"][-1]),
            name + ".workweek": change(annual["hours"][-1], name == "all"),
            name + ".result": change(annual["real_weekly"][-1], True),
        })
    return values


def words(text):
    return [{"t": "Space"} if word == " " else {"t": "Str", "c": word}
            for word in re.findall(r" |[^ ]+", text)]


def superscript(value):
    return {"t": "Superscript", "c": words(value)}


def table(kind, titles, rows):
    """Make a standard Pandoc table with one header, including rich inline cells."""
    def attr():
        return ["", [], []]

    def row(values):
        cells = []
        for value in values:
            content = words(value) if isinstance(value, str) else value
            cells.append([attr(), {"t": "AlignDefault"}, 1, 1, [{"t": "Plain", "c": content}] if content else []])
        return [attr(), cells]

    spec = [[{"t": "AlignDefault"}, {"t": "ColWidthDefault"}] for _ in titles]
    return {"t": "Table", "c": [
        ["", [kind], []], [None, []], spec, [attr(), [row(titles)]],
        [[attr(), 0, [], [row(values) for values in rows]]], [attr(), []],
    ]}


def number(key, panel, value):
    if panel != "levels" or key == "hours":
        return f"{value:.1f}"
    if key == "cpi":
        return f"{value:.3f}"
    return f"${value:,.2f}"


def appendix(data, dates, name, note):
    headers = [""]
    for index in (0, -3, -2, -1):
        day = dates[index]
        month = MONTHS[day.month - 1]
        short = month[:3] + "." if month not in ("May", "June", "July") else month
        headers.append(words(short) + [{"t": "LineBreak"}] + words(str(day.year))
                       + ([superscript("p")] if index in (-2, -1) else []))
    rows = []
    for panel, heading in PANELS.items():
        if heading:
            rows.append([heading, "", "", "", ""])
        for key, label in INDICATORS.items():
            if key == "cpi":
                label += POPULATIONS[name]
            content = words(label)
            if key.startswith("real_"):
                content.append(superscript(note))
            series = data[panel][key]
            rows.append([content, *(number(key, panel, series[i]) for i in (0, -3, -2, -1))])
    return table("release", headers, rows)


@hook.post_parse("earnings", summary="Bind a release and preserve its observations in ordinary Pandoc tables.")
def populate(ctx: PostParseContext) -> None:
    entry = ctx.view.select(":root")[0].path
    filename = ctx.meta.get("report-data")
    ctx.resources.add(filename, field="report-data")
    path = (entry.parent / filename).resolve()
    if path.suffix != ".yml" or not path.is_relative_to(entry.parent.resolve()):
        raise DiagnosticError("report_input", "Use an issue YAML file under the manuscript", path=entry,
                              field="report-data")
    issue = read_issue(path)
    dates = months(issue["period"])
    values = fields(issue, dates)
    for hit in ctx.view.select("Span.value, Div.trend, Div.statistics"):
        attr, contents = hit.node["c"]
        if hit.node["t"] == "Span":
            key = toolkit.plain(contents)
            if key not in values:
                raise DiagnosticError("report_field", f"Unknown value {key!r}", path=hit.path, field=key)
            contents[:] = words(values[key])
            continue
        options = dict(attr[2])
        name = options.get("series")
        if name not in POPULATIONS:
            raise DiagnosticError("report_series", f"Unknown population {name!r}", path=hit.path, field="series")
        if "trend" in attr[1]:
            values_pct = issue[name]["monthly"]["real_hourly"]
            pairs = [(d.strftime("%Y-%m"), f"{v:.1f}") for d, v in zip(dates[:-1], values_pct, strict=True)]
            contents.append(table("observations", ["Month", "Percent change"], pairs))
        else:
            contents.append(appendix(issue[name], dates[:-1], name, options["note"]))
    ctx.report.update(period=issue["period"], release=issue["number"])
