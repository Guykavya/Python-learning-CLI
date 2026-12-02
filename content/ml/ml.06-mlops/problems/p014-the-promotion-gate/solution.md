## Approach

The gate is three independent questions, so it is three `if` statements that all run. The interval question uses the **lower bound**:
a candidate must be better with high confidence, and a point estimate that is positive while the interval touches zero says "no
evidence yet". Calibration and latency are **guardrails**: a model that ranks better but gives probabilities that cannot be trusted, or
that answers too slowly, still must not go live. Passing the clock into the latency helper makes the rule testable without waiting
for real time.

## Code

```python
def gate(champ, cand, X, y, min_gain=0.0, max_ece=0.05, max_latency_ms=50.0, clock=time.perf_counter):
    p_champ, p_cand = champ.predict_proba(X)[:, 1], cand.predict_proba(X)[:, 1]
    _, (lo, _) = auc_gain(y, p_champ, p_cand)
    error = ece(y, p_cand)
    latency = p95_latency_ms(cand, X, clock=clock)
    reasons = []
    if not lo > min_gain:
        reasons.append(f"gain: interval lower bound {lo:+.4f} is not above min_gain {min_gain}")
    if error > max_ece:
        reasons.append(f"ece: {error:.4f} is above max_ece {max_ece}")
    if latency > max_latency_ms:
        reasons.append(f"latency: p95 {latency:.1f} ms is above max_latency_ms {max_latency_ms}")
    return not reasons, reasons
```

## Complexity

`2 * n_boot` AUC computations on `n` rows plus `reps` predictions; dominated by the bootstrap.

## Another way

The chapter returns a dictionary of all checks and a `PROMOTE` flag; a list of reasons is easier to show in a pull-request comment
("blocked: ece: 0.2640 is above 0.05"). In a real gate add slice checks (the AUC per region must not fall by more than 0.03), and
decide the thresholds **before** you look at the candidate.
