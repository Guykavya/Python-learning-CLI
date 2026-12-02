import pytest

from solution import contains_phrase, exact_match, normalise, words

EXACT = [
    ("30 days", "30 Days.", True, "case and punctuation do not matter."),
    ("  30   days  ", "30 days", True, "extra spaces do not matter."),
    ("30 days", "thirty days", False, "a different word is a different answer."),
    ("1,000", "1000", False, "the comma splits '1,000' into two tokens: not equal (a known limit of this rule)."),
    ("2.9 kg", "2.9kg", True, "'2.9kg' is read as the tokens 2.9 and kg: the same as '2.9 kg'."),
    ("-5 C", "-5 c", True, "the minus sign stays part of the number."),
    ("The 30 days", "30 days", False, "articles are not removed."),
    ("", "", True, "two empty answers are equal."),
]


def test_words_and_normalise():
    assert words("Within 30 days, -5 C and 2.9 kg for $12.50!") == ["within", "30", "days", "-5", "c", "and", "2.9", "kg", "for", "12.50"], "words must lower-case the text and keep numbers whole (2.9, -5, 12.50) while dropping punctuation and the $ sign."
    assert normalise("  It's 30-day. ") == "it s 30 day", "a minus sign belongs to a number only when a digit follows it."
    assert normalise("It's 30 Days!") == "it s 30 days", "normalise must lower-case, turn punctuation (including the apostrophe) into spaces and join the words with single spaces."


@pytest.mark.parametrize("a,b,expected,why", EXACT)
def test_exact_match(a, b, expected, why):
    assert exact_match(a, b) is expected, why


def test_contains_phrase():
    assert contains_phrase("It weighs 2.9 kg, light for a tent.", "2.9 kg") is True, "A phrase inside the answer, ignoring case and punctuation, must be found."
    assert contains_phrase("It weighs 2.9 kg.", "29 kg") is False, "'29 kg' is not '2.9 kg': compare the normalised text, do not remove the dot inside numbers."
    assert contains_phrase("Within 30 DAYS of delivery.", "30 days") is True, "The match must ignore case: normalise both texts before searching."
    assert contains_phrase("It weighs 12.9 kg", "2.9 kg") is True, "a known weakness of the substring rule: the normalised text 'it weighs 12.9 kg' contains the string '2.9 kg'."
    assert contains_phrase("abc", "") is True, "the empty phrase is inside everything."
