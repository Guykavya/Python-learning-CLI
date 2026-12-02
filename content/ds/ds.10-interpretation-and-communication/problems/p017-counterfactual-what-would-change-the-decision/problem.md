# Counterfactual: what would change the decision?

Chapter section 7.4. A counterfactual explanation answers: **"what is the smallest change that would turn the decision around?"** Only features the person can change are allowed to move, only in a sensible direction, and by a limited amount.

Write `counterfactual(predict_proba, x, names, actionable, cutoff, scale, steps=11, max_features=3)` returning `(p0, best)`:

- `predict_proba(A)` maps a 2-D array of rows to the probabilities of default (1-D); `x` is the applicant's feature vector (1-D, in the order of `names`);
- `p0` is the current probability `float(predict_proba(x[None, :])[0])`. If `p0 < cutoff` the applicant is already approved: return `(p0, None)`;
- `actionable` is a dict `{feature name: lowest value allowed}`; only these features may change and they may only be **lowered**, down to that floor (never raised, and never changed if the floor is above the current value: then the feature stays);
- for each actionable feature the candidate values are `np.linspace(current, min(current, floor), steps)[1:]` (the current value itself is not a candidate);
- search `k = 1, 2, … max_features` features at a time, trying every combination of `k` actionable features and every combination of their candidate values; a candidate is **valid** if its probability is **below** `cutoff`; its **cost** is `Σ |new − old| / scale[index of the feature]` over the changed features;
- stop at the first `k` that has a valid candidate and return the valid candidate of that `k` with the **smallest cost**: `best = (cost, {name: (old, new)}, new_probability)`; if no `k` works, `best` is `None`.

`scale` is a vector with one entry per feature (for example the standard deviations). Never change the caller's `x`.

## Example

```text
p(x) = sigmoid(2a + b − 4), x = (a=2, b=1), cutoff 0.5, actionable {a: 0, b: 0}, scale (1, 1), steps 5
current p = sigmoid(1) = 0.73. Lowering a to 1.5 gives sigmoid(0) = 0.5 (not below the cutoff); to 1.0 gives 0.27 (valid, cost 1.0);
lowering b alone to 0 gives sigmoid(0)... = 0.5 (not valid). Best with k = 1: a: 2 -> 1.0, cost 1.0.
```
