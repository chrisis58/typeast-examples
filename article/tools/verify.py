"""Acceptance checks for the two fixtures. No sample expectations live in the plugin."""
import csv
from hashlib import sha256
from importlib.metadata import version
import json
from math import comb
from pathlib import Path
import re
from zipfile import ZipFile

from docx import Document
from docx.oxml.ns import qn
from lxml import etree

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "manuscript"


def check(condition, note):
    if not condition:
        raise ValueError(note)


def release(folder, stem):
    path = ROOT / "output" / folder / (stem + ".docx")
    report = json.loads(path.with_suffix(".build.json").read_text(encoding="utf-8"))
    manifest = path.with_suffix(".pipeline.md").read_text(encoding="utf-8")
    digest = sha256(path.read_bytes()).hexdigest()
    check(digest == report["output_sha256"] and digest in manifest, "Stale published file or manifest")
    check(str(ROOT) not in manifest and ROOT.as_posix() not in manifest, "Local path in manifest")
    check(report["status"] == "completed" and report["typeast_version"] == version("typeast"),
          "Rebuild both outputs with the installed Typeast")
    check({next(iter(e)) for e in report["parsers"]} == {"csv-table", "composable-markdown"}, "Missing parser")
    check(report["schema_version"] == 2, "Unexpected build report schema")
    check([next(iter(item)) for item in report["hooks"]["post-parse"]] == ["cross-references", "article-resources"],
          "Missing reference or resource checks")
    renderer = report["renderer"]
    by_stage = {stage: [call["identifier"] for call in renderer[stage]] for stage in ("transform", "write")}
    by_stage["layout"] = [next(iter(call)) for call in renderer["layout"]]
    check(by_stage["transform"].count("transform::article") == 1, "Expected one article byline")
    check(by_stage["transform"].count("transform::data-table") == 1, "Expected one CSV table")
    check(by_stage["layout"] == ["layout::article-page"], "Expected one article layout")
    for stage, identifiers in by_stage.items():
        logged = re.findall(rf"^\| {stage} \| `([^`]+)`", manifest, re.M)
        check(logged == identifiers, f"Missing or reordered {stage} calls")
    check(report["hooks"]["post-publish"][-1]["build-notes"]["report"]["verified"], "Missing digest check")
    if report["build_profile"] == "pdf":
        check(report["hooks"]["post-publish"][0]["export-pdf"]["status"] == "completed", "Export failed")
        check(path.with_suffix(".pdf").read_bytes().startswith(b"%PDF"), "No PDF")
    doc = Document(path)
    check(len(doc.sections) == 1, "Title, body and references must share a single Word section")
    tables = [t for t in doc.tables if not t._tbl.xpath("./w:tblPr/w:tblpPr")]
    check(by_stage["write"].count("write::article-table") == len(tables), "Expected one write per body table")
    for table in tables:
        check(table._tbl.xpath("./w:tblPr/w:tblBorders/w:top/@w:val") == ["single"] and
              table._tbl.xpath("./w:tblPr/w:tblBorders/w:bottom/@w:val") == ["single"], "Table borders")
        header = table.rows[0]._tr
        check(header.xpath("./w:trPr/w:tblHeader") and
              len(header.xpath("./w:tc/w:tcPr/w:tcBorders/w:bottom")) == len(table.columns), "Header rule")
    xml = doc._element
    anchors = xml.xpath("//w:hyperlink/@w:anchor")
    marks = set(xml.xpath("//w:bookmarkStart/@w:name"))
    check(not set(anchors)-marks, f"Broken references in {folder}")
    for link in xml.xpath("//w:hyperlink[@w:anchor]"):
        if link.get(qn("w:anchor")).startswith(("fig_", "tab_", "eq_")):
            text = "".join(link.xpath(".//w:t/text()"))
            check("\xa0" in text, "Number can wrap: " + text)
    with ZipFile(path) as z:
        if folder == "paper":
            props = etree.fromstring(z.read("docProps/custom.xml"))
            paths = {p.get("name"): p[0].text for p in props if p.get("name") in {"bibliography", "csl"}}
            check(paths == {"bibliography": "paper.bib", "csl": "../apa.csl"}, "Citation paths must stay relative")
        check(len([x for x in z.namelist() if x.endswith(".odttf")]) == 6, "Embedded fonts")
        media = {z.read(x) for x in z.namelist() if x.startswith("word/media/")}
    return doc, anchors, media


