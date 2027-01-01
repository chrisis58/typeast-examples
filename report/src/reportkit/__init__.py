"""Monthly report workspace."""
from .issue import populate
from .chart import prepare_chart, write_chart
from .native import details, grid, headings, masthead, methods, notes, page


class Plugin:
    def __init__(self, root, options):
        pass

    def install(self, engine):
        engine.register(populate, prepare_chart, masthead, details, headings, write_chart,
                        notes, grid, methods, page)
