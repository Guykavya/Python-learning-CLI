import pytest

from solution import billed_minutes

# Every number below is an EXAMPLE number for practice, not a real GitHub multiplier or price.
M = {"linux": 1, "windows": 2, "macos": 10}


def test_chapter_example():
    # Hand trace: linux 61 -> 2 min x1 = 2; linux 59 -> 1 x1 = 1; windows 61 -> 2 x2 = 4. Total 7.
    got = billed_minutes([("linux", 61), ("linux", 59), ("windows", 61)], M)
    assert got == 7, f"Got {got}, expected 7 (2 + 1 + 4). Round each job UP to whole minutes, then multiply by the runner's multiplier."


def test_zero_seconds_is_zero_minutes():
    assert billed_minutes([("linux", 0)], M) == 0, "0 seconds counts as 0 minutes: math.ceil(0 / 60) is 0, not 1."


def test_rounding_boundaries():
    cases = [(1, 1), (59, 1), (60, 1), (61, 2), (120, 2), (121, 3)]
    for seconds, minutes in cases:
        got = billed_minutes([("linux", seconds)], M)
        assert got == minutes, f"{seconds} seconds gave {got}, expected {minutes}. Exactly 60 is 1 minute, 61 is 2: round UP, never down."


def test_each_job_is_rounded_on_its_own():
    # Hand trace: two jobs of 30 s -> 1 + 1 = 2 minutes (one job of 60 s would be 1).
    got = billed_minutes([("linux", 30), ("linux", 30)], M)
    assert got == 2, f"Got {got}, expected 2. Every job is rounded up separately: many tiny jobs cost more than one bigger job."


def test_multiplier_applies_after_rounding():
    # Hand trace: macos 61 s -> ceil = 2 min, x 10 = 20  (rounding after the multiplier would give ceil(610/60) = 11).
    got = billed_minutes([("macos", 61)], M)
    assert got == 20, f"Got {got}, expected 20. Round up the minutes first (2), then multiply by the multiplier (10)."


def test_matrix_example_of_the_chapter():
    # Hand trace: 3 windows jobs of 70 s -> 2 min x2 = 4 each = 12; 3 linux jobs -> 2 x1 = 2 each = 6; total 18.
    jobs = [("windows", 70)] * 3 + [("linux", 70)] * 3
    assert billed_minutes(jobs, M) == 18, "3 x (2 x 2) + 3 x (2 x 1) = 18."
    jobs = [("windows", 70)] + [("linux", 70)] * 3
    assert billed_minutes(jobs, M) == 10, "One Windows job (4) and three Linux jobs (6) = 10."


def test_empty_list_and_return_type():
    assert billed_minutes([], M) == 0, "No jobs cost nothing."
    got = billed_minutes([("linux", 61)], M)
    assert type(got) is int, f"Got a {type(got).__name__}. The total must be an int (math.ceil returns an int; do not divide the result)."


def test_float_seconds_round_up_too():
    got = billed_minutes([("linux", 60.5)], M)
    assert got == 2, f"Got {got}. 60.5 seconds is more than one minute: it counts as 2."


def test_unknown_runner_raises_keyerror():
    with pytest.raises(KeyError):
        billed_minutes([("solaris", 30)], M)


def test_negative_seconds_raise_valueerror():
    with pytest.raises(ValueError):
        billed_minutes([("linux", -5)], M)


def test_arguments_are_not_changed():
    jobs, mult = [("linux", 61)], {"linux": 1}
    billed_minutes(jobs, mult)
    assert jobs == [("linux", 61)] and mult == {"linux": 1}, "The arguments were changed."
