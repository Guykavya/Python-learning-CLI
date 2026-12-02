import pytest

from solution import origins


def test_example():
    assert origins(100, 60, 10, 14) == [60, 70, 80], "origins start at `initial`, grow by `step`, and need o + h <= n."


def test_edges():
    assert origins(94, 60, 10, 14) == [60, 70, 80], "80 + 14 = 94 is exactly the end of the series: allowed."
    assert origins(93, 60, 10, 14) == [60, 70], "80 + 14 = 94 > 93: that origin has no complete horizon."
    assert origins(74, 60, 10, 14) == [60], "one origin is enough."


def test_properties_for_many_settings():
    for n, initial, step, h in [(1461, 1000, 14, 14), (500, 100, 7, 28), (300, 50, 1, 1), (365, 300, 30, 14)]:
        o = origins(n, initial, step, h)
        assert o[0] == initial, "the first origin is `initial`."
        assert all(b - a == step for a, b in zip(o, o[1:])), "consecutive origins are `step` apart."
        assert all(v + h <= n for v in o), "every forecast must end inside the series."
        assert o[-1] + step + h > n, "no origin may be left out: the next one would not fit."


def test_overlapping_windows_are_allowed():
    assert origins(50, 20, 5, 14) == [20, 25, 30, 35], "step < h makes the test windows overlap, which is allowed (the chapter warns about it in 5.9)."


def test_errors():
    for args in [(20, 30, 7, 14), (100, 0, 10, 14), (100, 60, 0, 14), (100, 60, 10, 0)]:
        with pytest.raises(ValueError):
            origins(*args)
