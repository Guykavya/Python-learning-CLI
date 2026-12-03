import re


def parse_version(text):
    """Return a key so that sorted(texts, key=parse_version) follows PEP 440. Raise ValueError if invalid."""
    # TODO: 1) match the whole text with a regular expression   2) release as ints, trailing zeros removed
    #       3) a number for "pre-release", "post" and "dev" so that missing parts land in the right place
    return text
