- **Putting `wd · w` into the gradient** and calling it AdamW. That is L2 in Adam, the very thing AdamW was invented to avoid.
  Symptom: the slow-version comparison fails for `wd > 0`, and "decoupled decay should shrink both weights ...".
- **Forgetting the bias correction.** Early steps are then about 3 times too small (`m` and `v` start at 0). Symptom: the first-step
  tests fail.
- **`eps` inside the square root** (`sqrt(v̂ + eps)`): a different number for tiny gradients. Symptom: the `eps` test fails.
- **Counting `t` from 0**: `1 − β1⁰ = 0`, a division by zero.
- **Updating `w0` in place** inside `adam_run`, so the caller's array changes.
- **Believing L2 and weight decay are always the same.** They are the same for plain SGD only.
