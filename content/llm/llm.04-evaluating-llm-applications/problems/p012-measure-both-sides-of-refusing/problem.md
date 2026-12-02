# Measure both sides of refusing

Chapter section 4.3. A system that can say "I don't know" has two ways to be wrong: it **answers when it should refuse** (a false answer) and it **refuses when it should answer** (a wrong refusal). Track both rates, with their denominators, and never let one improve silently at the expense of the other.

Write `refusal_rates(records)`. `records` is a list of dicts with `"answerable"` (bool) and `"refused"` (bool). Return

```python
{"false_answer_rate": ..., "n_unanswerable": ..., "wrong_refusal_rate": ..., "n_answerable": ...}
```

where `false_answer_rate` = (unanswerable records that were **not** refused) / `n_unanswerable` and `wrong_refusal_rate` = (answerable records that **were** refused) / `n_answerable`. If a denominator is 0 the rate is **`None`** (not 0.0: "no unanswerable cases" must not look like "no false answers").

## Example

```text
10 answerable (3 refused) and 4 unanswerable (1 answered)   ->   wrong_refusal_rate 0.3, false_answer_rate 0.25
```
