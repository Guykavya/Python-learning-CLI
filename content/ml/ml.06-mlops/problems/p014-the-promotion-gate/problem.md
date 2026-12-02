# The promotion gate

Chapter section 4.2. Never promote because "the AUC is higher by 0.003". A **gate** compares the challenger with the champion on a
holdout that was used for no other decision, puts an **interval** on the difference, and adds guardrails that are not accuracy.
`solution.py` already contains the three measuring tools from the chapter:

- `auc_gain(y, p_champ, p_cand, n_boot=80, seed=0)` returns `(mean_gain, (lo, hi))`, a paired bootstrap interval of
  `AUC(candidate) - AUC(champion)`;
- `ece(y, p, bins=10)` is the expected calibration error;
- `p95_latency_ms(model, X, clock=time.perf_counter, reps=15, batch=200)` times `predict_proba` on the first `batch` rows and returns
  the 95th percentile in milliseconds. The **clock is a parameter**, so a test can fake it.

Write `gate(champ, cand, X, y, min_gain=0.0, max_ece=0.05, max_latency_ms=50.0, clock=time.perf_counter)`. `champ` and `cand` are
models with `predict_proba(X)`; `y` is a NumPy array of 0/1 labels. Return `(ok, reasons)`:

- compute the champion and candidate probabilities (`predict_proba(X)[:, 1]`) and the three measurements;
- **gain rule:** the lower end of the interval must be **greater than** `min_gain`. If not, add a reason that starts with `"gain:"`;
- **calibration rule:** `ece(y, p_cand)` must be at most `max_ece`. If not, add a reason that starts with `"ece:"`;
- **latency rule:** the candidate's p95 latency (use `clock`) must be at most `max_latency_ms`. If not, add a reason that starts with
  `"latency:"`;
- **every failing rule** gets its own reason, in the order gain, ece, latency, and each reason contains the **measured number**
  (for latency, one decimal, for example `80.0`);
- `ok` is `True` only when `reasons` is empty.

## Example

```python
ok, reasons = gate(champ, cand, X, y, clock=clock)
# (False, ['gain: interval lower bound -0.1570 is not above min_gain 0.0',
#          'ece: 0.2640 is above max_ece 0.05',
#          'latency: p95 80.0 ms is above max_latency_ms 50.0'])
```

(The wording after the prefix is yours, as long as the measured number is in it.)
