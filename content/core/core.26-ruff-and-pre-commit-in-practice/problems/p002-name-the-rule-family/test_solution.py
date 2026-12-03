import pytest

from solution import rule_family


def test_each_known_family():
    expected = {
        "E501": ("pycodestyle-error", "E", "501"),
        "W291": ("pycodestyle-warning", "W", "291"),
        "F401": ("pyflakes", "F", "401"),
        "I001": ("isort", "I", "001"),
        "B006": ("bugbear", "B", "006"),
        "UP006": ("pyupgrade", "UP", "006"),
    }
    for code, answer in expected.items():
        assert rule_family(code) == answer, f"{code}: expected {answer}, got {rule_family(code)}. Check the family names in the table."


def test_two_letter_prefix_is_not_cut_after_one_letter():
    assert rule_family("UP035") == ("pyupgrade", "UP", "035"), "UP is one prefix of two letters; do not use code[0]."


def test_number_stays_a_string_with_zeros():
    assert rule_family("I001")[2] == "001", "Return the number as a string so the leading zeros survive; do not call int()."
    assert isinstance(rule_family("E501")[2], str), "number_str must be a str."


def test_unknown_prefix():
    assert rule_family("ZZ9") == ("unknown", "ZZ", "9"), "An unknown prefix gives family 'unknown' but still returns prefix and number."
    assert rule_family("PLR0913") == ("unknown", "PLR", "0913"), "PLR is not in the table: 'unknown'."


@pytest.mark.parametrize("bad", ["", "501", "E", "e501", "E-501", "E501x", "E 501", "5E01", " E501"])
def test_malformed_codes_raise(bad):
    with pytest.raises(ValueError):
        rule_family(bad)
        pytest.fail(f"{bad!r} is not letters followed by digits. It should raise ValueError (use re.fullmatch, upper case only).")
