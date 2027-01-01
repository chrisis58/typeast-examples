"""Build from a clean copy. The tests need neither the released PDFs nor Office."""
from fractions import Fraction
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from docx import Document
from docx.oxml.ns import qn
import yaml

from typeast import DiagnosticError
from typeast.workspace import ParsedDocument, parse, render_bytes


ROOT = Path(__file__).resolve().parents[1]
METHODS = {20, 25, 30, 36}


def copy_workspace(path, *, answers=True):
    root = Path(path)
    shutil.copyfile(ROOT / "pyproject.toml", root / "pyproject.toml")
    shutil.copytree(ROOT / "manuscript", root / "manuscript",
                    ignore=None if answers else shutil.ignore_patterns("answers.yml"))
    return root / "manuscript/main.md"


def read_math(p):
    """Read the displayed result, including fractions omitted by Paragraph.text."""
    text = ""
    for node in p._p:
        if node.tag == qn("w:r"):
            if node.xpath("./w:rPr/w:vertAlign/@w:val") == ["superscript"]:
                text += "^"
            text += node.text or ""
        elif node.tag == qn("m:oMath"):
            numerator, denominator = [v.text for v in node.iter(qn("m:t"))]
            if text and text[-1].isdigit():
                text += " "
            text += numerator + "/" + denominator
    return text.replace("\u200b", "").strip()


def calculate(expression):
    """Independent exact arithmetic for the operators used on the printed paper."""
    expression = expression.replace(",", "").strip()
    for op in (" + ", " − ", " × ", " ÷ ", "% of ", "^"):
        left, sep, right = expression.rpartition(op)
        if sep:
            a, b = calculate(left), calculate(right)
            if op == " + ":
                return a + b
            if op == " − ":
                return a - b
            if op == " × ":
                return a * b
            if op == " ÷ ":
                return a / b
            if op == "% of ":
                return a * b / 100
            return a ** int(b)
    return sum(map(Fraction, expression.split()))


def signature(data):
    doc = Document(BytesIO(data))
    return tuple(doc._element.xpath(path) for path in (
        ".//w:t/text()", ".//m:t/text()", ".//w:tblCaption/@w:val",
        ".//w:trHeight/@w:val", ".//w:pgMar/@w:left",
    )) + ([p.paragraph_format.page_break_before for p in doc.paragraphs],)


class PaperTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.entry = copy_workspace(tmp.name)
        cls.config = Path(tmp.name) / "pyproject.toml"
        cls.cases = {}
        for edition in ("answers", None, "large"):
            paper = parse(cls.entry, profile=edition, config=cls.config)
            snapshot = paper.to_json()
            data = render_bytes(paper)
            cls.cases[edition or "standard"] = snapshot, data

    def sandbox(self, **options):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        return copy_workspace(tmp.name, **options)

    def test_teacher_key_matches_the_36_printed_expressions_exactly(self):
        doc = Document(BytesIO(self.cases["answers"][1]))
        self.assertEqual([len(t.rows) for t in doc.tables], [19, 19])
        values = yaml.safe_load(self.entry.with_name("answers.yml").read_bytes())
        total = 0
        rows = (r for table in doc.tables for r in table.rows[1:])
        for i, row in enumerate(rows, 1):
            with self.subTest(item=i):
                number, prompt, answer, score = [read_math(cell.paragraphs[0]) for cell in row.cells]
                self.assertEqual(str(i), number)
                self.assertEqual(values[f"q{i}"], answer)
                self.assertEqual(int(score), 2 if i in METHODS else 1)
                total += int(score)
                if "□" in prompt:
                    left, right = prompt.replace("□", answer).split("=")
                    self.assertEqual(calculate(left), calculate(right))
                else:
                    self.assertEqual(calculate(prompt.rstrip("=")), calculate(answer))
        self.assertEqual(total, 40)

    def test_only_teacher_profile_registers_or_reads_answers(self):
        entry = self.sandbox(answers=False)
        for edition in (None, "large"):
            with self.subTest(edition=edition):
                copy = parse(entry, profile=edition)
                current = self.cases[edition or "standard"]
                self.assertEqual(signature(render_bytes(copy)), signature(current[1]))
                for key in (copy.to_json(), current[0]):
                    self.assertNotIn("answers.yml", key)
                    self.assertNotIn("88,368", key)
                with ZipFile(BytesIO(current[1])) as package:
                    for part in package.namelist():
                        self.assertNotIn(b"88,368", package.read(part))
        snapshot = json.loads(self.cases["answers"][0])
        resources = snapshot["typeast"]["resources"]
        self.assertEqual(set(resources), {"manuscript/answers.yml"})
        self.assertEqual(resources["manuscript/answers.yml"]["sha256"],
                         sha256(self.entry.with_name("answers.yml").read_bytes()).hexdigest())

    def test_snapshot_round_trip_preserves_word_content_and_pagination(self):
        for edition, (snapshot, data) in self.cases.items():
            with self.subTest(edition=edition):
                restored = ParsedDocument.from_json(snapshot, config=self.config)
                self.assertEqual(signature(data), signature(render_bytes(restored)))

    def test_profiles_keep_the_binding_edge_and_footer_geometry(self):
        for edition, margins, footer in (
            ("standard", (55.7, 49, 47.2, 28.35), 25),
            ("large", (27, 27, 56.7, 28.35), 16),
            ("answers", (38, 40, 43, 43), 25),
        ):
            with self.subTest(edition=edition):
                doc = Document(BytesIO(self.cases[edition][1]))
                s, = doc.sections
                self.assertEqual((s.top_margin.pt, s.bottom_margin.pt, s.left_margin.pt, s.right_margin.pt),
                                 margins)
                self.assertEqual((s.header_distance.pt, s.footer_distance.pt), (12, footer))
                mirror = doc.settings.element.xpath("w:mirrorMargins/@w:val")
                self.assertEqual(mirror, ["0" if edition == "answers" else "1"])

    def test_question_frames_and_live_page_fields(self):
        for edition, count in (("standard", 20), ("large", 24)):
            with self.subTest(edition=edition):
                doc = Document(BytesIO(self.cases[edition][1]))
                root = doc._element
                self.assertTrue(doc.settings.odd_and_even_pages_header_footer)
                self.assertEqual(sum(p.paragraph_format.page_break_before is True for p in doc.paragraphs),
                                 count - 1)
                self.assertEqual(len(root.xpath(".//m:f")), 15)
                self.assertEqual(len(root.xpath(".//w:vertAlign[@w:val='superscript']")), 1)
                self.assertFalse(root.xpath(".//w:drawing | .//w:pict | .//w:vanish"))
                self.assertEqual([cell.text for cell in doc.tables[0].columns[0].cells],
                                 ["First name", "Middle name", "Last name", "Date of birth", "School name", "DfE number"])
                captions = root.xpath(".//w:tblCaption/@w:val")
                self.assertEqual([int(s.split()[1]) for s in captions if s.startswith("Question ")],
                                 list(range(1, 37)))
                for footer in (doc.sections[0].footer, doc.sections[0].even_page_footer):
                    fields = [w.strip() for w in footer._element.xpath(".//w:fldSimple/@w:instr")]
                    self.assertEqual(fields, ["PAGE", "NUMPAGES"] if edition == "standard" else ["PAGE"])
                self.assertIn("Open Government Licence v3.0", "".join(root.xpath(".//w:t/text()")))

    def test_working_grids_and_method_marks(self):
        doc = Document(BytesIO(self.cases["standard"][1]))
        for i, tbl in enumerate(doc.tables[4:], 1):
            with self.subTest(number=i):
                self.assertEqual(len(tbl.columns), 23)
                self.assertEqual(len(tbl.rows), 12 if i in METHODS else 9)
                text = tbl._tbl.xpath(".//w:t/text()")
                self.assertIn("2 marks" if i in METHODS else "1 mark", text)
                self.assertEqual("method" in text, i in METHODS)
                gaps = tbl._tbl.xpath(".//w:tc[w:tcPr/w:tcBorders/w:top[@w:color='005DA8']]")
                self.assertEqual(len(gaps), 1 if i in (6, 12, 15, 16) else 2)
        large = Document(BytesIO(self.cases["large"][1]))
        self.assertEqual(len(large._element.xpath(".//w:u[@w:val='thick']")), 32)
        self.assertEqual(large._element.xpath(".//w:t/text()").count("Show your method."), 4)

    def test_invalid_sources_are_localised_before_writing(self):
        for name, old, new, profile, code in [
            ("questions.md", "#q16 ", "#duplicate ", None, "exam_item"),
            ("questions.md", "6312 × 14", "6312 + 14", None, "exam_method"),
            ("questions.md", "689 + 38 =", "689 + 38", None, "exam_gap"),
            ("defaults.yml", "15, 17, 19, 20", "15, 17, 18, 20", "large", "exam_pagination"),
            ("defaults.yml", "3, 6, 9", "3, 7, 9", None, "exam_pagination"),
            ("answers.yml", "q15:", "q99:", "answers", "exam_key"),
        ]:
            with self.subTest(code=code, name=name):
                entry = self.sandbox()
                path = entry.with_name(name)
                contents = path.read_text(encoding="utf8")
                self.assertIn(old, contents)
                path.write_text(contents.replace(old, new), encoding="utf8")
                with self.assertRaises(DiagnosticError) as problem:
                    parse(entry, profile=profile)
                self.assertEqual(problem.exception.code, code)
                self.assertEqual(Path(problem.exception.path), entry if name == "defaults.yml" else path)

    def test_a_changed_question_reaches_all_editions(self):
        entry = self.sandbox()
        path = entry.with_name("questions.md")
        path.write_text(path.read_text(encoding="utf8").replace("689 + 38", "588 + 38"), encoding="utf8")
        for profile in (None, "large", "answers"):
            data = render_bytes(parse(entry, profile=profile))
            doc = Document(BytesIO(data))
            self.assertIn("588", "".join(doc._element.xpath(".//w:t/text()")))
