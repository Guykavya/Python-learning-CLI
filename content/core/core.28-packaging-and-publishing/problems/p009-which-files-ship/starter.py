from fnmatch import fnmatchcase


def select_files(files, include, exclude):
    """Paths that match an include pattern and no exclude pattern, sorted."""
    # TODO: 1) a helper: a pattern ending in "/" matches by prefix, otherwise fnmatchcase on the whole path
    #       2) keep a path if any include matches and no exclude matches   3) sorted
    return []
