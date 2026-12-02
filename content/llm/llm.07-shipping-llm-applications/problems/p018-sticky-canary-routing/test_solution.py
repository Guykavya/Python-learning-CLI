import hashlib

import pytest
from solution import ModelRouter, sticky_bucket

OLD, NEW = "chat@2025-01-15", "chat@2025-06-10"
USERS = [f"user{i}" for i in range(10000)]


def expected_bucket(user, salt="canary"):
    return int(hashlib.sha256((salt + user).encode("utf-8")).hexdigest(), 16) % 100


def test_sticky_bucket_is_a_stable_hash_in_0_to_99():
    assert [sticky_bucket(u) for u in ("user1", "user2", "ana@example.com")] == [35, 54, 38], (
        "sticky_bucket = int(sha256((salt + user_id).encode()).hexdigest(), 16) % 100 with the default salt 'canary': user1 -> 35, user2 -> 54, ana@example.com -> 38.")
    assert all(0 <= sticky_bucket(u) <= 99 for u in USERS[:500]), "buckets are 0..99."
    assert all(sticky_bucket(u) == expected_bucket(u) for u in USERS[:200]) and sticky_bucket("x") == sticky_bucket("x"), "same input, same bucket, in every process (never Python's hash())."


def test_the_salt_reshuffles_the_users():
    moved = sum(sticky_bucket(u, "experiment-2") != sticky_bucket(u) for u in USERS[:1000])
    assert moved > 900, "with another salt the same users get other buckets (about 99 % of them change)."
    assert sticky_bucket("user1", "other") == expected_bucket("user1", "other"), "the bucket of a user with another salt must match the salted hash: expected_bucket(user, salt)."


def test_without_a_canary_everyone_gets_the_stable_model():
    router = ModelRouter(OLD)
    assert router.stable == OLD and router.canary is None and router.percent == 0, "a new router has the stable model, no canary and 0 percent."
    assert {router.model_for(u) for u in USERS[:300]} == {OLD}, "without a canary every user must get the stable model."


def test_a_user_never_flips_while_the_percentage_is_unchanged():
    router = ModelRouter(OLD)
    router.start_canary(NEW, 30)
    first = {u: router.model_for(u) for u in USERS[:2000]}
    for _ in range(3):
        assert {u: router.model_for(u) for u in USERS[:2000]} == first, "sticky: asking again (any number of times, in any order) gives the same model for the same user."
    assert set(first.values()) == {OLD, NEW}, "30 % of 2,000 users: both models are in use."
    assert all(first[u] == (NEW if expected_bucket(u) < 30 else OLD) for u in USERS[:2000]), "a user gets the canary exactly when bucket < percent."


@pytest.mark.parametrize("percent", [1, 5, 10, 25, 50, 75, 99])
def test_the_split_is_within_two_points_of_the_target(percent):
    router = ModelRouter(OLD)
    router.start_canary(NEW, percent)
    share = sum(router.model_for(u) == NEW for u in USERS) / len(USERS)
    assert abs(share - percent / 100) <= 0.02, f"a {percent} % canary reached {share:.1%} of 10,000 users: it must be within 2 points (hash the user id; use `bucket < percent`)."


def test_the_extremes_zero_and_one_hundred_percent():
    router = ModelRouter(OLD)
    router.start_canary(NEW, 0)
    assert {router.model_for(u) for u in USERS[:500]} == {OLD}, "0 % canary: nobody."
    router.start_canary(NEW, 100)
    assert {router.model_for(u) for u in USERS[:500]} == {NEW}, "100 %: everybody."


def test_raising_the_percentage_only_adds_users():
    router = ModelRouter(OLD)
    router.start_canary(NEW, 10)
    in_10 = {u for u in USERS[:3000] if router.model_for(u) == NEW}
    router.start_canary(NEW, 25)
    in_25 = {u for u in USERS[:3000] if router.model_for(u) == NEW}
    assert in_10 < in_25, "everyone who had the candidate at 10 % must still have it at 25 % (a user who moves back and forth would see answers flip while you watch the rollout)."


def test_rollback_puts_everybody_back_on_the_stable_model():
    router = ModelRouter(OLD)
    router.start_canary(NEW, 50)
    router.rollback()
    assert router.canary is None and router.percent == 0 and router.stable == OLD, "rollback clears the canary and the percentage; the stable model does not change."
    assert {router.model_for(u) for u in USERS[:500]} == {OLD}, "after rollback every user must get the stable model."
    router.rollback()                                                      # harmless when nothing is running
    assert router.stable == OLD, "calling rollback when no canary runs must change nothing: the stable model stays."


def test_promote_makes_the_candidate_the_stable_model():
    router = ModelRouter(OLD)
    router.start_canary(NEW, 20)
    router.promote()
    assert router.stable == NEW and router.canary is None and router.percent == 0, "promote: the canary becomes stable and the canary slot is empty."
    assert {router.model_for(u) for u in USERS[:500]} == {NEW}, "after the promotion everybody gets the new model."
    with pytest.raises(ValueError):
        router.promote()


def test_starting_a_new_canary_replaces_the_old_one():
    router = ModelRouter(OLD)
    router.start_canary(NEW, 10)
    router.start_canary("chat@2025-09-01", 40)
    assert router.canary == "chat@2025-09-01" and router.percent == 40, "starting a new canary replaces the old canary and its percentage."


@pytest.mark.parametrize("model, percent", [(NEW, -1), (NEW, 101), (NEW, 12.5), (NEW, "20"), (NEW, True), (OLD, 10)])
def test_bad_canaries_are_refused(model, percent):
    router = ModelRouter(OLD)
    with pytest.raises(ValueError):
        router.start_canary(model, percent)
    assert router.canary is None, "a refused start must change nothing."


def test_two_routers_with_different_salts_split_independently():
    a, b = ModelRouter(OLD, salt="exp-a"), ModelRouter(OLD, salt="exp-b")
    a.start_canary(NEW, 20)
    b.start_canary(NEW, 20)
    both = sum(a.model_for(u) == NEW and b.model_for(u) == NEW for u in USERS)
    assert 0.02 < both / len(USERS) < 0.07, "independent 20 % experiments overlap in about 4 % of users (not 20 %, which would mean the salt is ignored)."
