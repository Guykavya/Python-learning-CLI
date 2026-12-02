from collections import defaultdict


class BudgetExceeded(Exception):
    pass


class TokenBudget:
    """A daily token allowance per user: check() before the call with an estimate, record() after with the real usage."""

    def __init__(self, daily_limit):
        self.daily_limit = daily_limit
        self.used = defaultdict(int)

    def check(self, user, day, estimated):
        if estimated < 0:
            raise ValueError("estimated tokens must not be negative")
        if self.used[(user, day)] + estimated > self.daily_limit:
            raise BudgetExceeded(f"{user} would use {self.used[(user, day)] + estimated} tokens on {day}; the limit is {self.daily_limit}")

    def record(self, user, day, tokens):
        if tokens < 0:
            raise ValueError("tokens must not be negative")
        self.used[(user, day)] += tokens

    def remaining(self, user, day):
        return max(0, self.daily_limit - self.used[(user, day)])

    def run(self, user, day, estimated, call):
        self.check(user, day, estimated)
        try:
            result, tokens = call()
        except Exception as exc:
            self.record(user, day, getattr(exc, "tokens_billed", 0))
            raise
        self.record(user, day, tokens)
        return result
