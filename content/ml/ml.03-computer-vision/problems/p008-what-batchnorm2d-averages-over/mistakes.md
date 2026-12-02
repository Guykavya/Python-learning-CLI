- **Averaging per image** (first line) and calling that batch norm's mean.
- **Unbiased variance for the normalisation** (`6.00` / `5.71` on lines 2 and 3, `-1.43` on line 4). The forward pass uses the
  population variance; only the running estimate uses `n - 1`.
- **`running_mean = mean`** (`4.50 3.00`). With momentum 0.1 it moves only 10% of the way from 0.
- **`running_var` from the population variance** (about `1.43 1.40`).
- **Eval mode giving the same `-1.53`.** Eval mode uses the running statistics, not the batch's.
