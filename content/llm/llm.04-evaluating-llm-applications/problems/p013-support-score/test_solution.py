import pytest

from solution import support_score

SOURCE = "You may return unused items in their original packaging within 30 days of delivery."
CASES = [
    ("You may return unused items in their original packaging within 30 days of delivery.", 1.0),
    ("Items can be sent back within 30 days.", 4 / 7),
    ("You may return unused items in their original packaging within 60 days of delivery.", 0.0),
    ("Within 30 days, and refunds are paid in cash.", 0.5),
    ("I could not find that in the library.", 0.0),
]


@pytest.mark.parametrize("answer,expected", CASES)
def test_the_chapters_five_answers(answer, expected):
    assert support_score(answer, [SOURCE]) == pytest.approx(expected, abs=0.005), f"{answer!r}"


def test_no_content_words_means_nothing_was_claimed():
    assert support_score("It is the.", [SOURCE]) == 1.0 and support_score("", [SOURCE]) == 1.0, "An answer with no content words claims nothing, so its support must be 1.0 (do not divide by zero)."


def test_numbers_in_other_sources_count_and_several_sources():
    assert support_score("Refunds take 7 days.", ["Refunds take 7 business days.", "Shipping is free."]) == pytest.approx(1.0), "A number counts as supported when it appears in ANY of the sources: search all the sources together."
    assert support_score("Refunds take 8 days.", ["Refunds take 7 business days."]) == 0.0, "8 is not in the sources."


def test_repeated_words_count_each_time():
    assert support_score("tent tent tent poles", ["tent"]) == pytest.approx(0.75), "3 of 4 content words are supported (poles is not)."


def test_negative_and_decimal_numbers():
    assert support_score("Comfort -5 C.", ["Comfort rating is -5 C."]) == 1.0, "A negative number such as -5 must stay one token with its minus sign."
    assert support_score("It weighs 2.9 kg.", ["It weighs 2.9 kg."]) == 1.0 and support_score("It weighs 29 kg.", ["It weighs 2.9 kg."]) == 0.0, "Numbers must match whole: 2.9 is supported by 2.9 but 29 is not, so keep decimals as one token."