def paper():
    doc, anchors, media = release("paper", "MocoExtendProblem")
    original = (ROOT / "reference/paper.md").read_bytes()
    check(sha256(original).hexdigest() == "3178132a46fa2915aeec7f61928df799724fad305f31227f9b9bbe3755612d3e",
          "The archived source changed")
    text = original.decode("utf-8-sig").replace("\r", "")
    paragraphs = doc.paragraphs
    titles = [p.text for p in paragraphs if p.style.name.startswith("Heading ")]
    check(titles == re.findall(r"^#{1,2} (.+)$", text, re.M), "Section order")
    original_code = re.search(r"```MATLAB\n(.*?)\n```", text, re.S)[1]
    check([p.text for p in paragraphs if p.style.name == "Source Code"] == [original_code], "Code and comments")
    expr = [re.sub(r"[_{} ^]", "", s) for s in re.findall(r"^J_.*$", text, re.M)]
    math = ["".join(e.itertext()) for e in doc._element.xpath("//m:oMath")]
    check([m for m in math if "=" in m] == expr and len(expr) == 3, "Formula terms")
    positions = [p.text.strip() for p in paragraphs if p.style.name == "Numbered Equation"]
    check(positions == ["(1)", "(2)", "(3)"], "Equation labels")
    table, = [t for t in doc.tables if not t._tbl.xpath("./w:tblPr/w:tblpPr")]
    cells = [[c.text.strip() for c in row.cells[1:]] for row in table.rows[1:]]
    original_rows = [re.findall(r"\d+\.\d{6}", line) for line in text.splitlines() if line.startswith("|  $J_")]
    with (SRC / "paper/tables/costs.csv").open(encoding="utf-8", newline="") as stream:
        data = list(csv.reader(stream))[1:]
    check(len(cells) == 3 and cells == original_rows == [row[1:] for row in data], "Table values")
    check([re.sub(r"[_{} ]", "", row[0]) for row in data] == math[-3:], "Row labels")
    for image in (SRC / "paper/figures").glob("*.png"):
        check(image.read_bytes() in media, image.name)
    check(len([p for p in paragraphs if p.style.name == "Image Caption"]) == 2, "Figure captions")
    drawings = [drawing for p in paragraphs if p.style.name == "Captioned Figure"
                for drawing in p._p.xpath(".//wp:inline")]
    check(len(drawings) == 2 and all(d.docPr.get("descr") and
          d.xpath(".//pic:cNvPr/@descr") == [d.docPr.get("descr")] for d in drawings), "Figure descriptions")
    keys = set(re.findall(r"@([a-zA-Z]+\d{4})", text))
    check({s[4:] for s in anchors if s.startswith("ref-")} == keys and len(keys) == 11, "Citations")
    check(len(anchors) == 20 and anchors.count("fig_files") == 2, "Cross-file links")
    check(len([p for p in paragraphs if p.style.name == "Bibliography"]) == 11, "Reference count")
    marks = {b.get(qn("w:name")): b.get(qn("w:id")) for b in doc._element.xpath("//w:bookmarkStart")}
    ends = doc._element.xpath("//w:bookmarkEnd/@w:id")
    check(ends.index(marks["refs"]) < ends.index(marks["references"]), "Bibliography outside heading bookmark")
    check("Transactions on" in "\n".join(p.text for p in paragraphs), "Bibliography case")
    check(len(doc._element.xpath("//a:hlinkClick")) >= 5, "Image click actions")
    print("Paper OK | 2 original figures | 3 equations | 12 matching cells | 11 references | 20 links")


def brief():
    doc, anchors, _ = release("brief", "GridPaths")
    check([len(t.columns) for t in doc.tables] == [3, 2], "Expected a CSV table and a Markdown table")
    for row in doc.tables[0].rows[1:]:
        n, steps, paths = (int(c.text) for c in row.cells)
        check(steps == 2*n and paths == comb(2*n, n), "Incorrect grid counts")
    check(anchors == ["eq_paths", "tab_paths", "tab_directions", "tab_paths"], "Brief links")
    check(not doc._element.xpath("//w:tblpPr"), "Unexpected journal sidebar")
    check(len([p for p in doc.paragraphs if p.style.name == "Numbered Equation"]) == 1, "Brief equation")
    print("Brief OK | 1 equation | 2 tables with different shapes | 4 internal links | no journal metadata")


if __name__ == "__main__":
    paper()
    brief()
