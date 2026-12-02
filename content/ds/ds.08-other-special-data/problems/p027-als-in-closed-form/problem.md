# ALS in closed form

Chapter section 12.4. If all item vectors are held fixed, the best vector for **one user** is an ordinary **ridge regression**: the user's ratings are the targets, the vectors of the rated items the features. Closed form, no learning rate. Alternate: solve every user vector with the items fixed, then every item vector with the users fixed. Each half-step cannot increase the objective.

Write `als_fit(train, base, n_users, n_items, k=8, lam=0.05, iters=8, seed=0)` returning `(P, Q, obj)`:

- `y` = the ratings minus `base.predict_pairs(u, i)` (the factorisation works on the residuals of a base model);
- `r = np.random.default_rng(seed)`; start with `P = r.normal(0, 0.1, (n_users, k))` and then `Q = r.normal(0, 0.1, (n_items, k))` (in this order);
- each iteration: **first all users**: for a user `a` with rated items `I_a` (`n_a` ratings), `A = Q[I_a]`, `P[a] = solve(AᵀA + lam·n_a·I, Aᵀ y_a)`; **then all items** the same way with `P` fixed (`A = P[U_b]`). Users or items without ratings keep their vectors;
- after each iteration append the objective `Σ (y − P_u·Q_i)² + lam·(Σ_u n_u‖P_u‖² + Σ_i n_i‖Q_i‖²)` to `obj`.

The tests check that the objective **never increases**, that one item vector (after one iteration) equals the ridge solution computed with `np.linalg.solve`, and that one user vector after one iteration equals the ridge solution with the initial `Q`.

## Example

```text
a user with 12 ratings, k = 8:   P[a] = solve(AᵀA + 0.05·12·I, Aᵀy)   a 8 x 8 system
```
