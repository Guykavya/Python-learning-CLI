import re


def bump(version, part):
    """Return the next version: bump('1.4.2', 'minor') == '1.5.0'. Raise ValueError for bad input."""
    # TODO: 1) check that version is exactly MAJOR.MINOR.PATCH   2) the three numbers as int
    #       3) bump one level and reset the lower ones   4) unknown part -> ValueError
    return version
