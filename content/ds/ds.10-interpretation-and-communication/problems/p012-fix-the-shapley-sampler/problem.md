# Fix the Shapley sampler

Chapter section 6.6. This problem is the module's `fix` assessment. Exact enumeration costs `2^d` coalitions. The **permutation-sampling** estimator draws, `m` times, a random ordering of the features and one random background row `z`, walks from `z` to `x` one feature at a time (in that order) and records how much the prediction changes at each step. The average over the `m` walks, per feature, estimates the Shapley value. The error shrinks like `1/√m`.

`starter.py` contains `shapley_sampling(f, x, background, m=2000, seed=0)`, a copy of the chapter's function **with two bugs**. It returns numbers that look reasonable, and for a purely linear model they even look right, but they do **not** converge to the exact Shapley values as `m` grows. Find the two bugs and fix them; do not rewrite the function from scratch.

The tests compare with the exact values (computed by their own oracle) and check that more orderings give a smaller error.

## What the function must do

- `z`: a background row drawn **at random for each of the `m` walks** (`r.integers(len(B), size=m)`);
- `perms`: a **different random ordering for each walk** (`np.argsort(r.random((m, d)), axis=1)`);
- the same seed gives the same numbers; the result has length `d`.
