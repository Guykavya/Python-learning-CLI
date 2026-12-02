import random

import pytest

from solution import top_k, top_p

D = {"cat": 0.4, "dog": 0.3, "mouse": 0.2, "fish": 0.1}


def test_hand_examples():
    for out in (top_k(D, 2), top_p(D, 0.6)):
        assert list(out) == ["cat", "dog"] and out["cat"] == pytest.approx(4 / 7) and out["dog"] == pytest.approx(3 / 7), "keep cat and dog, renormalised by 0.7."
    assert top_k(D, 1) == {"cat": 1.0}, "top_k with k=1 keeps only the best token and renormalises it to probability 1.0."


def test_always_at_least_one_token_and_p_one_keeps_all():
    assert list(top_p(D, 0.01)) == ["cat"], "a tiny p still keeps the most probable token."
    assert list(top_p(D, 1.0)) == ["cat", "dog", "mouse", "fish"], "p = 1.0 keeps everything."
    assert list(top_k(D, 99)) == ["cat", "dog", "mouse", "fish"], "k larger than the vocabulary keeps all."


def test_the_cutoff_is_inclusive_and_float_safe():
    d = {"a": 0.1, "b": 0.2, "c": 0.7}
    assert list(top_p(d, 0.7)) == ["c"], "the first token already reaches 0.7: keep only it."
    d2 = {"a": 0.5, "b": 0.3, "c": 0.2}
    assert list(top_p(d2, 0.8)) == ["a", "b"], "0.5 + 0.3 reaches 0.8 (compare with a small tolerance: 0.5 + 0.3 = 0.8 only up to rounding)."
    d3 = {"x": 0.1, "y": 0.2, "z": 0.7}
    assert list(top_p(d3, 0.9)) == ["z", "y"], "0.7 + 0.2 = 0.8999999999999999 in floating point and must still count as 0.9."


def test_ties_are_broken_by_token_name():
    d = {"b": 0.25, "a": 0.25, "c": 0.25, "d": 0.25}
    assert list(top_k(d, 2)) == ["a", "b"], "equal probabilities: alphabetical order decides who survives."
    assert list(top_p(d, 0.5)) == ["a", "b"], "With equal probabilities top_p must also break ties alphabetically: sort by (-probability, token) and stop once the running sum reaches p."


def slow_top_p(dist, p):
    toks = sorted(dist, key=lambda t: (-dist[t], t))
    for n in range(1, len(toks) + 1):
        if sum(dist[t] for t in toks[:n]) >= p - 1e-9:
            break
    z = sum(dist[t] for t in toks[:n])
    return {t: dist[t] / z for t in toks[:n]}


def test_against_an_obvious_slow_version_on_random_distributions():
    r = random.Random(0)
    for _ in range(200):
        n = r.randint(1, 12)
        w = [r.random() + 0.01 for _ in range(n)]
        d = {f"t{i}": x / sum(w) for i, x in enumerate(w)}
        p = r.choice([0.1, 0.5, 0.75, 0.9, 0.95, 1.0])
        got, want = top_p(d, p), slow_top_p(d, p)
        assert list(got) == list(want) and all(abs(got[t] - want[t]) < 1e-12 for t in got), f"top_p({p}) on {d}"
        assert sum(got.values()) == pytest.approx(1.0) and sum(top_k(d, 3).values()) == pytest.approx(1.0), f"After filtering, the kept probabilities must be renormalised to sum to 1 (top_p p={p}, and top_k 3)."


def test_invalid_arguments():
    for bad in (0, -1):
        with pytest.raises(ValueError):
            top_k(D, bad)
    for bad in (0, -0.1, 1.5):
        with pytest.raises(ValueError):
            top_p(D, bad)


def test_the_input_is_not_changed():
    d = dict(D)
    top_k(d, 2)
    top_p(d, 0.5)
    assert d == D, "top_k and top_p must not change the dictionary you pass in: build a new dict."
