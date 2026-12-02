- **`t += 1` inside the loop over arrays.** With three arrays, the second array sees `t = 2` on the first step and the bias correction is
  wrong. Symptom: "differs from the slow Adam ... t increased once per ARRAY".
- **One `m` and `v` for all arrays.** Shapes do not match, or (with broadcasting) arrays mix their histories.
- **Rebinding instead of updating in place.** `self.params[i] = p - step` leaves the caller's arrays untouched. Symptom: "the arrays the
  caller passed in did not change".
- **Weight decay inside the gradient (L2).** `g = g + wd * p` is then normalised by `√v̂`, so a large weight decays no faster than a small
  one. Symptom: "with a zero gradient each step must shrink w by (1 - lr*wd)".
- **`eps` inside the square root** (`√(v̂ + eps)`). Close, but not the standard formula; differences show at the `1e-12` level.
- **Forgetting the bias correction.** At `t = 1`, `m = 0.1·g` and `v = 0.001·g²`. Without both corrections the first step is
  `0.1/√0.001 ≈ 3.2` times lr; without only the `m` correction it is 10 times too small. Symptom: "after one step w should be 0.9".
