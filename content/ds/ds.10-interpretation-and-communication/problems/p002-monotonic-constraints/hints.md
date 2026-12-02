## Hint 1

`monotonic_cst` has one entry per **column of X, in X's order**. How do you build that list from two lists of names without mixing up the positions? For `violations`: what shape does the array of probabilities for ONE row along the grid have, and what does `np.diff` of it tell you about the direction?

## Hint 2

```text
cst = [+1 if c in increasing else -1 if c in decreasing else 0 for c in X.columns]
violations: rows = repeat one row len(grid) times; rows[:, j] = grid; p = predict_proba(rows)[:, 1]
violates if any(direction * diff(p) < -1e-9);  return violations / n
```
