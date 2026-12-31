"""Compose a manual from unmodified Markdown and its local artwork."""
from .structure import chapters, straight_quotes
from .native import figure, grid, inset, listing, page


class Plugin:
    def __init__(self, root, options):
        pass

    def install(self, engine):
        engine.register(chapters, straight_quotes, grid, figure, inset, listing, page)
