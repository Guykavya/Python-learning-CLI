# Exact Shapley by enumeration

Chapter section 6.3. Write `shapley_exact(f, x, background)` that returns `(phi, base, fx)`:

- `f` maps a 2-D array `(m, d)` to a 1-D array of `m` predictions;
- `x` is the point to explain (length `d`), `background` is a 2-D array of reference rows;
- the **value function** of a set `S` of features is `v(S)` = the **mean of `f` over the background rows after copying `x`'s values of the features in `S` into every background row** (the features not in `S` keep the background row's own values). So `v(∅)` is the average prediction on the background (`base`) and `v(all)` is `f(x)` (`fx`);
- the Shapley value of feature `i` is `φ_i = Σ_{S ⊆ others} |S|!(d − |S| − 1)!/d! · (v(S ∪ {i}) − v(S))`.

All the coalitions can be handled together: encode a subset as a bit pattern `0 … 2^d − 1`, build every (coalition, background row) point in one array, call `f` once and apply the weights.

The tests check the **axioms**: efficiency (`Σφ + base = f(x)`), dummy (a feature the model never uses gets 0), symmetry (interchangeable features get equal credit), the linear closed form, and agreement with a slow oracle that averages over all orderings.

## Example

```text
f(A) = 2·A₀ + A₁·A₂, x = (1, 2, 3), background (0,0,0) (2,1,0) (0,2,1) (2,1,3)
phi = [0, 1.875, 2.875], base = 3.25, fx = 8.0
```
