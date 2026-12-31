"""Exercise all editions without Word or a sibling Typeast checkout."""
from io import BytesIO
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

from docx import Document
from docx.enum.section import WD_ORIENT
from typeast import DiagnosticError, select, toolkit
from typeast.workspace import ParsedDocument, parse, render_bytes

from tenderkit.data import capital, LIMIT

ROOT = Path(__file__).resolve().parents[1]
ITEMS = "commercial/items.csv"
MATRIX = "matrix/requirements.csv"


def text_of(document):
    return [p.text for p in document.paragraphs], [
        [[c.text for c in r.cells] for r in t.rows] for t in document.tables
    ]


class Money(unittest.TestCase):
    def test_groups_and_fraction(self):
        for fen, expected in {
            0: "零元整", 5: "零元伍分", 101: "壹元零壹分", 1050: "壹拾元伍角整",
            1000106: "壹万零壹元零陆分", 10000000112: "壹亿零壹元壹角贰分",
            15171200: "壹拾伍万壹仟柒佰壹拾贰元整",
        }.items():
            self.assertEqual(capital(fen), expected)
        for invalid in (-1, LIMIT):
            with self.assertRaises(ValueError):
                capital(invalid)


class Workspace(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.config = self.root / "pyproject.toml"
        shutil.copyfile(ROOT / "pyproject.toml", self.config)
        self.src = self.root / "manuscript"
        shutil.copytree(ROOT / "manuscript", self.src)

    def read(self, name):
        return parse(self.src / f"{name}.md", config=self.config)

    def edit(self, path, old, new):
        original = (ROOT / "manuscript" / path).read_text(encoding="utf-8")
        self.assertIn(old, original)
        (self.src / path).write_text(original.replace(old, new, 1), encoding="utf-8")

    def reject(self, name, code):
        with self.assertRaises(DiagnosticError) as caught:
            self.read(name)
        self.assertEqual(caught.exception.code, code)
        return caught.exception

    def test_prices_flow_to_all_three_locations(self):
        self.edit(ITEMS, "1625.50", "1625.75")
        self.edit("commercial/letter.md", "投标函 {", "应标函 {")
        (self.src / MATRIX).unlink()
        tree = self.read("commercial")
        fields = [toolkit.plain(span) for span in select(tree, "Span.value")]
        self.assertEqual(fields.count("151,713.00"), 2)
        self.assertEqual(fields.count("壹拾伍万壹仟柒佰壹拾叁元整"), 2)
        doc = Document(BytesIO(render_bytes(tree)))
        self.assertEqual(len(doc.sections), 2)
        self.assertEqual(len(doc.inline_shapes), 0)
        self.assertEqual(next(p for p in doc.paragraphs if p.style.style_id == "BidEntry").hyperlinks[0].text, "1　应标函")
        prices = next(t for t in doc.tables if t.cell(0, 1).text == "交付项")
        self.assertEqual(prices.cell(8, 5).text, "6,503.00")
        self.assertEqual(prices.rows[-1].cells[0].text, "含税合计")
        self.assertEqual(prices._tbl.xpath("./w:tr[last()]/w:tc[1]/w:tcPr/w:gridSpan/@w:val"), ["5"])
        self.assertEqual(prices.rows[-1].cells[-1].text, "151,713.00")

    def test_invalid_prices(self):
        for old, new, code in [
            ("unit_price", "rate", "bid_header"), ("P02,", "P01,", "bid_id"),
            ("场,4,", "场,0,", "bid_quantity"), ("1625.50", "1625.505", "bid_price"),
            ("1625.50", "999999999999", "bid_limit"),
        ]:
            with self.subTest(code=code):
                self.edit(ITEMS, old, new)
                error = self.reject("commercial", code)
                self.assertEqual(Path(error.path).name, "items.csv")

    def test_reject_missing_fields_and_invalid_bookmarks(self):
        self.edit("commercial/letter.md", "key=amount", "key=unknown")
        self.reject("commercial", "bid_field")
        self.edit("commercial/letter.md", "#letter", "#bad-name")
        self.reject("commercial", "bid_heading")

    def test_missing_duplicate_unlisted_or_invalid_response(self):
        for replacement, code in [
            ("{.note}", "bid_missing"), ("{.answer req=R02}", "bid_answer"),
            ("{.answer req=R01 status=unknown}", "bid_answer"),
        ]:
            with self.subTest(replacement=replacement):
                self.edit("technical/scope.md", "{.answer req=R01}", replacement)
                self.reject("technical", code)
        self.edit("technical/scope.md", "{.answer req=R01}",
                  "{.answer req=R01} [额外承诺]{.answer req=R99}")
        self.reject("technical", "bid_unknown")

    def assert_diagrams(self, doc, chapters):
        titles = ["跨馆归还与预约取书时序", "故障恢复目标与分段时间预算"]
        self.assertEqual(doc._element.xpath("//wp:docPr/@descr"), titles)
        captions = [p.text for p in doc.paragraphs if p.style.style_id == "BidFigureCaption"]
        self.assertEqual(captions, [f"图 {n}-1　{title}" for n, title in zip(chapters, titles)])
        self.assertEqual(len(doc.inline_shapes), 2)
        for image in doc.inline_shapes:
            rel = image._inline.xpath(".//a:blip/@r:embed")[0]
            self.assertEqual(doc.part.related_parts[rel].content_type, "image/png")
        self.assertTrue(doc.styles["投标插图"].paragraph_format.keep_with_next)

    def test_technical_needs_no_quote(self):
        (self.src / ITEMS).unlink()
        self.edit("technical/scope.md", "req=R01", "req=R01 status=偏离")
        tree = self.read("technical")
        self.assertEqual(json.loads(tree.to_json())["typeast"]["dependencies"], ["manuscript/" + MATRIX])
        doc = Document(BytesIO(render_bytes(tree)))
        self.assertEqual(len(doc.sections), 3)
        self.assert_diagrams(doc, (1, 3))
        self.assertNotIn("151,712", doc._element.xml)
        self.assertNotIn("含税", doc._element.xml)
        self.assertEqual(doc.tables[-1].cell(1, 3).text, "偏离")
        self.assertEqual(doc.tables[-1].cell(1, 5).text, "1.1")

    def test_complete_bid_round_trip(self):
        live = self.read("main")
        snapshot = live.to_json()
        self.assertCountEqual(json.loads(snapshot)["typeast"]["dependencies"],
                              ["manuscript/" + path for path in (ITEMS, MATRIX)])
        restored = ParsedDocument.from_json(snapshot, config=self.config)
        doc = Document(BytesIO(render_bytes(live)))
        replay = Document(BytesIO(render_bytes(restored)))
        self.assertEqual(text_of(doc), text_of(replay))
        for rendered in (doc, replay):
            self.assert_diagrams(rendered, (6, 8))
        self.assertEqual(len(doc.sections), 4)
        self.assertEqual(doc.sections[-1].orientation, WD_ORIENT.LANDSCAPE)
        self.assertEqual(len(doc.tables), 24)
        self.assertFalse(doc._element.xpath("//w:tcPr/w:shd"))
        self.assertTrue(all(t.style.style_id == "BidGrid" for t in doc.tables))
        self.assertTrue(any(len(t.columns) == 9 for t in doc.tables))
        matrix = doc.tables[-1]
        self.assertEqual(len(matrix.rows), 21)
        self.assertTrue(matrix._tbl.xpath("./w:tr[1]/w:trPr/w:tblHeader"))
        entries = [p for p in doc.paragraphs if p.style.style_id in ("BidEntry", "BidSubentry")]
        self.assertEqual(len(entries), 29)
        anchors = {}
        for p in entries:
            link, = p.hyperlinks
            anchors[link.text.split("　")[0]] = link.fragment
            field, = p._p.xpath("./w:fldSimple/@w:instr")
            self.assertEqual(field.strip(), "PAGEREF " + link.fragment)
            self.assertTrue(p._p.xpath("./w:pPr/w:tabs/w:tab[@w:leader='dot']"))
        self.assertEqual(len(anchors), len(entries))
        self.assertTrue(set(anchors.values()) <= set(doc._element.xpath("//w:p/w:bookmarkStart/@w:name")))
        self.assertEqual(anchors["附录 A"], "release")
        self.assertEqual(anchors["附录 B"], "matrix")
        for i, row in enumerate(matrix.rows[1:], 1):
            cells = row.cells
            self.assertEqual(cells[0].text, f"R{i:02d}")
            self.assertEqual(cells[3].text, "满足")
            self.assertTrue(cells[4].text)
            self.assertEqual(cells[5].paragraphs[0].hyperlinks[0].fragment, anchors[cells[5].text])

    def test_named_styles_and_opening_form(self):
        from tenderkit.styles import BODY, FRONT, TABLES

        doc = Document(BytesIO(render_bytes(self.read("main"))))
        specs = [s for group in (BODY, FRONT, TABLES) for s in group.styles]
        used = set(doc._element.xpath("//w:pStyle/@w:val | //w:tblStyle/@w:val"))
        for spec in specs:
            self.assertIn(doc.styles[spec.display_name].style_id, used, spec.key)
        edges = doc.styles["投标表格"].element.xpath("./w:tblPr/w:tblBorders/*[@w:val='single']")
        self.assertEqual(len(edges), 6)
        opening = doc.tables[0]._tbl
        self.assertEqual(len(opening.xpath("./w:tr/w:trPr/w:tblHeader")), 2)
        self.assertEqual(len(opening.xpath(".//w:vMerge[@w:val='restart']")), 2)
        self.assertTrue(opening.xpath("./w:tr[1]//w:gridSpan[@w:val='2']"))
        self.assertEqual(len(doc._element.xpath("//w:pStyle[@w:val='BidSignature']")), 12)
        self.assertEqual(len(doc._element.xpath("//w:pStyle[@w:val='BidCaption']")), 19)
        self.assertEqual(doc._element.xml.count("均为虚构"), 1)
        notice, = [p for p in doc.paragraphs if p.style.style_id == "BidDisclaimer"]
        self.assertTrue(notice.style.font.bold)
        self.assertEqual(str(notice.style.font.color.rgb), "8C1D22")
        self.assertEqual(notice._p.xpath("./w:pPr/w:pBdr/w:top/@w:color"), ["8C1D22"])
        for part in doc.sections:
            self.assertNotIn("虚构", part.header._element.xml)

    def test_clause_needs_chapter(self):
        self.edit("technical/index.md", "# 总体方案与数据设计 {#design}", "")
        self.reject("technical", "bid_heading")


if __name__ == "__main__":
    unittest.main()
