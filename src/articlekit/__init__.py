"""Register the article kit. Source templates and build profiles decide what runs."""
from pathlib import Path

from typeast import post_render

from .inputs import author_index, csv_table
from .content import article, cross_references, data_table, local_images, section
from .layout import Page
from .body import print_styles
from .embed import embed, FACES
from .release import check_links, build_notes


class Plugin:
    def __init__(self, root, options):
        self.page = Page(Path(root) / options.get("assets", "assets"))
        self.fonts = Path(root) / options.get("font-dir", "fonts")

    def install(self, engine):
        engine.register(author_index, csv_table, cross_references, local_images,
                        section, data_table, article, self.page.apply,
                        print_styles, self.embed_fonts, check_links, build_notes)

    @post_render("embed-fonts", summary="Embed the theme's font files without installing system fonts.")
    def embed_fonts(self, ctx):
        out = embed(ctx.data, self.fonts)
        ctx.report.update(faces=sum(len(faces) for faces in FACES.values()))
        return out
