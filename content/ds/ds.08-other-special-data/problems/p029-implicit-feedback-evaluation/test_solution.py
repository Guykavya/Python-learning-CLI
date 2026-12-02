import numpy as np

from solution import cold_hit_rate, hit_rate_at_k

SEEN = np.zeros((4, 6), dtype=bool)
SEEN[0, [0, 1]] = True
SEEN[2, 0] = True
SEEN[3, [0, 1, 2, 3]] = True
SCORES = np.tile([0.9, 0.8, 0.7, 0.6, 0.5, 0.4], (4, 1))
TEST = {0: {2}, 1: {5}, 2: {1}, 3: {4}}


def test_the_small_example():
    assert hit_rate_at_k(SCORES, SEEN, TEST, 2) == 0.75, "top-2 of the UNSEEN items: user 0 [2, 3] hit, user 1 [0, 1] miss, user 2 [1, 2] hit, user 3 [4, 5] hit."
    assert abs(cold_hit_rate(SCORES, SEEN, TEST, 2) - 2 / 3) < 1e-12, "only users 0, 1, 2 have at most 3 training interactions."


def test_the_seen_items_cannot_be_hits():
    assert hit_rate_at_k(SCORES, SEEN, {0: {0}}, 3) == 0.0, "item 0 is seen by user 0: it can never be recommended, so it can never be a hit."
    assert hit_rate_at_k(SCORES, SEEN, {1: {0}}, 1) == 1.0, "user 1 has seen nothing: item 0 is the top item."


def test_ties_go_to_the_smaller_item_id_and_k_matters():
    flat = np.zeros((4, 6))
    assert hit_rate_at_k(flat, SEEN, {1: {1}}, 2) == 1.0 and hit_rate_at_k(flat, SEEN, {1: {2}}, 2) == 0.0, "equal scores: the smaller item id comes first."
    assert hit_rate_at_k(SCORES, SEEN, TEST, 6) > hit_rate_at_k(SCORES, SEEN, TEST, 1), "a longer list can only find more."
    assert hit_rate_at_k(SCORES, SEEN, {1: {5}}, 6) == 1.0, "an item held out for the user must be found when k covers the whole list: hit rate 1.0, and the seen items are not recommended."


def test_users_without_held_out_items_and_empty_cases():
    assert hit_rate_at_k(SCORES, SEEN, {0: set(), 1: {0}}, 1) == 1.0, "a user with no held-out item is skipped, not counted as a miss."
    assert hit_rate_at_k(SCORES, SEEN, {}, 3) == 0.0, "with no test data at all the hit rate is 0.0, not an error."
    assert cold_hit_rate(SCORES, SEEN, TEST, 2, max_train=0) == 0.0, "max_train=0: only user 1 qualifies (no training interactions) and misses."
    assert cold_hit_rate(SCORES, SEEN, TEST, 2, max_train=4) == hit_rate_at_k(SCORES, SEEN, TEST, 2), "with a large enough max_train every user is 'cold'."


def test_random_scores_on_a_bigger_matrix():
    rng = np.random.default_rng(0)
    n_u, n_i = 200, 50
    seen = rng.random((n_u, n_i)) < 0.1
    test = {u: {int(i) for i in rng.choice(np.flatnonzero(~seen[u]), 3, replace=False)} for u in range(n_u)}
    rate = hit_rate_at_k(rng.random((n_u, n_i)), seen, test, 10)
    assert 0.35 < rate < 0.65, f"random scores find about 1 - C(n-3, k)/C(n, k) of the users (about 0.5 here), got {rate:.2f}."
