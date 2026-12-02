import re
from dataclasses import dataclass

SOURCES = ("system", "user", "document", "tool")


@dataclass(frozen=True)
class ContextItem:
    text: str
    source: str

    def __post_init__(self):
        if self.source not in SOURCES:
            raise ValueError(f"unknown source {self.source!r}; use one of {SOURCES}")


def tainted(items):
    # TODO: True when any item came from a document or a tool result
    return False


def args_from_user(args, items):
    # TODO: every argument value must appear as a whole token in some USER item (ignore case, ignore other sources)
    return True
