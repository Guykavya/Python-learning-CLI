import numpy as np
import pytest

from solution import n_params


def test_small_network():
    got = n_params([2, 8, 1])
    assert got != 34, "got 34: you gave each layer one bias per INPUT (2 + 8). A bias belongs to each OUTPUT unit: 8 + 1."
    assert got != 24, "got 24: you counted only the weights. Each layer also has a bias vector of size b (its number of outputs)."
    assert got == 33, f"[2, 8, 1] has (2*8 + 8) + (8*1 + 1) = 33 parameters, got {got}."


def test_mnist_sized_network():
    got = n_params([784, 128, 10])
    assert got == 101770, f"[784, 128, 10] has 784*128 + 128 + 128*10 + 10 = 101770 parameters, got {got}."


def test_chapter_networks():
    assert n_params([64, 32, 16, 10]) == 2778, "chapter 2.1 counts 2080 + 528 + 170 = 2778 for [64, 32, 16, 10]: loop over every pair of neighbours."
    assert n_params([784, 128, 64, 10]) == 109386, "chapter 2.1 gives 109386 for [784, 128, 64, 10]."


@pytest.mark.parametrize("sizes", [[5], []])
def test_no_layers(sizes):
    assert n_params(sizes) == 0, f"{sizes} describes no layer (a layer joins two sizes), so the answer is 0."


@pytest.mark.parametrize("sizes", [[3, 4], [10, 1], [1, 1, 1, 1], [7, 3, 9, 2, 5]])
def test_matches_real_arrays(sizes):
    r = np.random.default_rng(0)
    params = [(r.normal(size=(a, b)), np.zeros(b)) for a, b in zip(sizes[:-1], sizes[1:])]
    expected = sum(W.size + b.size for W, b in params)
    got = n_params(sizes)
    assert got == expected, f"{sizes}: the arrays hold {expected} numbers, you returned {got}. Pair each size with the NEXT one."
    assert isinstance(got, int), f"return a Python int, got {type(got).__name__}."
