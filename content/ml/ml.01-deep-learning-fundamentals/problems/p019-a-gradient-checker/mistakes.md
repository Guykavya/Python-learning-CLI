- **Forward difference** `(L(θ+ε) − L(θ)) / ε`: its error is of order `ε`, about 1e-6 relative, which can hide a small bug and
  fails the "< 1e-6" bar on correct code. Symptom: "a correct gradient gave relative error ...".
- **Restoring with `+= eps` / `-= 2*eps` / `+= eps`.** Floating point does not undo exactly. Symptom: "parameter array 0 changed after
  the check (max change 4.4e-16)".
- **Copying the array before nudging it.** `f` reads the original arrays, so it never sees the nudge and the numerical gradient is 0.
- **Only checking the first array, or only `flat[0]`.** Symptom: "a wrong last entry in parameter array 3 was not caught".
- **Dividing by `|a| + |n|` without a floor.** An unused parameter gives `0/0 = nan`, and `max` with `nan` behaves strangely.
- **Using the mean error instead of the maximum.** One wrong entry among thousands then looks fine.
