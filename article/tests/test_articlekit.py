"""Exercise the installed plugin on small, independent Typeast workspaces."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
import unittest
import warnings
from zipfile import ZipFile

from docx import Document
import yaml

from typeast import BuildInput, DiagnosticError, PrePublishContext, nodes, select, toolkit
from typeast.workspace import ParsedDocument, inspect_pipeline, parse, publish, render_bytes

from articlekit.body import code_fit
from articlekit.release import check_links

ROOT = Path(__file__).resolve().parents[1]


class WorkspaceTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.src = self.root / "manuscript"
        self.src.mkdir()
        self.config = self.root / "pyproject.toml"
        copyfile(ROOT / "pyproject.toml", self.config)
        copyfile(ROOT / "manuscript/defaults.yml", self.src / "defaults.yml")
        (self.root / "fonts").mkdir()
        for path in (ROOT / "fonts").glob("*.ttf"):
            copyfile(path, self.root / "fonts" / path.name)

    def source(self, filename, body, **fields):
        path = self.src / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        header = yaml.safe_dump(fields, sort_keys=False) if fields else ""
        path.write_text(f"---\n{header}---\n\n{body}\n" if header else body, encoding="utf-8")
        return path

    def entry(self, body="Text.", **fields):
        fields.setdefault("title", "Notes")
        return self.source("index.md", body, classes=["article"], **fields)

    def draft(self, entry):
        return Document(BytesIO(render_bytes(entry, profile="draft")))


class MetadataTests(WorkspaceTest):
    def test_affiliation_order(self):
        entry = self.entry(authors=[{"name": "A", "affiliation": ["b", "a", "b"]},
                                    {"name": "B", "affiliation": "a"}],
                           affiliations={"a": "East", "b": "West"})
        data = parse(entry)["meta"]
        self.assertEqual(data["institutions"], ["West", "East"])
        self.assertEqual([a["numbers"] for a in data["authors"]], [[1, 2], [2]])

    def test_optional_orcid_and_institution(self):
        entry = self.entry(authors=[{"name": "A"}])
        self.assertEqual(parse(entry)["meta"]["authors"][0]["numbers"], [])
        doc = self.draft(entry)
        self.assertEqual(doc.core_properties.author, "A")
        self.assertEqual(doc.paragraphs[1].style.name, "Article Byline")
        self.assertNotIn("Article Affiliations", [p.style.name for p in doc.paragraphs])
        self.assertFalse(any(p.style.name == "Article Byline" for p in self.draft(self.entry()).paragraphs))

    def test_unknown_institution(self):
        entry = self.entry(authors=[{"name": "A", "affiliation": "x"}])
        with self.assertRaisesRegex(DiagnosticError, "Unknown affiliation") as failure:
            parse(entry)
        self.assertEqual(failure.exception.extension, "author-index")

    def test_heading_is_local_and_keeps_the_composition_target(self):
        self.source("part.md", "Body.", classes=["article-heading"], heading="A *section*", level=3)
        entry = self.entry("[See below](#part)\n\n[Chapter](part.md){.compose #part}\n\n"
                           "[Again](part.md){.compose #again}")
        self.assertFalse(select(parse(entry), "Header"))
        doc = self.draft(entry)
        heads = [p for p in doc.paragraphs if p.style.name == "Heading 3"]
        self.assertEqual([p.text for p in heads], ["A section", "A section"])
        self.assertTrue(any(run.italic for run in heads[0].runs))
        self.assertEqual(len(doc.sections), 1)
        bookmarks = doc._element.xpath("//w:bookmarkStart/@w:name")
        self.assertTrue({"part", "again"} <= set(bookmarks))

    def test_snapshot_heading_needs_no_manuscript_directory(self):
        entry = self.entry("[Chapter](parts/chapter.md){.compose #part}")
        self.source("parts/chapter.md", "Text.", classes=["article-heading"], heading="A *section*", level=2)
        payload = parse(entry, profile="draft").to_json()
        with TemporaryDirectory() as folder:
            dest = Path(folder).resolve()
            config = dest / "pyproject.toml"
            copyfile(self.config, config)
            restored = ParsedDocument.from_json(payload, config=config)
            doc = Document(BytesIO(render_bytes(restored)))
            headings = [p for p in doc.paragraphs if p.style.name == "Heading 2"]
            self.assertEqual([p.text for p in headings], ["A section"])
            self.assertFalse((dest / "manuscript").exists())
            self.assertFalse(list(dest.rglob("*.md")))

    def test_standalone_heading_uses_its_own_fields(self):
        chapter = self.source("part.md", "Text.", classes=["article-heading"], heading="Methods", level=2)
        doc = self.draft(chapter)
        self.assertEqual(doc.paragraphs[0].style.name, "Heading 2")
        self.assertEqual(doc.paragraphs[0].text, "Methods")
        self.assertFalse(doc.sections[0].header.paragraphs[0].text)

    def test_article_requires_a_title(self):
        entry = self.source("index.md", "Text.", classes=["article"])
        with self.assertRaisesRegex(DiagnosticError, "non-empty title") as failure:
            inspect_pipeline(entry, final=True)
        self.assertEqual(failure.exception.extension, "transform::article")

    def test_invalid_heading(self):
        entry = self.entry("[Chapter](part.md){.compose}")
        for heading, level in [("", 1), ("One\nTwo", 1), ("Title", 7)]:
            with self.subTest(heading=heading, level=level):
                self.source("part.md", "Body.", classes=["article-heading"], heading=heading, level=level)
                with self.assertRaisesRegex(DiagnosticError, "heading|level") as failure:
                    inspect_pipeline(entry, final=True)
                self.assertEqual(failure.exception.extension, "transform::article-heading")


class DataTests(WorkspaceTest):
    def csv_entry(self, text, **options):
        self.source("tables/data.csv", text)
        options.setdefault("source", "data.csv")
        self.source("tables/table.md", "A *caption*.", parser="csv-table", classes=["data-table"], **options)
        return self.entry("[Results](tables/table.md){.compose}")

    def test_csv_literals_and_math(self):
        entry = self.csv_entry('A,B,C,D\n"x,y",a|b,[literal](target),a^2\n', **{"math-columns": [4]})
        tree = parse(entry)
        self.assertTrue({"x,y", "a|b", "[literal](target)"} <= set(nodes(tree["blocks"], "Str")))
        self.assertFalse(select(tree, "Link"))
        self.assertEqual([c[1] for c in nodes(tree["blocks"], "Math")], ["a^2"])
        self.assertTrue(select(tree, "Div.data-table Table Emph"))

    def test_shape_and_columns(self):
        for text, options in [("a,b\n", {}), ("a,b\n1\n", {}),
                              ("a,b\n1,2\n", {"math-columns": [3]})]:
            with self.subTest(text=text), self.assertRaises(DiagnosticError) as failure:
                parse(self.csv_entry(text, **options))
            self.assertEqual(failure.exception.extension, "csv-table")

    def test_csv_stays_in_template_folder(self):
        with self.assertRaisesRegex(DiagnosticError, "template folder"):
            parse(self.csv_entry("", source="../other.csv"))

    def test_proportions_and_native_table(self):
        entry = self.csv_entry("label,x,y\nA,0,1\n", widths=[2, 1, 1])
        doc = self.draft(entry)
        table, = doc.tables
        widths = [col.width.pt for col in table.columns]
        self.assertAlmostEqual(widths[0], 2 * widths[1], delta=0.2)
        self.assertAlmostEqual(widths[1], widths[2], delta=0.2)
        self.assertEqual(table.cell(1, 0).text, "A")
        self.assertTrue(table.rows[0]._tr.xpath("./w:trPr/w:tblHeader"))
        self.assertEqual(len(table._tbl.xpath(".//w:tcBorders/w:bottom")), 3)

    def test_standalone_and_composed_table_have_the_same_widths(self):
        entry = self.csv_entry("label,x,y\nA,0,1\n", widths=[1, 2, 3])
        part = self.src / "tables/table.md"
        for path in (entry, part):
            table, = self.draft(path).tables
            first, second, third = (column.width.pt for column in table.columns)
            self.assertAlmostEqual(second, 2 * first, delta=0.2)
            self.assertAlmostEqual(third, 3 * first, delta=0.2)
            self.assertEqual(len(table._tbl.xpath("./w:tblPr/w:tblBorders")), 1)

    def test_invalid_widths(self):
        for weights in ([1], [0, 1, 1], [True, 1, 2], [1, float("nan"), 1]):
            with self.subTest(weights=weights), self.assertRaisesRegex(DiagnosticError, "widths"):
                inspect_pipeline(self.csv_entry("label,x,y\nA,0,1\n", widths=weights), final=True)

    def test_changed_csv_warns_on_restore_and_a_fresh_parse_reads_the_new_row(self):
        text = "a,b\n1,2\n"
        entry = self.csv_entry(text, anchor="tab_count")
        saved = parse(entry, profile="draft").to_json()
        snapshot = json.loads(saved)
        self.assertEqual(snapshot["typeast"]["schema_version"], 5)
        source = self.src / "tables/data.csv"
        key = source.relative_to(self.root).as_posix()
        self.assertEqual(snapshot["typeast"]["dependencies"], [key])
        self.assertEqual(snapshot["typeast"]["resources"][key]["sha256"], sha256(source.read_bytes()).hexdigest())
        self.assertNotIn("resources", snapshot["pandoc"])
        self.source("tables/data.csv", text + "3,4\n")
        restored = ParsedDocument.from_json(saved, config=self.config)
        with self.assertWarnsRegex(UserWarning, "resource_changed"):
            frozen = Document(BytesIO(render_bytes(restored)))
        self.assertEqual(len(frozen.tables[0].rows), 2)
        self.assertEqual(len(self.draft(entry).tables[0].rows), 3)


class SnapshotAssetsTests(WorkspaceTest):
    def test_only_active_assets_are_required(self):
        entry = self.entry()
        fonts = {"fonts/" + f.name for f in (ROOT / "fonts").glob("*.ttf")}
        self.assertTrue(fonts)
        for kwargs, expected in (({}, fonts), ({"profile": "pdf"}, fonts),
                                 ({"profile": "draft"}, set()), ({"skip_hooks": ("embed-fonts",)}, set())):
            with self.subTest(**kwargs):
                info = json.loads(parse(entry, **kwargs).to_json())["typeast"]
                self.assertEqual(set(info["dependencies"]), expected)
                self.assertEqual(set(info["resources"]), expected)
                self.assertFalse(info["absolute_resources"])

    def test_changed_logo_warns_and_uses_the_new_file(self):
        theme = self.src / "theme"
        theme.mkdir()
        logo = theme / "joss.png"
        copyfile(ROOT / "manuscript/theme/joss.png", logo)
        entry = self.entry(provide={"page": {"left-pt": 150}, "publication": {"logo": logo.name}})
        payload = parse(entry, profile="draft").to_json()
        self.assertEqual(set(json.loads(payload)["typeast"]["resources"]), {"manuscript/theme/joss.png"})
        copyfile(ROOT / "manuscript/theme/link.png", logo)
        with self.assertWarnsRegex(UserWarning, "resource_changed"):
            restored = ParsedDocument.from_json(payload, config=self.config)
            data = render_bytes(restored)
        with ZipFile(BytesIO(data)) as doc:
            self.assertIn(logo.read_bytes(), [doc.read(n) for n in doc.namelist() if n.startswith("word/media/")])

    def test_snapshot_restores_the_journal_and_fonts_without_the_manuscript(self):
        theme = self.src / "theme"
        theme.mkdir()
        for name in ("orcid.png", "link.png", "joss.png"):
            copyfile(ROOT / "manuscript/theme" / name, theme / name)
        entry = self.entry(authors=[{"name": "Example", "orcid": "0000-0000-0000-0000"}],
                           provide={"page": {"left-pt": 150},
                                    "publication": {"logo": "joss.png",
                                                    "links": {"Project": "https://example.org/"}}})
        doc = parse(entry)
        payload = doc.to_json()
        info = json.loads(payload)["typeast"]
        self.assertFalse(info["absolute_resources"])
        with TemporaryDirectory() as folder:
            dest = Path(folder).resolve()
            config = dest / "pyproject.toml"
            copyfile(self.config, config)
            for name, record in info["resources"].items():
                path = dest / name
                self.assertTrue(path.resolve().is_relative_to(dest))
                path.parent.mkdir(parents=True, exist_ok=True)
                copyfile(self.root / name, path)
                self.assertEqual(sha256(path.read_bytes()).hexdigest(), record["sha256"])
            self.assertFalse(list(dest.rglob("*.md")))
            restored = ParsedDocument.from_json(payload, config=config)
            with ZipFile(BytesIO(render_bytes(doc))) as left, ZipFile(BytesIO(render_bytes(restored))) as right:
                self.assertEqual(set(left.namelist()), set(right.namelist()))
                for part in left.namelist():
                    if part.startswith(("word/media/", "word/fonts/")):
                        self.assertEqual(left.read(part), right.read(part), part)

    def test_only_an_active_font_change_warns(self):
        entry = self.entry()
        normal, draft = (parse(entry, profile=profile).to_json() for profile in (None, "draft"))
        font = self.root / "fonts/Hack-Regular.ttf"
        copyfile(ROOT / "fonts/Hack-Italic.ttf", font)
        with self.assertWarnsRegex(UserWarning, "resource_changed.*Hack-Regular") as warning:
            render_bytes(ParsedDocument.from_json(normal, config=self.config))
        self.assertEqual(len(warning.warnings), 1)
        with warnings.catch_warnings():
            warnings.simplefilter("error", UserWarning)
            render_bytes(ParsedDocument.from_json(draft, config=self.config))

    def test_editor_icon_depends_on_the_active_sidebar(self):
        theme = self.src / "theme"
        theme.mkdir()
        copyfile(ROOT / "manuscript/theme/orcid.png", theme / "orcid.png")
        for editor, expected in (("", set()), ("Example", {"manuscript/theme/orcid.png"})):
            with self.subTest(editor=editor):
                publication = {"editor": editor, "editor-orcid": "0000-0000-0000-0000"}
                entry = self.entry(provide={"page": {"left-pt": 150}, "publication": publication})
                info = json.loads(parse(entry, profile="draft").to_json())["typeast"]
                self.assertEqual(set(info["dependencies"]), expected)


class ReferenceTests(WorkspaceTest):
    def test_renumber_after_reordering(self):
        for names, number in [(("a", "b"), 2), (("b", "a"), 1)]:
            md = "See [](#eq_b) and [this expression](#eq_b).\n\n$$unlabelled$$\n\n"
            md += "\n\n".join(f"::: {{#eq_{key}}}\n\n$$x$$\n\n:::" for key in names)
            links = select(parse(self.entry(md)), "Link")
            self.assertEqual([toolkit.plain(n["c"][1]) for n in links], [f"Equation\u00a0{number}", "this expression"])

    def test_invalid_targets(self):
        block = "::: {#eq_test}\n\n$$x$$\n\n:::"
        for md in ("[](#eq_missing)", "::: {#eq_b}\nText\n:::", block + "\n\n" + block):
            with self.subTest(md=md), self.assertRaises(DiagnosticError) as failure:
                parse(self.entry(md))
            self.assertEqual(failure.exception.extension, "cross-references")

    def test_code_and_normal_links(self):
        tree = parse(self.entry("`[](#fig_bad)` and [normal](https://example.org)"))
        self.assertEqual(select(tree, "Code")[0]["c"][1], "[](#fig_bad)")
        self.assertEqual(select(tree, "Link")[0]["c"][2][0], "https://example.org")


class OutputTests(WorkspaceTest):
    def test_missing_image(self):
        with self.assertRaisesRegex(DiagnosticError, "Missing local image"):
            self.draft(self.entry("![Example](absent-image.png)"))

    def test_figure_alt_and_provided_width(self):
        copyfile(ROOT / "manuscript/theme/link.png", self.src / "icon 1.png")
        entry = self.entry('![Diagram](icon%201.png){#fig_test alt="Diagram description"}',
                           provide={"page": {"left-pt": 100, "right-pt": 80}})
        doc = self.draft(entry)
        shape, = doc.inline_shapes
        self.assertEqual(shape._inline.docPr.get("descr"), "Diagram description")
        self.assertEqual(shape._inline.xpath(".//pic:cNvPr/@descr"), ["Diagram description"])
        self.assertAlmostEqual(shape.width.pt, doc.sections[0].page_width.pt - 180, delta=0.1)

    def test_figure_width_uses_final_margins_and_preserves_explicit_sizes(self):
        copyfile(ROOT / "manuscript/theme/joss.png", self.src / "diagram.png")
        body = (
            '![Auto](diagram.png){#fig_auto}\n\n'
            '![Width](diagram.png){#fig_width width=440.3pt}\n\n'
            '![Height](diagram.png){#fig_height height=60pt}'
        )
        doc = self.draft(self.entry(body))
        section = doc.sections[0]
        column = section.page_width.pt - section.left_margin.pt - section.right_margin.pt
        auto, fixed_width, fixed_height = doc.inline_shapes
        self.assertAlmostEqual(auto.width.pt, column, delta=0.01)
        self.assertAlmostEqual(fixed_width.width.pt, 440.3, delta=0.01)
        self.assertAlmostEqual(fixed_height.height.pt, 60, delta=0.01)
        for shape in doc.inline_shapes:
            self.assertAlmostEqual(shape.height / shape.width, fixed_width.height / fixed_width.width, places=5)
            extent, = shape._inline.xpath(".//pic:spPr/a:xfrm/a:ext")
            self.assertEqual((int(extent.get("cx")), int(extent.get("cy"))), (shape.width, shape.height))

    def test_code_adapts_to_column(self):
        self.assertEqual(code_fit("short", 300), (8, 100))
        self.assertLess(code_fit("x" * 95, 370), code_fit("x" * 95, 500))
        self.assertEqual(code_fit("x" * 800, 300), (7, 80))

    def test_missing_bookmarks(self):
        data = BytesIO()
        with ZipFile(data, "w") as f:
            f.writestr("word/document.xml",
                       '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                       '<w:hyperlink w:anchor="absent"/></w:document>')
        entry = self.entry()
        ctx = PrePublishContext(data=data.getvalue(), entry=entry, input=BuildInput(entry, self.config, provider="filesystem"),
                                render_bytes=render_bytes)
        with self.assertRaisesRegex(ValueError, "absent"):
            check_links(ctx)

    def test_publication_records_renderer_stages_and_digest(self):
        entry = self.entry("| A | B |\n|---|---|\n| 1 | 2 |", authors=[{"name": "A"}])
        path = publish(entry, skip_hooks=("embed-fonts",))
        report = json.loads(path.with_suffix(".build.json").read_text(encoding="utf-8"))
        self.assertEqual(report["status"], "completed")
        self.assertEqual(report["schema_version"], 2)
        self.assertEqual(report["input"], {"provider": "filesystem", "identity": None})
        stages = report["renderer"]
        self.assertEqual(stages["write"][0]["identifier"], "write::article-table")
        self.assertEqual(stages["layout"][0]["layout::article-page"]["sections"], [0])
        notes = path.with_suffix(".pipeline.md").read_text(encoding="utf-8")
        self.assertIn(sha256(path.read_bytes()).hexdigest(), notes)
        self.assertNotIn(str(self.root), notes)
        self.assertNotIn(self.root.as_posix(), notes)
        self.assertNotIn("embed-fonts", notes)
        names = ["cross-references", "article-resources", "transform::article", "write::article-table",
                 "layout::article-page", "check-links", "build-notes"]
        offsets = [notes.index(f"`{name}`") for name in names]
        self.assertEqual(offsets, sorted(offsets))


if __name__ == "__main__":
    unittest.main()
