import re


def parse_noqa(line):
    """Return None (no directive), "all" (blanket noqa) or a set of codes."""
    # TODO: 1) find the first '#' outside quotes  2) match the comment against 'noqa'  3) read the codes
    return None
