import re


def next_version(current, changes):
    """next_version('1.4.2', ['fix', 'feature']) == '1.5.0'. The biggest change wins; see the 0.x rule."""
    # TODO: 1) validate current (three plain numbers) and the words of changes
    #       2) no changes -> current   3) biggest change -> level (0.x: breaking=minor, feature/fix=patch)
    #       4) bump that level and reset the lower ones
    return current
