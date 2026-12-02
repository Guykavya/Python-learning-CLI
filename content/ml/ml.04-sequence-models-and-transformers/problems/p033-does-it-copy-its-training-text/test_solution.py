import random

import pytest

from solution import mean_longest_match


def brute(s, train, step, cap):
    vals = []
    for i in range(0, len(s) - cap, step):
        best = max(n for n in range(cap + 1) if s[i:i + n] in train)
        vals.append(best if best >= 5 else 0)
    return sum(vals) / len(vals) if vals else 0.0


def test_small_example_by_hand():
    train = "the cat sat on the mat"
    got = mean_longest_match("the cat sat on a hat ... the dog", train, step=4, cap=10)
    assert isinstance(got, float), "return a Python float."
    assert got == pytest.approx(4.5), f"got {got}: the matches at starts 0, 4, 8, 12, 16, 20 are 10, 10, 7, 0, 0, 0."


def test_no_match_and_no_start():
    assert mean_longest_match("xyz" * 20, "the cat sat on the mat", step=5, cap=10) == 0.0, "nothing matches: 0.0."
    assert mean_longest_match("short", "short text", step=1, cap=10) == 0.0, "no start position (len(s) <= cap): return 0.0, not nan."


def test_copied_text_scores_the_cap():
    train = "".join(random.Random(0).choice("abcdefgh ") for _ in range(400))
    assert mean_longest_match(train[50:250], train, step=7, cap=30) == 30.0, "text copied from train must match up to the cap everywhere."


@pytest.mark.parametrize("seed", range(5))
def test_equals_brute_force(seed):
    rnd = random.Random(seed)
    train = "".join(rnd.choice("abc ") for _ in range(300))
    pieces = [train[j:j + rnd.randint(3, 15)] for j in (rnd.randrange(280) for _ in range(30))]
    s = "".join(p + rnd.choice("xy") for p in pieces)
    for step, cap in ((1, 12), (3, 20), (5, 8)):
        assert mean_longest_match(s, train, step, cap) == pytest.approx(brute(s, train, step, cap)), (
            f"step={step}, cap={cap}: differs from trying every length. Matches below 5 count 0, the cap is a maximum, "
            "starts are range(0, len(s) - cap, step).")
