import math

import numpy as np
import pytest

from solution import ngram_val_loss


def test_bigram_by_hand():
    got = ngram_val_loss([0, 1, 0, 1, 0, 2], [0, 1, 2, 2], n=2, k=1.0, V=3)
    want = -(math.log(3 / 6) + math.log(1 / 5) + math.log(1 / 3)) / 3
    assert got == pytest.approx(want, abs=1e-12), (
        f"got {got}, want {want:.6f}: p(1|0) = (2+1)/(3+3), p(2|1) = (0+1)/(2+3), p(2|2) = 1/3 (context 2 never seen in train).")


def test_unseen_context_falls_back_to_uniform():
    got = ngram_val_loss([0, 0, 0, 0], [3, 1, 2], n=2, k=0.1, V=5)
    assert got == pytest.approx(math.log(5), abs=1e-12), (
        "contexts 3 and 1 never occur in train, so both counts are 0 and p = k / (k V) = 1/V: the loss is ln V.")


def test_trigram_by_hand():
    got = ngram_val_loss([0, 1, 2, 0, 1, 2], [0, 1, 2, 1, 1], n=3, k=0.5, V=3)
    want = -(math.log(2.5 / 3.5) + math.log(0.5 / 2.5) + math.log(0.5 / 1.5)) / 3
    assert got == pytest.approx(want, abs=1e-12), (
        f"got {got}, want {want:.6f}. Contexts of length 2: (0,1) seen twice, (1,2) once (the final (1,2) has no next token), (2,1) never.")


def test_unigram_ignores_the_context():
    train = [0, 0, 1, 2]
    got = ngram_val_loss(train, [0, 2], n=1, k=1.0, V=3)
    want = -(math.log((2 + 1) / (4 + 3)) + math.log((1 + 1) / (4 + 3))) / 2
    assert got == pytest.approx(want, abs=1e-12), "for n = 1 the context is empty: count(context) = len(train), and every val token is scored."


def test_accepts_arrays_and_returns_a_float():
    a = ngram_val_loss(np.array([0, 1, 0, 1, 0, 2]), np.array([0, 1, 2, 2]), 2, 1.0, 3)
    assert isinstance(a, float), "return a plain Python float."
    assert a == pytest.approx(ngram_val_loss([0, 1, 0, 1, 0, 2], [0, 1, 2, 2], 2, 1.0, 3)), "NumPy arrays must give the same result as lists."


def test_more_smoothing_moves_towards_uniform():
    rng = np.random.default_rng(0)
    train = rng.integers(0, 4, 400).tolist()
    val = rng.integers(0, 4, 100).tolist()
    big = ngram_val_loss(train, val, 2, 1e6, 4)
    assert big == pytest.approx(math.log(4), abs=1e-3), "with a huge k every probability tends to 1/V: the loss tends to ln V."
