from transformers import PreTrainedTokenizerBase

from solution import make_tokenizer

WORDS = ["good", "bad", "film", "not"]


def test_special_token_ids():
    tok = make_tokenizer(WORDS)
    assert isinstance(tok, PreTrainedTokenizerBase), "return a transformers tokeniser (BertTokenizer(vocab=..., do_lower_case=True))."
    got = (tok.pad_token_id, tok.unk_token_id, tok.cls_token_id, tok.sep_token_id, tok.mask_token_id)
    assert got == (0, 1, 2, 3, 4), f"special ids {got}: put [PAD], [UNK], [CLS], [SEP], [MASK] first, in that order."


def test_words_get_ids_from_5_in_order():
    tok = make_tokenizer(WORDS)
    assert tok("good bad film not")["input_ids"] == [2, 5, 6, 7, 8, 3], "words take ids 5, 6, 7, ... in the given order, between [CLS] and [SEP]."
    assert len(tok) == 9, f"len(tok) = {len(tok)}: 5 special tokens + 4 words."


def test_lower_case_and_unknown():
    tok = make_tokenizer(WORDS)
    assert tok("Good FILM")["input_ids"] == [2, 5, 7, 3], "the tokeniser must lower-case the text (do_lower_case=True)."
    assert tok("a good film")["input_ids"] == [2, 1, 5, 7, 3], "an unknown word must become [UNK] = 1."


def test_repeated_and_capitalised_words_are_kept_once():
    tok = make_tokenizer(["good", "Good", "film", "good", "Bad"])
    assert len(tok) == 8, f"len(tok) = {len(tok)}: 'good' (any case) must appear once, so 5 + 3 tokens."
    assert tok("good film bad")["input_ids"] == [2, 5, 6, 7, 3], (
        "a repeated word keeps its FIRST id and there are no gaps: lower-case first, then skip words already in the list.")


def test_padding_and_mask():
    tok = make_tokenizer(WORDS)
    enc = tok(["good", "bad bad film"], padding=True)
    assert enc["input_ids"] == [[2, 5, 3, 0, 0], [2, 6, 6, 7, 3]], "padding=True pads each row with [PAD] = 0 to the longest row."
    assert enc["attention_mask"] == [[1, 1, 1, 0, 0], [1, 1, 1, 1, 1]], "the mask is 1 on real tokens and 0 on padding."


def test_truncation_keeps_cls_and_sep():
    tok = make_tokenizer(WORDS)
    ids = tok("good bad film not good bad", truncation=True, max_length=5)["input_ids"]
    assert ids == [2, 5, 6, 7, 3], f"truncation to 5 must keep [CLS] first and [SEP] last, got {ids}."
