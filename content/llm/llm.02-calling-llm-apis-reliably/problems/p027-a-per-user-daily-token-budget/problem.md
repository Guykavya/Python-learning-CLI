# A per-user daily token budget

Chapter section 6.1. A bug, an attacker or one enthusiastic user can spend a month's budget in an afternoon. Enforce a daily allowance per user with the pattern **check before, record after**: refuse a call that would break the limit *before* paying for it, and record the **real** usage afterwards.

Write `BudgetExceeded(Exception)` and `TokenBudget(daily_limit)` with:

- `check(user, day, estimated)`: raise `BudgetExceeded` if `used + estimated > daily_limit` for that `(user, day)` (exactly reaching the limit is allowed); a negative estimate raises `ValueError`;
- `record(user, day, tokens)`: add the real tokens (negative → `ValueError`);
- `remaining(user, day)`: `max(0, daily_limit − used)`;
- `run(user, day, estimated, call)`: the whole pattern for one call. `check` first (if it raises, `call` is **never** invoked); then `result, tokens = call()`; `record(tokens)` and return `result`. If `call()` raises, record the tokens the provider **billed anyway**, read from the exception's attribute `tokens_billed` (0 if it has none), and re-raise the same exception.

Users and days are independent: Ann's usage does not reduce Bob's allowance, and a new day starts at zero.

## Example

```text
limit 1000, day "2025-03-01":  ann +600 ok (400 left);  ann +300 ok (100 left);  ann +200 REFUSED;  bob +900 ok
```
