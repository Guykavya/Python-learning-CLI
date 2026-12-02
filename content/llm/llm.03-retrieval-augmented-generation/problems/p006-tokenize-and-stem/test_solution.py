from solution import STOPWORDS, stem, tokenize


def test_the_example():
    assert tokenize("Refunds are returned within 30 days") == ["refund", "return", "within", "30", "day"], "'are' is a stop word; refunds -> refund, returned -> return, days -> day."


def test_stem_rules():
    assert [stem(w) for w in ["washing", "returned", "boxes", "tents", "bus", "sing", "red", "goes"]] == ["wash", "return", "box", "tent", "bus", "sing", "red", "goe"], \
        "remove the first matching suffix only when at least 3 characters remain (bus, sing, red stay; goes -> goe: es would leave 2, but s leaves 3)."


def test_numbers_stay_whole():
    assert tokenize("It weighs 2.9 kg at -5 C.") == ["weigh", "2.9", "kg", "-5", "c"], "keep decimals and negative numbers as one token; 'it' and 'at' are stop words."


def test_stopwords_can_be_kept():
    assert tokenize("The tent is light", keep_stopwords=True) == ["the", "tent", "is", "light"], "keep_stopwords=True must keep words such as 'the' and 'is'."
    assert tokenize("The tent is light") == ["tent", "light"], "By default stop words like 'the' and 'is' must be removed."
    assert "the" in STOPWORDS, "STOPWORDS must contain 'the'."


def test_punctuation_and_case():
    assert tokenize("Free-shipping!! FREE, free.") == ["free", "shipp", "free", "free"], "punctuation separates words; 'shipping' loses 'ing'."
