"""Three editions of one paper."""
from .plan import paper
from .cover import cover, credits, instructions, markers, turn_page
from .questions import typeset, questions
from .booklet import booklet


class Plugin:
    def __init__(self, root, options):
        pass

    def install(self, engine):
        engine.register(paper, typeset, cover, markers, instructions, questions, turn_page, credits, booklet)
