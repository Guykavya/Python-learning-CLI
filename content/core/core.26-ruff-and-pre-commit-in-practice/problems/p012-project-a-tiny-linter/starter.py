import re


def lint(source, select, ignore=(), line_length=88, use_noqa=True):
    """Return a sorted list of (line, column, code) for E501, W291, E711 and F401."""
    lines = source.splitlines()
    result = []
    # TODO: 1) find the raw findings of each line  2) F401 needs the whole file
    #       3) keep a finding only if it is selected and not hidden by "# noqa"  4) sort
    return result
