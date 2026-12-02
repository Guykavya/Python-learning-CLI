import numpy as np
import pytest

from solution import compare


def test_match_and_line():
    ok, diff, line = compare("intercept", [1.0, 2.0], [1.0, 2.0000001], tol=1e-6)
    assert ok is True or ok == True, "a difference of 1e-7 is within tol=1e-6, so ok must be True."
    assert isinstance(diff, float), "diff must be a plain Python float (use float(...))."
    assert abs(diff - 1e-7) < 1e-12, "diff is the LARGEST absolute difference, here about 1e-7."
    assert line == "intercept: max |ours - sklearn| = 1.00e-07 -> MATCH", f"the line must follow the exact format; got {line!r}"


def test_different():
    ok, diff, line = compare("w", np.array([[1.0, 2.0], [3.0, 4.0]]), np.array([[1.0, 2.5], [2.0, 4.0]]), tol=1e-6)
    assert not ok and diff == 1.0, "the largest absolute difference here is |3 - 2| = 1 (absolute value, over every entry of a 2-D array)."
    assert line.endswith("-> DIFFERENT") and "1.00e+00" in line, "the verdict must be DIFFERENT and diff printed with .2e."


def test_tolerance_is_inclusive_and_scalars_work():
    assert compare("b", 0.5, 0.75, tol=0.25)[0], "ok means diff <= tol (inclusive)."
    assert compare("b", 3, 3)[1] == 0.0, "scalars (0-dimensional arrays) must work too."


def test_shape_mismatch_raises():
    with pytest.raises(ValueError):
        compare("w", np.zeros((5, 1)), np.zeros(5))
    with pytest.raises(ValueError):
        compare("w", [1.0, 2.0], [1.0, 2.0, 3.0])


def test_empty_and_nan():
    ok, diff, _ = compare("nothing", [], [])
    assert ok and diff == 0.0, "two empty arrays agree: diff 0.0 (np.max of an empty array raises, so handle it)."
    ok, diff, line = compare("nan", [1.0, np.nan], [1.0, 2.0])
    assert not ok and diff == float("inf"), "a NaN is never a match: diff must be inf (np.max would return nan, and nan <= tol is False but prints 'nan')."
    assert "DIFFERENT" in line, "a mismatch must put the word DIFFERENT in the report line."
