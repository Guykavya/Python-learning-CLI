## Approach

The ledger separates **what was asked** (one request) from **what was billed** (several model calls). Summing the calls per request makes repair-heavy prompts and expensive users visible; the per-day view is what a budget review or an invoice from the provider is compared with.

## Code

```python
class Ledger:
    """One row per request; every billed model call of the request counts."""

    def __init__(self, prices):
        self.prices = prices
        self.rows = []
        self._ids = set()

    def record(self, request_id, user, day, model, calls):
        if request_id in self._ids:
            raise ValueError(f"request {request_id!r} is already in the ledger")
        if model not in self.prices:
            raise ValueError(f"no price for model {model!r}")
        p_in, p_out = self.prices[model]
        n_in = sum(i for i, _ in calls)
        n_out = sum(o for _, o in calls)
        row = {"request_id": request_id, "user": user, "day": day, "model": model, "attempts": len(calls),
               "input_tokens": n_in, "output_tokens": n_out, "cost": (n_in * p_in + n_out * p_out) / 1e6}
        self._ids.add(request_id)
        self.rows.append(row)
        return row

    def by_user(self, day):
        totals = {}
        for r in self.rows:
            if r["day"] == day:
                totals[r["user"]] = totals.get(r["user"], 0.0) + r["cost"]
        return dict(sorted(totals.items(), key=lambda kv: -kv[1]))

    def total(self, day=None):
        return sum(r["cost"] for r in self.rows if day is None or r["day"] == day)
```

## Cost

`O(calls)` per record; `O(rows)` per summary.

## Another way

The chapter's table: a clean request 415 + 45 tokens ($0.00064), one with a repair 922 + 90 ($0.00137, 2.1 times), and a rate-limited one with 2 HTTP calls but only 1 billed model call. Track both numbers: HTTP calls show reliability, model calls show cost. In production, write the rows to a database with the prompt version and latency, and compare the total with the provider's own usage report.
