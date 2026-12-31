"""A local Typeast plugin. All document data lives in the manuscript."""
from .data import bid_data
from .review import review
from .formatting import volume, prose, illustration, front, grid, signature, stationery


class Plugin:
    def __init__(self, root, options):
        pass

    def install(self, engine):
        engine.register(bid_data, review, volume, prose, illustration, front, grid, signature, stationery)
