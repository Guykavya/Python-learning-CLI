def bisect_first_bad(commits, is_bad):
    good, bad = 0, len(commits) - 1
    tested = []
    while bad - good > 1:
        middle = (good + bad) // 2
        tested.append(commits[middle])
        if is_bad(commits[middle]):
            bad = middle
        else:
            good = middle
    return commits[bad], tested
