## Hint 1

Which three numbers do you need from the helpers, and on which of the two models (champion or candidate) is each one measured?

## Hint 2

The gain rule needs the **lower end** of the interval, and "greater than" means that an interval of exactly `[0, 0]` fails. Build the
list of reasons with one `if` per rule (not `elif`), so that all failing rules are reported. How does the clock get to the latency
function?

## Hint 3

```text
p_champ, p_cand = predict_proba(X)[:, 1] of each model
_, (lo, hi) = auc_gain(y, p_champ, p_cand);  e = ece(y, p_cand);  lat = p95_latency_ms(cand, X, clock=clock)
reasons = []
if not lo > min_gain:  add "gain: ... lo ..."
if e > max_ece:        add "ece: ... e ..."
if lat > max_latency_ms: add "latency: p95 ... ms ..."
return (reasons == [], reasons)
```
