"""Register the article kit. Source templates and build profiles decide what runs."""
from pathlib import Path

from typeast import PostParseContext, PostRenderContext, hook

from .inputs import author_index, csv_table
from .content import article, article_heading, cross_references, data_table, local_images
from .layout import Page
from .body import article_table, figure_alt, print_styles
from .embed import FACES, embed, face_path
from .furniture import theme_images
from .release import check_links, build_notes


class Plugin:
    def __init__(self, root, options):
        self.config = Path(root) / "pyproject.toml"
        self.page = Page(Path(root) / options.get("assets", "assets"))
        self.fonts = Path(root) / options.get("font-dir", "fonts")

    def install(self, engine):
        engine.register(author_index, csv_table, cross_references, self.resources, local_images,
                        article, article_heading, data_table, article_table, figure_alt, self.page.apply,
                        print_styles, self.embed_fonts, check_links, build_notes)

    @hook.post_parse("article-resources", docs="articlekit::docs/article.md",
                     summary="Record the theme images and fonts needed to render this snapshot.")
    def resources(self, ctx: PostParseContext) -> None:
        def declare(path: Path, field: str) -> None:
            if path.is_relative_to(self.config.parent):
                path = path.relative_to(self.config.parent)
            ctx.resources.add(path, relative_to=self.config, field=field)

        # Profiles and --skip-hook have already selected the post-render queue.
        if "embed-fonts" in ctx.ast["meta"].get("build", {}).get("post-render", []):
            for family, styles in FACES.items():
                for style in styles:
                    declare(face_path(self.fonts, family, style), "font-dir")

        articles = ctx.view.select("Div.article")
        if articles:
            issue = ctx.meta.inject("publication", default={}) or {}
            authors = (author for part in articles for author in part.meta.get("authors", []))
            for name in theme_images(issue, authors):
                declare(self.page.assets / name, "assets")

    @hook.post_render("embed-fonts", summary="Embed the theme's font files without installing system fonts.")
    def embed_fonts(self, ctx: PostRenderContext) -> bytes:
        out = embed(ctx.data, self.fonts)
        ctx.report.update(faces=sum(len(faces) for faces in FACES.values()))
        return out
