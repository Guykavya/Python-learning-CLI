## Hint 1

Build the residual matrix and the "who rated what" matrix first (both dense `n_users × n_items`, fine at this size). Then every similarity is one matrix product, `Rc.T @ Rc`, divided by the outer product of the column norms; the number of common raters is `seen.T @ seen`. How do you keep only the `k` largest entries of each row?

## Hint 2

```text
Rc[u, i] = rating - base(u, i);  seen[u, i] = 1
S = (Rc.T @ Rc) / outer(norms, norms);  diagonal = 0;  S *= co / (co + shrinkage)  with co = seen.T @ seen
drop = argsort(-|S|, axis=1)[:, k:];  put_along_axis(S, drop, 0, axis=1)
predict = base + (Rc[u] * S[i]).sum / max(sum |S[i]| over the rated items, 1e-9)
```
