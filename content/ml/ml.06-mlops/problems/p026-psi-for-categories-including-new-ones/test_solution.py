import math

import numpy as np
import pytest

from solution import psi_categorical


def formula(p, q):
    return sum((b - a) * math.log(b / a) for a, b in zip(p, q))


def test_identical_shares_give_zero():
    ref = {"a": 0.5, "b": 0.3, "c": 0.2}
    assert abs(psi_categorical(ref, ["a"] * 5 + ["b"] * 3 + ["c"] * 2)) < 1e-12, "A window with the reference's own shares must give 0."


def test_a_hand_checked_case():
    ref = {"basic": 0.5, "standard": 0.35, "premium": 0.15}
    cur = ["basic"] * 40 + ["standard"] * 35 + ["premium"] * 25
    expected = formula([0.5, 0.35, 0.15], [0.40, 0.35, 0.25])
    assert abs(psi_categorical(ref, cur) - expected) < 1e-9, f"Expected {expected:.6f} (about 0.0734): 0.1*0.2231 + 0 + 0.1*0.5108."


def test_a_new_category_is_counted_not_dropped():
    ref = {"a": 0.5, "b": 0.5}
    cur = ["a"] * 6 + ["b"] * 2 + ["c"] * 2
    expected = formula([0.5, 0.5, 1e-4], [0.6, 0.2, 0.2])
    got = psi_categorical(ref, cur)
    assert abs(got - expected) < 1e-9, f"The unseen category 'c' (20% of the window, 0 in the reference) must be a bin with reference share eps: expected {expected:.4f}, got {got:.4f}."
    assert got > 1.5, "A brand-new category with a fifth of the traffic is a major shift."


def test_a_category_that_disappears_is_counted_too():
    ref = {"a": 0.5, "b": 0.5}
    expected = formula([0.5, 0.5], [1.0, 1e-4])
    assert abs(psi_categorical(ref, ["a"] * 10) - expected) < 1e-9, f"'b' vanished: its current share is clipped to eps, expected {expected:.4f}."


def test_eps_is_used_and_the_result_is_finite():
    ref = {"a": 0.5, "b": 0.5}
    cur = ["a"] * 9 + ["z"]
    got2, got4 = psi_categorical(ref, cur, eps=1e-2), psi_categorical(ref, cur, eps=1e-4)
    assert np.isfinite([got2, got4]).all() and got2 != got4, "eps is a parameter, and the empty reference bin of 'z' must never give inf or nan."
    assert abs(got2 - formula([0.5, 0.5, 1e-2], [0.9, 1e-2, 0.1])) < 1e-9, "With eps=1e-2: 'b' is clipped in the window and 'z' in the reference, both to 0.01."


def test_a_numpy_array_works_like_a_list():
    ref = {"a": 0.5, "b": 0.5}
    values = ["a", "b", "b", "b"]
    assert abs(psi_categorical(ref, np.array(values)) - psi_categorical(ref, values)) < 1e-12, "cur_values may be a NumPy array."


def test_an_empty_window_is_an_error():
    with pytest.raises(ValueError):
        psi_categorical({"a": 1.0}, [])


def test_the_order_of_the_window_does_not_matter():
    ref = {"a": 0.2, "b": 0.8}
    cur = ["a", "b", "b", "a", "b", "b", "b", "b", "a", "b"]
    assert abs(psi_categorical(ref, cur) - psi_categorical(ref, sorted(cur))) < 1e-12, "Only the shares count, not the order of the values."
