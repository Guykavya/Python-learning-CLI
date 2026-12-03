def bisect_first_bad(commits, is_bad):
    """commits oldest first; commits[0] is good, commits[-1] is bad. Return (first_bad, tested)."""
    good, bad = 0, len(commits)
    tested = []
    while bad - good >= 1:
        middle = (good + bad) // 2
        tested.append(commits[middle])
        if is_bad(commits[middle]):
            good = middle
        else:
            bad = middle
    return commits[bad], tested
