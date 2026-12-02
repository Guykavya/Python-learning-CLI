import pytest

from solution import BudgetExceeded, TokenBudget

DAY = "2025-03-01"


def test_the_chapter_sequence():
    b = TokenBudget(1000)
    out = []
    for user, tokens in [("ann", 600), ("ann", 300), ("ann", 200), ("bob", 900)]:
        try:
            b.check(user, DAY, tokens)
            b.record(user, DAY, tokens)
            out.append((user, "ok", b.remaining(user, DAY)))
        except BudgetExceeded:
            out.append((user, "refused", b.remaining(user, DAY)))
    assert out == [("ann", "ok", 400), ("ann", "ok", 100), ("ann", "refused", 100), ("bob", "ok", 100)], f"got {out}"


def test_reaching_the_limit_exactly_is_allowed():
    b = TokenBudget(100)
    b.check("ann", DAY, 100)
    b.record("ann", DAY, 100)
    assert b.remaining("ann", DAY) == 0, "Using exactly the limit is allowed: remaining must be 0 after recording 100 of 100."
    with pytest.raises(BudgetExceeded):
        b.check("ann", DAY, 1)


def test_users_and_days_are_independent():
    b = TokenBudget(100)
    b.record("ann", DAY, 100)
    assert b.remaining("bob", DAY) == 100 and b.remaining("ann", "2025-03-02") == 100, "Budgets must be separate per user and per day: another user or another day starts with the full limit."
    b.check("ann", "2025-03-02", 100)


def test_record_the_real_usage_not_the_estimate():
    b = TokenBudget(1000)
    assert b.run("ann", DAY, 500, lambda: ("reply", 120)) == "reply", "run must return the value that the function returned (the reply), not the token count."
    assert b.remaining("ann", DAY) == 880, "record what the call really used (120), not the worst-case estimate (500)."


def test_a_refused_call_is_never_made():
    b = TokenBudget(100)
    calls = []
    with pytest.raises(BudgetExceeded):
        b.run("ann", DAY, 101, lambda: calls.append(1) or ("x", 1))
    assert calls == [] and b.remaining("ann", DAY) == 100, "check BEFORE calling: no call, no cost."


class ProviderFailed(Exception):
    def __init__(self, tokens_billed):
        super().__init__("the model's output was invalid after repairs")
        self.tokens_billed = tokens_billed


def test_a_failed_call_still_records_what_was_billed():
    b = TokenBudget(1000)

    def failing():
        raise ProviderFailed(tokens_billed=300)

    with pytest.raises(ProviderFailed):
        b.run("ann", DAY, 400, failing)
    assert b.remaining("ann", DAY) == 700, "the provider billed 300 tokens for the failed attempts: they count."

    def broken():
        raise RuntimeError("no tokens attribute")

    with pytest.raises(RuntimeError):
        b.run("ann", DAY, 10, broken)
    assert b.remaining("ann", DAY) == 700, "An error that carries no tokens attribute must record nothing: remaining stays 700."


def test_negative_numbers_are_rejected():
    b = TokenBudget(10)
    with pytest.raises(ValueError):
        b.check("ann", DAY, -1)
    with pytest.raises(ValueError):
        b.record("ann", DAY, -5)
