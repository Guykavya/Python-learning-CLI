import time

from solution import _norm, count_overlap, leaked_texts


def test_norm():
    assert _norm("  Hello \t World\n") == "hello world", "lower-case and collapse ALL whitespace (tabs, new lines) to one space."
    assert _norm("a   b    c") == "a b c", "runs of any length must collapse to one space."


def test_count_overlap_example():
    assert count_overlap(["Hello  World", "x"], ["hello world", "y", "HELLO world "]) == 2, (
        "both 'hello world' and 'HELLO world ' match 'Hello  World' after normalisation; every occurrence counts.")


def test_no_overlap():
    assert count_overlap(["a good film"], ["a bad film", "good film"]) == 0, "only whole normalised texts match, not parts."


def test_leaked_texts_distinct_and_sorted():
    train = ["The End", "b  b", "zz top", "unused"]
    other = ["zz TOP", "the end", "THE  END", "b b", "new"]
    assert leaked_texts(train, other) == ["b b", "the end", "zz top"], "list each leaked normalised text ONCE, sorted."
    assert count_overlap(train, other) == 4, "count_overlap counts every leaked row of other_texts: 4 here."


def test_fast_enough_for_real_sizes():
    train = [f"review {i} was fine" for i in range(20000)]
    other = [f"review {i} WAS fine" for i in range(0, 40000, 2)]
    t0 = time.time()
    n = count_overlap(train, other)
    assert n == 10000, "half of the other texts are in the training set."
    assert time.time() - t0 < 2.0, "too slow: put the normalised training texts in a set, not a list."
