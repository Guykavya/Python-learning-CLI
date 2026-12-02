import math

import numpy as np

from solution import cooccurrence, nearest, ppmi

SENTENCES = ["the cat drinks milk", "the dog drinks milk", "my cat eats fish", "my dog eats meat",
             "the king rules the land", "the queen rules the land"]


def test_counts_on_a_tiny_sentence():
    vocab, C = cooccurrence(["a b a"], window=1)
    assert vocab == ["a", "b"], "vocab is the sorted list of distinct words."
    assert np.asarray(C).tolist() == [[0, 2], [2, 0]], f"got {np.asarray(C).tolist()}: each 'a' has 'b' next to it once, and 'b' sees both a's."
    _, C2 = cooccurrence(["a b a"], window=2)
    assert np.asarray(C2).tolist() == [[2, 2], [2, 0]], (
        f"got {np.asarray(C2).tolist()}: with window 2 each 'a' also sees the other 'a' (2 positions away). Never count a position with itself.")


def test_counts_stay_inside_each_sentence_and_are_symmetric():
    vocab, C = cooccurrence(SENTENCES)
    C = np.asarray(C)
    assert C.shape == (13, 13), f"13 distinct words, so C is (13, 13); got {C.shape}."
    assert (C == C.T).all(), "with a symmetric window the count matrix must be symmetric."
    i = vocab.index
    assert C[i("milk"), i("my")] == 0, "'milk' ends one sentence and 'my' starts the next: never count across sentences."
    assert C[i("the"), i("land")] == 2 and C[i("rules"), i("the")] == 2, "check the counts for 'the land' and 'rules the' (window 1)."
    assert C.sum() == 2 * sum(len(s.split()) - 1 for s in SENTENCES), "with window 1 every adjacent pair is counted twice (once from each side)."


def test_ppmi_values():
    got = np.asarray(ppmi(np.array([[0, 2], [2, 0]])), dtype=float)
    assert np.allclose(got, [[0, math.log(2)], [math.log(2), 0]]), f"got {got.tolist()}: P(a,b) = 0.5, P(a) P(b) = 0.25, so PMI = log 2; zero counts give 0."
    got2 = np.asarray(ppmi(np.array([[4, 1], [1, 4]])), dtype=float)
    assert np.allclose(got2, [[math.log(1.6), 0], [0, math.log(1.6)]]), (
        f"got {got2.tolist()}: PMI of the diagonal is log(0.4 / 0.25); off-diagonal log(0.1 / 0.25) < 0 is clipped to 0.")
    full = np.asarray(ppmi(cooccurrence(SENTENCES)[1]), dtype=float)
    assert np.isfinite(full).all() and (full >= 0).all(), "PPMI must be finite and never negative (no -inf, no nan)."


def test_nearest_neighbours_are_the_words_with_the_same_contexts():
    vocab, C = cooccurrence(SENTENCES)
    M = ppmi(C)
    for word, want in (("cat", "dog"), ("dog", "cat"), ("king", "queen"), ("fish", "meat")):
        got = nearest(word, vocab, M)
        assert got == [want], f"nearest('{word}') = {got}, expected ['{want}']: they have exactly the same neighbours, so cosine 1."
    two = nearest("cat", vocab, M, k=2)
    assert len(two) == 2 and two[0] == "dog" and "cat" not in two, "k=2 returns two words, best first, never the word itself."


def test_nearest_uses_cosine_not_the_dot_product():
    vocab = ["a", "b", "c"]
    M = np.array([[1.0, 0.0], [10.0, 10.0], [0.5, 0.01]])
    assert nearest("a", vocab, M) == ["c"], "cosine ignores the length of the rows: 'c' points the same way as 'a'; 'b' is only longer."
