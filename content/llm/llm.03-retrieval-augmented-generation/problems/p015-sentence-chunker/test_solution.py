from solution import chunk_sentences, split_sentences

TEXT = "A one. B two. C three. D four."
POLICY = ("Items marked Final Sale cannot be returned. Return shipping is free for defective items; for any other return "
          "the customer pays a $6.95 shipping label.")


def test_the_example():
    assert chunk_sentences(TEXT, 13) == ["A one. B two.", "C three.", "D four."], "a chunk may be exactly max_chars long (13)."
    assert chunk_sentences(TEXT, 13, overlap_sentences=1) == ["A one. B two.", "B two. C three.", "C three. D four."], "keep the last sentence of the closed chunk."


def test_never_cuts_a_sentence():
    for max_chars in (20, 50, 100, 400):
        chunks = chunk_sentences(POLICY, max_chars)
        sentences = split_sentences(POLICY)
        assert all(any(c == " ".join(sentences[i:j]) for i in range(len(sentences)) for j in range(i + 1, len(sentences) + 1)) for c in chunks), \
            f"max_chars {max_chars}: every chunk must be whole sentences: {chunks}"
        assert " ".join(chunks) == POLICY, "without overlap, the chunks joined give back the text."


def test_a_long_sentence_is_its_own_chunk():
    out = chunk_sentences(POLICY, 50)
    assert out == split_sentences(POLICY), "each sentence is longer than 50 characters: one chunk each, never cut."


def test_empty_text():
    assert chunk_sentences("", 100) == [], "Empty text must give an empty list, not ['']."
