from solution import bpe_encode, train_bpe

CORPUS = """
a token is a small piece of text. a model reads tokens and writes tokens. the model reads the text token by token.
a long text has many tokens and a short text has few tokens. the cost of a call depends on the number of tokens.
the price of a token is small but a lot of tokens cost a lot. tokens are not words. a word can be one token or many tokens.
the tokenizer splits the text into tokens and the model reads the tokens. a good tokenizer makes the text short.
"""


def test_hand_checked_merges_with_the_tie_rule():
    assert train_bpe("low lower lowest", 4) == [("o", "w"), ("l", "ow"), ("low", "e"), ("t", "_")], \
        "step 1: l+o and o+w both occur 3 times; the larger tuple ('o','w') wins. Step 4: five pairs tie at 1 and ('t','_') is the largest."


def test_the_chapter_merges():
    m = train_bpe(CORPUS, 12)
    assert ["+".join(p) for p in m] == ['t+o', 'k+e', 'to+ke', 'toke+n', 's+_', 'e+_', 't+_', 'a+_', 't+h', 'th+e_', '.+_', 't+e'], "same corpus, same rule, same first twelve merges as the chapter."


def test_the_chapter_token_counts_fall_with_more_merges():
    m = train_bpe(CORPUS, 60)
    s = "the tokenizer reads tokens"
    assert [len(bpe_encode(s, m[:k])) for k in (0, 5, 20, 60)] == [27, 17, 13, 4], "27 characters+markers at 0 merges; 4 tokens at 60."
    assert bpe_encode(s, m) == ["the_", "tokenizer_", "reads_", "tokens_"], "After 60 merges the sentence should encode to its four whole words with end markers: apply the learned merges in the order they were learned."


def test_stops_early_when_nothing_is_left_to_merge():
    assert len(train_bpe("low", 10)) == 3, "'low_' has 4 symbols: only 3 merges are possible, then no pairs remain."
    assert train_bpe("", 5) == [] and train_bpe("low", 0) == [], "With an empty text or zero merges there is nothing to learn: return an empty list instead of failing."


def test_encoding_round_trips_and_unseen_words_split():
    m = train_bpe("low lower lowest", 10)
    toks = bpe_encode("low lowest", m)
    assert "".join(toks) == "low_lowest_", "joining the tokens gives the words with their end markers."
    assert len(bpe_encode("zzz", m)) == 4, "an unseen word falls back to single characters plus the end marker."
    assert bpe_encode("", m) == [], "Encoding an empty string must give an empty list (no end marker for a word that does not exist)."


def test_word_frequency_counts():
    assert train_bpe("ab ab ab cd", 1) == [("b", "_")], "the word ab occurs 3 times: (a,b) and (b,_) both count 3; the larger tuple is ('b','_'). (c,d) counts only 1."
    assert bpe_encode("low lowest", train_bpe("low lower lowest", 4)) == ["low", "_", "lowe", "s", "t_"], "Replay merges in training order: first four merges of this corpus give low, _, lowe, s, t_ for the text."
