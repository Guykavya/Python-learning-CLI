import pytest
from solution import percentile

# Twenty latencies in seconds, deliberately NOT sorted. Sorted they are 1..20 times 0.1.
TWENTY = [1.2, 0.3, 1.9, 0.7, 2.0, 0.1, 1.5, 0.9, 1.1, 0.5, 1.8, 0.2, 1.4, 0.8, 1.0, 0.4, 1.7, 0.6, 1.6, 1.3]


def test_hand_checked_percentiles_of_twenty_values():
    assert percentile(TWENTY, 50) == 1.0, "n=20, p=50: rank ceil(10) = 10, the 10th smallest value is 1.0."
    assert percentile(TWENTY, 95) == 1.9, "n=20, p=95: rank ceil(19) = 19, the 19th smallest value is 1.9."
    assert percentile(TWENTY, 99) == 2.0, "n=20, p=99: rank ceil(19.8) = 20, the largest value. With only 20 values the p99 IS the maximum."
    assert percentile(TWENTY, 5) == 0.1, "n=20, p=5: rank ceil(1) = 1, the smallest value."
    assert percentile(TWENTY, 75) == 1.5, "n=20, p=75: rank 15, the 15th smallest value is 1.5."


def test_the_extremes():
    assert percentile(TWENTY, 0) == 0.1, "p = 0 is the minimum (the rank would be 0, so it is raised to 1)."
    assert percentile(TWENTY, 100) == 2.0, "p = 100 is the maximum."


def test_the_example_of_the_chapter():
    latencies = [0.1] * 90 + [5.0] * 10
    assert percentile(latencies, 50) == 0.1 and percentile(latencies, 95) == 5.0 and percentile(latencies, 99) == 5.0, (
        "90 fast and 10 slow requests: the p50 is a fast one, but the p95 and p99 are the slow ones (the mean, 0.59 s, hides them).")


def test_a_small_list_by_hand():
    assert percentile([4, 1, 3, 2], 50) == 2, "n=4, p=50: rank 2, the second smallest of [1, 2, 3, 4] is 2 (nearest rank does not average 2 and 3)."
    assert percentile([4, 1, 3, 2], 51) == 3, "n=4, p=51: rank ceil(2.04) = 3."
    assert percentile([4, 1, 3, 2], 25) == 1, "n=4, p=25: rank 1."
    assert percentile([42], 1) == 42 and percentile([42], 99) == 42, "one value is every percentile."


def test_the_result_is_always_one_of_the_values():
    values = [0.31, 0.77, 0.12, 2.5, 0.9]
    for p in (1, 10, 33, 50, 80, 99):
        assert percentile(values, p) in values, f"p={p}: nearest rank returns a value that really occurred, never an interpolated one."


def test_every_percentile_of_one_to_a_hundred():
    values = list(range(100, 0, -1))                 # 100, 99, ..., 1 (reversed on purpose)
    for p in range(1, 101):
        assert percentile(values, p) == p, (f"with the values 1..100 the p{p} must be {p}. If this fails for p = 7, 14, 28, 55 or 56 you computed ceil(p / 100 * n): "
                                            "floating-point noise (0.07 * 100 = 7.000000000000001) moves the rank up by one. Use ceil(p * n / 100).")


def test_a_fractional_p():
    values = list(range(1, 1001))
    assert percentile(values, 99.9) == 999, "n=1000, p=99.9: rank ceil(999.0) = 999."
    assert percentile(values, 99.91) == 1000, "n=1000, p=99.91: rank ceil(999.1) = 1000."


def test_the_input_is_not_changed():
    values = [3, 1, 2]
    percentile(values, 50)
    assert values == [3, 1, 2], "do not sort the caller's list in place: use sorted(values), which makes a copy."


def test_integers_and_floats_and_duplicates():
    assert percentile([5, 5, 5, 5], 95) == 5, "a list of equal values has that value at every percentile."
    assert percentile([1, 2, 2, 2, 9], 60) == 2, "n=5, p=60: rank 3, the third smallest of [1, 2, 2, 2, 9] is 2."
    assert percentile([1, 2, 2, 2, 9], 61) == 2 and percentile([1, 2, 2, 2, 9], 81) == 9, "nearest rank: n=5, p=61 gives rank 4 (a 2) and p=81 gives rank 5 (the 9): round the rank UP with ceil."


def test_bad_input_raises_value_error():
    with pytest.raises(ValueError):
        percentile([], 50)
    with pytest.raises(ValueError):
        percentile([1, 2, 3], -1)
    with pytest.raises(ValueError):
        percentile([1, 2, 3], 100.5)
