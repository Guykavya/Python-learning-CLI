# A comparison helper

Chapter section 1.3. Every algorithm in this module is checked the same way: run our version and scikit-learn's on the same data and
measure the largest absolute difference. Write the helper you will use for the whole module.

`compare(name, ours, theirs, tol=1e-6)` returns a tuple `(ok, diff, line)`:

- `ours` and `theirs` can be lists, scalars or NumPy arrays of any shape; convert both to float arrays.
- If the shapes differ, raise `ValueError` (do **not** let NumPy broadcasting hide a mistake such as a `(n, 1)` against an `(n,)` array).
- `diff` is the largest absolute difference as a Python `float`. Two empty arrays give `0.0`.
- If either side contains `NaN`, `diff` is `float("inf")` (a NaN is never a match).
- `ok` is `diff <= tol`.
- `line` is exactly `f"{name}: max |ours - sklearn| = {diff:.2e} -> {verdict}"` where `verdict` is `MATCH` or `DIFFERENT`.

## Example

```text
compare("intercept", [1.0, 2.0], [1.0, 2.0000001], tol=1e-6)
-> (True, 9.999999983634211e-08, "intercept: max |ours - sklearn| = 1.00e-07 -> MATCH")
compare("w", np.zeros((5, 1)), np.zeros(5))   ->  ValueError
```
