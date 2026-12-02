from sklearn.feature_extraction.text import CountVectorizer

from solution import tokenize


def test_the_chapter_example():
    sample = "I can't log in!! My Password isn't working, order #4412 failed."
    assert tokenize(sample) == ["can", "log", "in", "my", "password", "isn", "working", "order", "4412", "failed"], "lower-case, then runs of 2+ word characters: punctuation goes, 'can't' becomes 'can'."


def test_small_cases():
    assert tokenize("") == [], "an empty string has no tokens."
    assert tokenize("a b c I") == [], "one-letter words are dropped."
    assert tokenize("12 3 456") == ["12", "456"], "numbers are tokens too (two or more digits)."
    assert tokenize("user_name, e-mail") == ["user_name", "mail"], "an underscore belongs to a word, a hyphen does not; the one-letter 'e' is dropped."
    assert tokenize("REFUND Refund refund") == ["refund"] * 3, "lower-casing makes the three spellings one token."


def test_non_english_letters_are_word_characters():
    assert tokenize("Caf\u00e9 au lait \u00dcber") == ["caf\u00e9", "au", "lait", "\u00fcber"], "(?u): accented letters are word characters, not separators."


def test_same_as_scikit_learn():
    texts = ["Please help!! Can't reset my password...", "Order #99 arrived, 3 items missing.", "  ", "Shipment_id=5521 DELAYED again"]
    analyzer = CountVectorizer().build_analyzer()
    for t in texts:
        assert tokenize(t) == analyzer(t), f"differs from CountVectorizer's own analyzer on {t!r}."
