"""Regression checks use the workspace in isolation. No Word or reference files."""
from collections import Counter
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree
from zipfile import ZipFile

from docx import Document
from typeast.workspace import ParsedDocument, inspect_pipeline, parse, render_bytes

from tools.compare import check_steps

ROOT = Path(__file__).resolve().parents[1]


def structure(doc):
    return (
        [(p._p.style, p.text) for p in doc.paragraphs],
        [[[c.text for c in row.cells] for row in t.rows] for t in doc.tables],
        [(i.width, i.height) for i in doc.inline_shapes],
    )


class ManualTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        root = Path(temp.name)
        cls.config = root / "pyproject.toml"
        shutil.copyfile(ROOT / "pyproject.toml", cls.config)
        shutil.copytree(ROOT / "manuscript", root / "manuscript")
        cls.source = root / "manuscript" / "main.md"
        parsed = parse(cls.source, config=cls.config)
        cls.snapshot = parsed.to_json()
        cls.data = render_bytes(parsed)
        cls.doc = Document(BytesIO(cls.data))

    def test_outline_and_page_furniture(self):
        doc = self.doc
        self.assertEqual(len(doc.paragraphs), 368)
        self.assertEqual(len(doc.sections), 1)
        section = doc.sections[0]
        self.assertEqual((section.page_width.twips, section.page_height.twips), (11906, 16838))
        self.assertEqual((section.left_margin.pt, section.top_margin.pt), (51, 57))
        self.assertEqual(section.header.paragraphs[0].text, doc.paragraphs[0].text)
        self.assertEqual(section.footer._element.xpath(".//w:instrText/text()"), ["PAGE"])
        self.assertEqual(len(doc._element.body.xpath('.//w:br[@w:type="page"]')), 11)
        counts = Counter(p._p.style for p in doc.paragraphs)
        for level, (count, size) in enumerate(((12, 17), (46, 13.5), (22, 11.5)), 1):
            self.assertEqual(counts[f"Heading{level}"], count)
            style = doc.styles[f"Heading {level}"]
            self.assertEqual(style.font.size.pt, size)
            self.assertEqual(style.element.xpath("w:rPr/w:szCs/@w:val"), [str(int(size * 2))])
        self.assertFalse(doc.styles["Normal"].paragraph_format.widow_control)

    def test_grids(self):
        self.assertEqual(len(self.doc.tables), 16)
        self.assertEqual(sum(len(row.cells) for t in self.doc.tables for row in t.rows), 236)
        blank = 0
        for t in self.doc.tables:
            self.assertEqual(sum(col.width.twips for col in t.columns), 9360)
            self.assertEqual(len(t._tbl.xpath("w:tr/w:trPr/w:tblHeader")), 1)
            self.assertTrue(t.rows[0]._tr.xpath("w:trPr/w:tblHeader"))
            if not any(c.text for c in t.rows[0].cells):
                blank += 1
                self.assertTrue(t.cell(1, 0).text)
        self.assertEqual(blank, 2)

    def test_images_are_original_and_captions_are_editable(self):
        pictures = self.doc.inline_shapes
        self.assertEqual(len(pictures), 9)
        expected = Counter(sha256(p.read_bytes()).digest()
                           for p in (self.source.parent / "assets").glob("*.png"))
        with ZipFile(BytesIO(self.data)) as archive:
            actual = Counter(sha256(archive.read(n)).digest()
                             for n in archive.namelist() if n.startswith("word/media/"))
            self.assertEqual(expected, actual)
        for shape in pictures:
            self.assertTrue(shape.width.pt == 457.5 or shape.height.pt == 540)
            self.assertLessEqual(shape.height.pt, 540)
            self.assertLessEqual(shape.width.pt, 457.5)
        ps = self.doc.paragraphs
        for i, p in enumerate(ps):
            if p._p.xpath(".//w:drawing"):
                caption = ps[i + 1]
                self.assertTrue(caption.text.startswith("Figure"))
                self.assertTrue(caption.runs[0].italic)
                self.assertIn(" — ", caption.text)
                self.assertTrue(p._p.xpath(".//wp:docPr/@descr")[0])

    def test_notices_and_instructions(self):
        body = self.doc._element.body
        self.assertEqual(len(body.xpath('w:p/w:pPr/w:shd[@w:fill="FAF6EC"]')), 3)
        self.assertEqual(len(body.xpath('w:p/w:pPr/w:shd[@w:fill="F2F4F7"]')), 1)
        self.assertEqual(len(body.xpath("w:p/w:pPr/w:pBdr/w:bottom")), 2)
        ids = Counter(body.xpath("w:p/w:pPr/w:numPr/w:numId/@w:val"))
        self.assertEqual(sorted(ids.values()), [27, 42])

    def test_print_flow(self):
        doc = Document(BytesIO(render_bytes(self.source, config=self.config, profile="print")))
        self.assertEqual(structure(doc), structure(self.doc))
        self.assertEqual(doc.sections[0].bottom_margin.pt, 55)
        for key in ("Manual Plate", "Heading 2", "Heading 3"):
            self.assertTrue(doc.styles[key].paragraph_format.keep_with_next)
        self.assertTrue(doc.styles["Normal"].paragraph_format.widow_control)
        self.assertFalse(doc.tables[0].cell(1, 0).paragraphs[0].paragraph_format.widow_control)

    def test_pdf_profiles_use_word_export(self):
        for profile in ("pdf", "print"):
            with self.subTest(profile=profile):
                plan = inspect_pipeline(self.source, config=self.config, profile=profile)
                self.assertEqual(plan["queues"]["post-publish"], ["export-pdf"])
                self.assertTrue(plan["requires_word"])

    def test_publication_settings_do_not_create_empty_word_properties(self):
        self.assertEqual(self.doc.core_properties.author, "PackBox Studio")
        with ZipFile(BytesIO(self.data)) as archive:
            if "docProps/custom.xml" in archive.namelist():
                props = ElementTree.fromstring(archive.read("docProps/custom.xml"))
                self.assertFalse({"manual", "build"} & {p.get("name") for p in props})

    def test_pdf_check_catches_restarted_steps_with_unchanged_line_count(self):
        lines = [f"{i}. Step" for i in range(1, 43)]
        check_steps(lines)
        lines[4] = "1. Step"
        with self.assertRaisesRegex(ValueError, "Expected step 5, found 1"):
            check_steps(lines)

    def test_replay(self):
        restored = ParsedDocument.from_json(self.snapshot, config=self.config)
        self.assertEqual(structure(Document(BytesIO(render_bytes(restored)))), structure(self.doc))

    def test_new_copy_does_not_depend_on_packbox_or_page_numbers(self):
        source = self.source.with_name("other.md")
        source.write_text("# Field Guide\n\n---\n\n# Setup\n\n> Check the plug.\n\n"
                          "| Version | Units |\n|---|---|\n| 2 | 9 |\n\n"
                          "![Adapter](assets/fig01-vocabulary.png)\n\n**Adapter layout**\n",
                          encoding="utf-8")
        doc = Document(BytesIO(render_bytes(source, config=self.config)))
        self.assertEqual(doc.sections[0].header.paragraphs[0].text, "Field Guide")
        self.assertEqual(len(doc._element.body.xpath('.//w:br[@w:type="page"]')), 1)
        self.assertEqual(doc.tables[0].cell(1, 1).text, "9")
        self.assertEqual(doc.paragraphs[-1].text, "Adapter layout")
        self.assertEqual(doc.inline_shapes[0]._inline.docPr.get("descr"), "Adapter")


if __name__ == "__main__":
    unittest.main()
