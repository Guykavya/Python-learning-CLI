import re
from dataclasses import dataclass

SOURCES = ("system", "user", "document", "tool")
UNTRUSTED = ("document", "tool")


@dataclass(frozen=True)
class ContextItem:
    text: str
    source: str

    def __post_init__(self):
        if self.source not in SOURCES:
            raise ValueError(f"unknown source {self.source!r}; use one of {SOURCES}")


def tainted(items):
    return any(item.source in UNTRUSTED for item in items)


def _appears(value, text):
    value = str(value).strip()
    if not value:
        return False
    return re.search(r"(?<![\w-])" + re.escape(value) + r"(?![\w-])", text, re.IGNORECASE) is not None


def args_from_user(args, items):
    typed = [item.text for item in items if item.source == "user"]
    return all(any(_appears(value, text) for text in typed) for value in args.values())
