import re

_PATTERN = re.compile(r"(?u)\b\w\w+\b")


def tokenize(text):
    return _PATTERN.findall(text.lower())
