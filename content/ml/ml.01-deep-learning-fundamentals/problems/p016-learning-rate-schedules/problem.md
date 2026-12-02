# Learning-rate schedules

Chapter section 5.5. A schedule gives the learning rate for step (or epoch) `t = 0, 1, 2, ...`. Write three of them, each returning a
Python `float`:

1. `step_decay(t, lr0=0.1, drop=0.5, every=30)`: multiply by `drop` once every `every` steps:
   `lr0 · drop^(t // every)`.
2. `cosine(t, T=100, lr0=0.1, lr_min=0.0)`: half a cosine wave from `lr0` at `t = 0` down to `lr_min` at `t = T`:
   `lr_min + ½ (lr0 − lr_min) (1 + cos(π t / T))`.
3. `warmup_cosine(t, T=100, warm=10, lr0=0.1)`: a **linear warm-up** for the first `warm` steps, then a cosine from `lr0` to 0 over
   the remaining `T − warm` steps:
   - for `t < warm`: `lr0 · (t + 1) / warm` (so step 0 is already `lr0 / warm`, not 0, and step `warm − 1` reaches `lr0`);
   - for `t ≥ warm`: `cosine(t − warm, T − warm, lr0)`.

The tests check the values at `t = 0`, `warm − 1`, `warm`, the middle and `T`, the chapter's table, and that the rate never rises
after the warm-up.

## Example

```text
step_decay(29) -> 0.1        step_decay(30) -> 0.05        step_decay(90) -> 0.0125
cosine(0) -> 0.1             cosine(50) -> 0.05            cosine(100) -> 0.0 (up to rounding)
warmup_cosine(0) -> 0.01     warmup_cosine(9) -> 0.1       warmup_cosine(10) -> 0.1      warmup_cosine(100) -> 0.0
```
