import pydoc_data.topics as _topics

from solution import BPETokenizer, train_bpe

RAW = "\n\n".join(_topics.topics[k] for k in sorted(_topics.topics))
TEXT = RAW.encode("ascii", "ignore").decode("ascii")[:20_000]       # the chapter's corpus, sliced
TRAIN, HELD = TEXT[:15_000], TEXT[15_000:]


def test_merges_on_a_small_corpus_with_ties():
    got = train_bpe("low low low lower newest newest widest", 6)
    want = [("o", "w"), ("l", "ow"), ("s", "t"), ("e", "st"), (" ", "low"), ("w", "est")]
    assert got == want, (
        f"got {got}. Count pairs weighted by word frequency, recount after every merge, and break ties with "
        "max(pairs, key=lambda p: (pairs[p], p)): ('o', 'w') and ('l', 'o') are tied at 4 and 'o' > 'l'.")


def test_stops_early_when_no_pair_is_left():
    assert train_bpe("a b", 5) == [(" ", "b")], "after merging ' ' and 'b' every word is one symbol: stop instead of failing."
    assert train_bpe("", 3) == [], "an empty text has no pairs: no merges."


def test_merges_are_applied_in_learned_order():
    tok = BPETokenizer(["a", "b", "c"], [("b", "c"), ("a", "b")])
    assert tok.itos == ["a", "b", "c", "bc", "ab"], "itos = base characters, then a + b for each merge in order."
    assert tok.encode("abc") == [0, 3], (
        f"got {tok.encode('abc')}. (b, c) was learned FIRST, so it is applied first: 'a' + 'bc', not 'ab' + 'c'.")


def test_round_trip_is_lossless_on_training_and_new_text():
    base = sorted(set(TEXT))
    tok = BPETokenizer(base, train_bpe(TRAIN, 60))
    for name, s in (("training", TRAIN[:3000]), ("held-out", HELD)):
        ids = tok.encode(s)
        assert all(isinstance(i, int) for i in ids), "encode must return int ids."
        assert tok.decode(ids) == s, f"decode(encode(s)) != s on the {name} text: a merge dropped or duplicated a symbol."


def test_merges_compress_and_more_merges_never_give_more_tokens():
    base = sorted(set(TEXT))
    merges = train_bpe(TRAIN, 80)
    assert len(merges) == 80, f"expected 80 merges on 15,000 characters, got {len(merges)}."
    counts = [len(BPETokenizer(base, merges[:n]).encode(TRAIN)) for n in (0, 10, 40, 80)]
    assert counts[0] == len(TRAIN), "with no merges every character is one token."
    assert counts == sorted(counts, reverse=True) and counts[-1] < counts[0], (
        f"token counts for 0, 10, 40, 80 merges: {counts}. On the training text each extra merge can only glue symbols together.")
    assert counts[-1] < 0.75 * len(TRAIN), f"80 merges should save more than a quarter of the tokens; got {counts[-1]} for {len(TRAIN)} chars."
