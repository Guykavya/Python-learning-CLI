import pytest

from solution import WordTokenizer

TEXT = "the cat sat on the mat. the cat ran."


def test_vocabulary_order_and_min_freq():
    tok = WordTokenizer(TEXT, min_freq=2)
    assert tok.itos == ["<pad>", "<unk>", "the", ".", "cat"], (
        f"got {tok.itos}. Keep tokens seen at least min_freq=2 times ('the' 3, '.' 2, 'cat' 2), most frequent first, ties alphabetical.")
    full = WordTokenizer(TEXT)
    assert full.itos == ["<pad>", "<unk>", "the", ".", "cat", "mat", "on", "ran", "sat"], (
        f"got {full.itos}. With min_freq=1 every token is kept; the four tokens seen once come in alphabetical order.")
    assert len(full) == 9 and all(full.stoi[w] == i for i, w in enumerate(full.itos)), "len and stoi must match itos."


def test_punctuation_and_numbers_are_tokens():
    tok = WordTokenizer("x = 42 + y_1;")
    assert set(tok.itos[2:]) == {"x", "=", "42", "+", "y_", "1", ";"}, (
        f"got {tok.itos[2:]}. Use the chapter's regex: letters/underscores, digit runs, and single other characters.")


def test_encode_maps_unseen_words_to_unk():
    tok = WordTokenizer(TEXT, min_freq=2)
    assert tok.encode("the dog sat.") == [2, 1, 1, 3], "'dog' was never seen and 'sat' is too rare for min_freq=2: both map to 1."
    assert tok.decode([2, 4, 1]) == "the cat <unk>", "decode joins the symbols with single spaces."


def test_unk_rate_on_held_out_text():
    tok = WordTokenizer(TEXT, min_freq=2)
    assert tok.unk_rate("the dog sat.") == pytest.approx(0.5), "2 of the 4 tokens are unknown: the rate is 0.5."
    assert tok.unk_rate("the cat.") == 0.0, "no unknown tokens: the rate is 0.0."
    assert tok.unk_rate("") == 0.0, "empty text has no tokens: return 0.0 instead of dividing by zero."
    assert WordTokenizer(TEXT).unk_rate("the dog sat.") == pytest.approx(0.25), "with min_freq=1 only 'dog' is unknown: 1 of 4."


def test_higher_min_freq_never_lowers_the_unk_rate():
    corpus = "a b a c a b d e a b c " * 3 + "f g"
    held = "a b c d e f g h"
    rates = [WordTokenizer(corpus, min_freq=m).unk_rate(held) for m in (1, 2, 4, 7, 13)]
    assert rates == sorted(rates), f"rates {rates}: a stricter min_freq keeps fewer words, so the unknown rate can only grow."
