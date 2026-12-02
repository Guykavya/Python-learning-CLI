import pytest

from solution import CharTokenizer


def test_vocabulary_is_specials_then_sorted_characters():
    tok = CharTokenizer("hello world")
    assert tok.itos == ["<pad>", "<unk>", " ", "d", "e", "h", "l", "o", "r", "w"], (
        f"got itos = {tok.itos}. Expected '<pad>', '<unk>', then the DISTINCT characters, SORTED.")
    assert len(tok) == 10, "len(tok) is the number of symbols in itos, including the two special ones."
    assert all(tok.stoi[s] == i for i, s in enumerate(tok.itos)), "stoi must be the exact inverse of itos."


def test_sorted_order_does_not_depend_on_first_appearance():
    a, b = CharTokenizer("cab"), CharTokenizer("bca")
    assert a.itos == b.itos, "the same characters in a different order must give the same vocabulary: sort them."


def test_encode_decode_round_trip():
    text = "def f(x):\n    return x * 2\n"
    tok = CharTokenizer(text)
    ids = tok.encode(text)
    assert isinstance(ids, list) and all(isinstance(i, int) for i in ids), "encode must return a list of int ids."
    assert len(ids) == len(text), "one id per character."
    assert tok.decode(ids) == text, "decode(encode(s)) must give s back for text made of known characters."
    assert CharTokenizer("hello world").encode("hold") == [5, 7, 6, 3], "check the ids: h=5, o=7, l=6, d=3 in the sorted vocabulary."


def test_unknown_characters_become_unk_and_vanish_on_decode():
    tok = CharTokenizer("hello world")
    assert tok.encode("hi!") == [5, 1, 1], "an unseen character must map to id 1 (<unk>), not raise and not be skipped."
    assert tok.decode([5, 1, 0, 7]) == "ho", "decode must drop the special ids 0 (<pad>) and 1 (<unk>)."


def test_strict_mode_raises_keyerror_naming_the_character():
    tok = CharTokenizer("hello world")
    with pytest.raises(KeyError) as e:
        tok.encode("heldé", strict=True)
    assert "é" in str(e.value), "the KeyError message must name the unknown character, so the user knows what to fix."
    assert tok.encode("held", strict=True) == [5, 4, 6, 3], "strict mode must still encode known text normally."
