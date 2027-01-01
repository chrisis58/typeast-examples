"""Exercise a clean workspace with no downloaded originals, Word or Excel."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from posixpath import dirname, join, normpath
import shutil
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from docx import Document
from docx.enum.text import WD_TAB_ALIGNMENT, WD_TAB_LEADER
from openpyxl import load_workbook
import yaml
from typeast import DiagnosticError
from typeast.workspace import ParsedDocument, parse, render_bytes

from reportkit.chart import CHART, REL
from reportkit.issue import INDICATORS, PANELS, POPULATIONS, change, months, trend

ROOT = Path(__file__).resolve().parents[1]


def charts(data):
    """Follow actual OPC relationships. A cache without a working sheet is not enough."""
    def target(name, node):
        folder, file = name.rsplit("/", 1)
        links = ET.fromstring(doc.read(f"{folder}/_rels/{file}.rels"))
        rid = node.attrib[f"{{{REL}}}id"]
        link, = [link for link in links if link.attrib["Id"] == rid]
        if link.get("TargetMode") == "External":
            raise AssertionError("A chart points outside the package")
        return normpath(join(dirname(name), link.attrib["Target"]))

    with ZipFile(BytesIO(data)) as doc:
        c = f"{{{CHART}}}"
        for chart in ET.fromstring(doc.read("word/document.xml")).iter(c+"chart"):
            path = target("word/document.xml", chart)
            xml = ET.fromstring(doc.read(path))
            sheet = target(path, xml.find(c+"externalData"))
            book = load_workbook(BytesIO(doc.read(sheet)), read_only=True)
            try:
                points = list(book["Series"].iter_rows(min_row=2, max_row=14, values_only=True))
            finally:
                book.close()
            labels = [v.text for v in xml.findall(f".//{c}strCache/{c}pt/{c}v")]
            values = [float(v.text) for v in xml.findall(f".//{c}numCache/{c}pt/{c}v")]
            yield points, list(zip(labels, values, strict=True)), [v.text for v in xml.iter(c+"f")]


def structure(data):
    doc = Document(BytesIO(data))
    return [p.text for p in doc.paragraphs], [
        [[cell.text for cell in row.cells] for row in table.rows] for table in doc.tables
    ], list(charts(data))


def workspace(test):
    tmp = TemporaryDirectory()
    test.addCleanup(tmp.cleanup)
    root = Path(tmp.name)
    shutil.copyfile(ROOT / "pyproject.toml", root / "pyproject.toml")
    shutil.copytree(ROOT / "manuscript", root / "manuscript")
    return root


class ReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        root = Path(temp.name)
        cls.config = root / "pyproject.toml"
        shutil.copyfile(ROOT / "pyproject.toml", cls.config)
        shutil.copytree(ROOT / "manuscript", root / "manuscript")
        cls.documents = {}
        for profile, month in (("may", "05"), (None, "06")):
            parsed = parse(root / "manuscript/main.md", config=cls.config, profile=profile)
            path = root / f"manuscript/data/2025-{month}.yml"
            cls.documents[month] = parsed.to_json(), path, render_bytes(parsed)

    def test_source_dependencies_and_fresh_render_from_snapshot(self):
        for month, (snapshot, path, data) in self.documents.items():
            with self.subTest(month=month):
                resources = json.loads(snapshot)["typeast"]["resources"]
                name = f"manuscript/data/{path.name}"
                self.assertEqual(set(resources), {name})
                self.assertEqual(resources[name]["sha256"], sha256(path.read_bytes()).hexdigest())
                self.assertEqual(json.loads(snapshot)["pandoc"]["blocks"][0]["t"], "Div")
                restored = ParsedDocument.from_json(snapshot, config=self.config)
                self.assertEqual(structure(data), structure(render_bytes(restored)))

    def test_two_vintages_and_no_carry_over(self):
        may, june = [structure(self.documents[key][2]) for key in ("05", "06")]
        self.assertEqual(may[1][0][2][-1], "$387.74")
        self.assertEqual(june[1][0][2][-2], "$387.53")
        self.assertEqual(may[2][0][0][-1][1], 0.3)
        self.assertEqual(june[2][0][0][-2][1], 0.4)
        self.assertIn("increased 0.3 percent from April to May", " ".join(may[0]))
        self.assertIn("were unchanged from May to June", " ".join(june[0]))

    def test_editable_chart_data_and_all_table_values(self):
        for month, (_, path, docx) in self.documents.items():
            issue = yaml.safe_load(path.read_bytes())
            _, tables, plots = structure(docx)
            self.assertEqual((len(tables), len(plots)), (2, 2))
            for name, table, plot in zip(POPULATIONS, tables, plots, strict=True):
                with self.subTest(month=month, series=name):
                    sheet, cache, ranges = plot
                    self.assertEqual(cache, sheet)
                    self.assertEqual(ranges, ["Series!$A$2:$A$14", "Series!$B$2:$B$14"])
                    self.assertEqual([v for _, v in sheet], issue[name]["monthly"]["real_hourly"])
                    self.assertEqual(len(set(k for k, _ in sheet)), 13)
                    self.assertEqual(len(table), 21)
                    self.assertEqual([x.endswith("p") for x in table[0][1:]], [False, False, True, True])
                    for start, panel in zip((1, 8, 15), PANELS, strict=True):
                        for i, key in enumerate(INDICATORS):
                            values = issue[name][panel][key]
                            cells = table[start + i][1:]
                            self.assertEqual([float(x.strip("$").replace(",", "")) for x in cells],
                                             values[:1] + values[-3:])
                            self.assertTrue(all("\n" not in c for c in cells))

    def test_layout_and_editable_text(self):
        for _, _, data in self.documents.values():
            doc = Document(BytesIO(data))
            self.assertEqual(len(doc.sections), 6)
            self.assertEqual(len(doc.inline_shapes), 2)
            self.assertTrue(all(s.page_width.pt == 612 and s.page_height.pt == 792 for s in doc.sections))
            self.assertTrue(doc.sections[-1]._sectPr.xpath('w:cols[@w:num="2"]'))
            self.assertEqual(len(doc.element.xpath('.//w:br[@w:type="column"]')), 1)
            self.assertEqual(len(doc.element.xpath('.//w:tblHeader')), 2)
            self.assertIn("INDEPENDENT REPRINT", doc.paragraphs[1].text)
            self.assertIn("Technical Note", [p.text for p in doc.paragraphs])

    def test_nameplate_title_and_numeric_tabs_use_named_styles(self):
        for _, _, data in self.documents.values():
            doc = Document(BytesIO(data))
            title = doc.paragraphs[0].runs[0]
            self.assertEqual(title.style.name, "Nameplate Title")
            self.assertEqual(title.style.element.xpath("w:rPr/w:spacing/@w:val"), ["212"])
            self.assertFalse(title._r.xpath("w:rPr/w:spacing"))
            self.assertTrue(doc.styles["Heading 1"].font.small_caps)
            for table in doc.tables:
                label, value = (cell.paragraphs[0] for cell in table.rows[1].cells[:2])
                self.assertEqual((label.style.name, value.style.name), ("Statistical Label", "Statistical Value"))
                dots, = label.style.paragraph_format.tab_stops
                decimal, = value.style.paragraph_format.tab_stops
                self.assertEqual(dots.position.pt, table.columns[0].width.pt - 5)
                self.assertEqual((dots.alignment, dots.leader), (WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS))
                self.assertEqual((decimal.position.pt, decimal.alignment), (34, WD_TAB_ALIGNMENT.DECIMAL))
                self.assertTrue(label.text.endswith("\t"))
                self.assertNotIn("\t", value.text)

    def test_invalid_series_fails_at_parse(self):
        root = workspace(self)
        path = root / "manuscript/data/2025-06.yml"
        issue = yaml.safe_load(path.read_bytes())
        issue["production"]["monthly"]["real_hourly"].pop()
        path.write_text(yaml.safe_dump(issue), encoding="utf-8")
        with self.assertRaises(DiagnosticError) as error:
            parse(root / "manuscript/main.md", config=root / "pyproject.toml")
        self.assertEqual(error.exception.code, "report_series")
        self.assertEqual(Path(error.exception.path), path)
        self.assertEqual(error.exception.field, "production.monthly.real_hourly")

    def test_change_a_single_observation(self):
        root = workspace(self)
        path = root / "manuscript/data/2025-06.yml"
        issue = yaml.safe_load(path.read_bytes())
        issue["all"]["monthly"]["real_hourly"][-1] = 0.8
        path.write_text(yaml.safe_dump(issue), encoding="utf-8")
        data = render_bytes(root / "manuscript/main.md", config=root / "pyproject.toml")
        story, tables, plots = structure(data)
        self.assertIn("increased 0.8 percent from May to June", " ".join(story))
        self.assertEqual(tables[0][8][-1], "0.8")
        self.assertEqual(plots[0][0][-1][1], 0.8)

    def test_year_boundary_and_flat_series(self):
        dates = months("2025-01")
        self.assertEqual((str(dates[0]), str(dates[-3]), str(dates[-1])),
                         ("2024-01-01", "2024-12-01", "2025-02-01"))
        self.assertEqual(trend(0), "were unchanged")
        self.assertEqual(change(0), "no change")
        self.assertEqual(change(-0.1), "a decrease of 0.1 percent")


if __name__ == "__main__":
    unittest.main()
