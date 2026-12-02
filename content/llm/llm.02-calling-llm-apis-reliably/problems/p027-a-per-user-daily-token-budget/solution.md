## Approach

The estimate protects the budget before any money is spent (a conservative worst case: prompt plus the full reply cap); the recorded real usage keeps the numbers honest afterwards. A failed request is not free: the repair loop of p021 may have made three billed calls before giving up, so the failure path records them too.

## Code

```python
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
```

## Cost

`O(1)` per operation.

## Another way

In a real service the counters live in a shared store (a database or Redis with an expiry at the end of the day), and `check` plus the later `record` should be done atomically or with a reservation, so that two simultaneous requests cannot both pass the check. The chapter's API turns `BudgetExceeded` into an HTTP 429 with the code `budget_exceeded`.
