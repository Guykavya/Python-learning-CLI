# A gradient checker

Chapter sections 4.3 (`numerical_grad`) and 6.3–6.5. Before you trust a hand-written backward pass, compare it with central differences.
Write

```python
def grad_check(f, params, eps=1e-6): ...
```

- `params` is a list of float64 NumPy arrays (any shapes, including 1-D and 3-D).
- `f()` takes **no arguments**. It reads the current values of the arrays in `params` and returns `(loss, grads)`: a float and a list of
  analytic gradients, one per array, same shapes. (It is like the chapter's `net.loss_and_grads(X, y)` wrapped in a `lambda`.)
- Call `f()` once to get the analytic gradients. Then, for **every entry** of **every array**, nudge that entry in place to `old + eps`
  and to `old − eps`, call `f()` and keep only the loss, and form the numerical derivative `(L₊ − L₋) / (2·eps)`.
- Afterwards **put the old value back exactly** (store it and assign it; do not add and subtract `eps`, which drifts in the last bits).
- Return the **largest relative error** over all entries, as a Python `float`:

```text
rel = |a − n| / max(|a| + |n|, 1e-12)          a = analytic, n = numerical
```

A correct gradient gives about 1e-9 to 1e-7 here; a bug gives more than 1e-3.

## Example

```python
A = np.array([[1.0, 2.0], [3.0, 4.0]]); W = np.array([[0.5, -1.0], [2.0, 0.25]])
f = lambda: (float(np.sum(A * W ** 2)), [2 * A * W])
grad_check(f, [W])                       # -> about 1e-10 (correct gradient)
f_bad = lambda: (float(np.sum(A * W ** 2)), [A * W])
grad_check(f_bad, [W])                   # -> 0.3333... (the factor 2 is missing: |a - 2a| / 3a)
```
