# A ledger of what each request cost

Chapter section 6.2. Log one record per request and you can answer "who is expensive?", "which prompt needs many repairs?" and "what did yesterday cost?". Count **every billed model call**: a request that needed two repairs made three calls and pays for all three.

Write `Ledger(prices)`:

- `prices` is a dict `{model: (input_per_m, output_per_m)}` in dollars per **million** tokens (the tests use illustrative placeholders, not real prices);
- `record(request_id, user, day, model, calls)`: `calls` is a list of `(input_tokens, output_tokens)`, one pair per billed model call of that request (failed repairs included). Store and return a row dict with `request_id`, `user`, `day`, `model`, `attempts` (the number of calls), `input_tokens`, `output_tokens` (sums) and `cost` (dollars). A repeated `request_id` raises `ValueError`; an unknown model raises `ValueError` naming it; an empty `calls` list is allowed (a request refused before any call costs 0);
- `rows`: the list of stored rows in order;
- `by_user(day)`: `{user: total cost on that day}`, ordered from the most to the least expensive user;
- `total(day=None)`: the total cost of all rows, or of one day.

## Example

```text
prices {"fake-small": (1.0, 5.0)}
record("r1", "ann", "2025-03-01", "fake-small", [(415, 45)])                 -> cost 0.00064
record("r2", "ann", "2025-03-01", "fake-small", [(415, 45), (507, 45)])      -> attempts 2, cost 0.001372
```
