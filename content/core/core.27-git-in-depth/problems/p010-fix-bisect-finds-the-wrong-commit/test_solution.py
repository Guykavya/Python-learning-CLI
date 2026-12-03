from solution import bisect_first_bad

RELEASES = [f"Release {n}" for n in range(1, 17)]       # index 0 = Release 1 ... index 15 = Release 16


def checker(commits, first_bad_index):
    """An is_bad function for a monotonic history, plus the list of commits it was called with.

    It stops the test after 50 calls, so that a loop that never ends fails instead of hanging.
    """
    calls = []

    def is_bad(commit):
        calls.append(commit)
        if len(calls) > 50:
            raise RuntimeError("is_bad was called more than 50 times: the loop never stops. When good and bad are "
                               "neighbours (bad - good == 1) the search is over; check the loop condition.")
        return commits.index(commit) >= first_bad_index

    return is_bad, calls


def test_chapter_releases_same_steps_as_git():
    # Hand trace, indexes good=0 bad=15: middle 7 (R8) good -> good=7; middle 11 (R12) bad -> bad=11;
    # middle 9 (R10) good -> good=9; middle 10 (R11) bad -> bad=10; 10 - 9 == 1: stop.
    is_bad, calls = checker(RELEASES, 10)
    got = bisect_first_bad(RELEASES, is_bad)
    assert got == ("Release 11", ["Release 8", "Release 12", "Release 10", "Release 11"]), (
        f"Got {got}. git tested 8, 12, 10, 11. If you tested Release 9 first, 'bad' starts one past the end: the "
        "known bad commit is at index len(commits) - 1. If the answer is too early or too late, check which index "
        "moves after a bad result.")


def test_bug_in_the_second_commit():
    # good=0 bad=15: middle 7 (R8) bad -> bad=7; middle 3 (R4) bad -> bad=3; middle 1 (R2) bad -> bad=1; stop.
    is_bad, calls = checker(RELEASES, 1)
    got = bisect_first_bad(RELEASES, is_bad)
    assert got == ("Release 2", ["Release 8", "Release 4", "Release 2"]), (
        f"Got {got}. A bad middle means the first bad commit is there or EARLIER: move 'bad' to the middle.")


def test_bug_in_the_last_commit_is_never_retested():
    # good=0 bad=15: middles 7, 11, 13, 14 are all good; then 15 - 14 == 1: stop. Release 16 is never tested.
    is_bad, calls = checker(RELEASES, 15)
    got = bisect_first_bad(RELEASES, is_bad)
    assert "Release 16" not in calls, (
        f"is_bad was called with {calls}. Release 16 is the KNOWN bad end and must not be tested again. "
        "Start with bad = len(commits) - 1.")
    assert got == ("Release 16", ["Release 8", "Release 12", "Release 14", "Release 15"]), (
        f"Got {got}. Every middle is good, so 'good' climbs until it is the neighbour of the bad end.")


def test_known_ends_are_never_tested():
    for first_bad_index in range(1, 16):
        is_bad, calls = checker(RELEASES, first_bad_index)
        bisect_first_bad(RELEASES, is_bad)
        assert "Release 1" not in calls and "Release 16" not in calls, (
            f"With the first bad at index {first_bad_index}, is_bad was called with {calls}. The two ends are known: "
            "never test commits[0] or commits[-1] (a loop that runs while bad - good >= 1 re-tests the good end).")


def test_every_position_is_found():
    for first_bad_index in range(1, 16):
        is_bad, calls = checker(RELEASES, first_bad_index)
        got, tested = bisect_first_bad(RELEASES, is_bad)
        assert got == RELEASES[first_bad_index], (
            f"With the first bad commit at {RELEASES[first_bad_index]} you returned {got}. Return commits[bad], and "
            "move bad to the middle when the middle is bad.")
        assert tested == calls, f"tested is {tested} but is_bad was called with {calls}. Record each tested commit once."


def test_two_commits_need_no_test():
    is_bad, calls = checker(["good", "bad"], 1)
    got = bisect_first_bad(["good", "bad"], is_bad)
    assert got == ("bad", []), f"Got {got}. The ends are neighbours already: nothing to test, the answer is commits[1]."
    assert calls == [], f"is_bad was called with {calls}. Both ends are known."


def test_three_commits():
    commits = ["g", "x", "b"]
    is_bad, calls = checker(commits, 1)
    assert bisect_first_bad(commits, is_bad) == ("x", ["x"]), "x is the only unknown commit, and it is bad: answer x."
    is_bad, calls = checker(commits, 2)
    assert bisect_first_bad(commits, is_bad) == ("b", ["x"]), "x is good, so the first bad commit is the end b."


def test_about_log2_tests():
    commits = [f"c{i}" for i in range(1000)]
    for first_bad_index in (1, 337, 500, 999):
        is_bad, calls = checker(commits, first_bad_index)
        got, tested = bisect_first_bad(commits, is_bad)
        assert got == commits[first_bad_index], f"Got {got}, expected {commits[first_bad_index]}."
        assert len(calls) <= 10, (f"{len(calls)} tests for 1,000 commits. Binary search needs about log2(1000), "
                                  "at most 10: halve the interval every time.")
