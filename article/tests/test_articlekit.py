"""Small inputs independent of either published example."""
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from zipfile import ZipFile

from typeast import PreParseContext, PrePublishContext, Template
from typeast.workspace.pipeline import configure_pandoc
from typeast.engine import parse_markdown

from articlekit.body import code_fit
from articlekit.content import cross_references, data_table, local_images, nodes, section
from articlekit.inputs import author_index, csv_table
from articlekit.release import check_links


def setUpModule():
    configure_pandoc()


def tree(text):
    return SimpleNamespace(ast=parse_markdown(text, Path.cwd()), report={}, resource_base=Path.cwd())


def authors(values, units):
    args = {"authors": values, "affiliations": units}
    return author_index(PreParseContext(Template(Path("paper.md"), args, ""))).params


class MetadataTests(unittest.TestCase):
    def test_affiliation_order(self):
        data = authors([{"name": "A", "affiliation": ["b", "a", "b"]},
                        {"name": "B", "affiliation": "a"}], {"a": "East", "b": "West"})
        self.assertEqual(data["institutions"], ["West", "East"])
        self.assertEqual([a["numbers"] for a in data["authors"]], [[1, 2], [2]])

    def test_optional_orcid_and_institution(self):
        self.assertEqual(authors([{"name": "A"}], {})["authors"][0]["numbers"], [])

    def test_unknown_institution(self):
        with self.assertRaisesRegex(ValueError, "Unknown affiliation"):
            authors([{"name": "A", "affiliation": "x"}], {})

    def test_section_levels(self):
        ctx = SimpleNamespace(params={"heading": "A *section*", "level": 3}, blocks=[],
                              path=Path("part.md"), report={})
        self.assertEqual(section(ctx)[0]["c"][0], 3)
        ctx.params["level"] = 7
        with self.assertRaisesRegex(ValueError, "level"):
            section(ctx)


class DataTests(unittest.TestCase):
    def parse(self, text, **options):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path / "data.csv").write_text(text, encoding="utf-8")
            template = Template(path / "table.md", {"source": "data.csv", **options}, "A *caption*.")
            return csv_table(SimpleNamespace(template=template, report={}))["blocks"]

    def test_csv_literals_and_math(self):
        blocks = self.parse('A,B,C,D\n"x,y",a|b,[literal](target),a^2\n', **{"math-columns": [4]})
        values = [v["c"] for v in nodes(blocks) if v["t"] == "Str"]
        self.assertTrue({"x,y", "a|b", "[literal](target)"} <= set(values))
        self.assertFalse(any(v["t"] == "Link" for v in nodes(blocks)))
        self.assertEqual([v["c"][1] for v in nodes(blocks) if v["t"] == "Math"], ["a^2"])

    def test_shape_and_columns(self):
        for text, options in [("a,b\n", {}), ("a,b\n1\n", {}),
                              ("a,b\n1,2\n", {"math-columns": [3]})]:
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.parse(text, **options)

    def test_csv_stays_in_template_folder(self):
        with self.assertRaisesRegex(ValueError, "template folder"):
            self.parse("", source="../other.csv")

    def test_proportional_widths(self):
        ctx = SimpleNamespace(blocks=self.parse("label,x,y\nA,0,1\n"), params={"widths": [2, 1, 1]}, report={})
        result = data_table(ctx)
        self.assertEqual([col[1]["c"] for col in result[0]["c"][2]], [.5, .25, .25])
        for weights in ([1], [0, 1, 1], [True, 1, 2], [1, float("nan"), 1]):
            ctx.params["widths"] = weights
            with self.assertRaisesRegex(ValueError, "widths"):
                data_table(ctx)


class ReferenceTests(unittest.TestCase):
    def test_renumber_after_reordering(self):
        for names, number in [(("a", "b"), 2), (("b", "a"), 1)]:
            md = "See [](#eq_b) and [this expression](#eq_b).\n\n$$unlabelled$$\n\n"
            md += "\n\n".join(f"::: {{#eq_{key}}}\n\n$$x$$\n\n:::" for key in names)
            ctx = tree(md)
            cross_references(ctx)
            links = [n["c"][1] for n in nodes(ctx.ast["blocks"]) if n["t"] == "Link"]
            self.assertEqual(links[0][0]["c"], f"Equation\u00a0{number}")
            self.assertEqual(links[1][0]["c"], "this")
            self.assertEqual(ctx.report["objects"], {"Equation": 2})

    def test_invalid_targets(self):
        block = "::: {#eq_test}\n\n$$x$$\n\n:::"
        for md in ("[](#eq_missing)", "::: {#eq_b}\nText\n:::", block+"\n\n"+block):
            with self.subTest(md=md), self.assertRaises(ValueError):
                cross_references(tree(md))

    def test_code_and_normal_links(self):
        ctx = tree("`[](#fig_bad)` and [normal](https://example.org)")
        cross_references(ctx)
        self.assertEqual(ctx.report["links"], 0)


class OutputTests(unittest.TestCase):
    def test_missing_image(self):
        with self.assertRaisesRegex(ValueError, "Missing local image"):
            local_images(tree("![Example](absent-image.png)"))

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
        with self.assertRaisesRegex(ValueError, "absent"):
            check_links(PrePublishContext(data=data.getvalue(), entry=Path("paper.md")))


if __name__ == "__main__":
    unittest.main()
