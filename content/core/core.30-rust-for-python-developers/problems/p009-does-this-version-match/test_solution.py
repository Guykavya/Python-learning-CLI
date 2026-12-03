import pytest

from solution import matches

# (requirement, version, expected). Every row was checked by hand against the table in problem.md.
CASES = [
    # default caret: ">=1.2.3, <2.0.0"
    ("1.2.3", "1.2.3", True), ("1.2.3", "1.9.0", True), ("1.2.3", "1.2.2", False), ("1.2.3", "2.0.0", False),
    ("^1.2.3", "1.2.3", True), ("^1.2.3", "1.99.99", True), ("^1.2.3", "1.2.2", False), ("^1.2.3", "2.0.0", False),
    # missing parts
    ("^1.2", "1.2.0", True), ("^1.2", "1.9.9", True), ("^1.2", "1.1.9", False), ("^1.2", "2.0.0", False),
    ("^1", "1.0.0", True), ("^1", "1.99.0", True), ("^1", "0.9.9", False), ("^1", "2.0.0", False),
    # 0.x rules
    ("^0.2.3", "0.2.3", True), ("^0.2.3", "0.2.9", True), ("^0.2.3", "0.2.2", False), ("^0.2.3", "0.3.0", False),
    ("0.2.3", "0.2.9", True), ("0.2.3", "0.3.0", False), ("0.2.3", "1.0.0", False),
    ("^0.0.3", "0.0.3", True), ("^0.0.3", "0.0.4", False), ("^0.0.3", "0.0.2", False),
    ("^0.0", "0.0.0", True), ("^0.0", "0.0.9", True), ("^0.0", "0.1.0", False),
    ("^0", "0.9.9", True), ("^0", "1.0.0", False),
    ("^0.2", "0.2.7", True), ("^0.2", "0.3.0", False), ("^0.2", "0.1.9", False),
    # tilde
    ("~1.2.3", "1.2.3", True), ("~1.2.3", "1.2.9", True), ("~1.2.3", "1.3.0", False), ("~1.2.3", "1.2.2", False),
    ("~1.2", "1.2.0", True), ("~1.2", "1.2.7", True), ("~1.2", "1.3.0", False), ("~1.2", "1.1.9", False),
    ("~1", "1.0.0", True), ("~1", "1.9.9", True), ("~1", "2.0.0", False), ("~1", "0.9.9", False),
    # exact and comparisons
    ("=1.2.3", "1.2.3", True), ("=1.2.3", "1.2.4", False), ("=1.2.3", "1.2.2", False),
    (">=1.0", "1.0.0", True), (">=1.0", "0.9.9", False), (">=1.0", "5.0.0", True),
    (">1.2", "1.3.0", True), (">1.2", "1.1.0", False), (">1.2", "2.0.0", True),
    ("<2", "1.9.9", True), ("<2", "2.0.0", False), ("<2", "0.0.1", True),
    ("<=1.5.0", "1.5.0", True), ("<=1.5.0", "1.5.1", False), ("<=1.5.0", "1.4.9", True),
    # star
    ("*", "0.0.1", True), ("*", "99.99.99", True),
    # comma = AND
    (">=1.0, <2", "1.5.0", True), (">=1.0, <2", "2.0.0", False), (">=1.0, <2", "0.9.0", False),
    (">=1.2.3, <1.5", "1.4.9", True), (">=1.2.3, <1.5", "1.5.0", False), (">=1.2.3, <1.5", "1.2.2", False),
    ("^0.2.3, <0.2.5", "0.2.4", True), ("^0.2.3, <0.2.5", "0.2.5", False), ("^0.2.3, <0.2.5", "0.3.0", False),
    (" >=1.0 ,  <2 ", "1.0.0", True),
]


@pytest.mark.parametrize("req,version,expected", CASES)
def test_matches(req, version, expected):
    got = matches(req, version)
    assert got is expected, (
        f"matches({req!r}, {version!r}) gave {got}, expected {expected}. "
        "Re-read the table: caret is the default, the left-most non-zero number is the breaking one, "
        "the upper bound is strict (<), and a comma means AND.")


def test_numbers_are_compared_as_numbers():
    assert matches(">=1.9.0", "1.10.0") is True, "1.10.0 is newer than 1.9.0: compare integers, not strings."
    assert matches("<1.10", "1.9.5") is True, "1.9.5 is older than 1.10.0."
    assert matches("^1.2.3", "1.12.0") is True, "12 is bigger than 2: tuples of ints, not text."


def test_returns_a_real_bool():
    assert matches("*", "1.0.0") is True, "Return True/False, not a truthy object."
    assert matches("=1.0.0", "1.0.1") is False, "Return False, not None."
