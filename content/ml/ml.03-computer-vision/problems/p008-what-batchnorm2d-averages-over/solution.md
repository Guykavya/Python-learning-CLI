## Walk-through

1. `x.mean(dim=(2, 3))` averages each **image's** map: image 0 → channel 0 `(1+2+3+4)/4 = 2.5`, channel 1 `1.0`; image 1 → `6.5`, `5.0`.
   Printed with `.tolist()`: `[[2.5, 1.0], [6.5, 5.0]]`.
2. Channel 0 over `(N, H, W)`: values 1..8, mean 4.50, population variance 25.5 - 20.25 = **5.25**.
3. Channel 1: values 0, 0, 2, 2, 4, 4, 6, 6, mean 3.00, variance 112 / 8 - 9 = **5.00**.
4. Train mode: `(1 - 4.5) / sqrt(5.25 + 1e-5) = -3.5 / 2.2913 = -1.5275 → -1.53`; `(6 - 3) / sqrt(5.00001) = 1.3416 → 1.34`.
5. `running_mean = 0.9 · 0 + 0.1 · [4.5, 3] = 0.45 0.30`.
6. Unbiased variances: `5.25 · 8/7 = 6.0` and `5 · 8/7 = 5.714`; `running_var = 0.9 + 0.1 · [6.0, 5.714] = 1.50 1.47`.
7. Eval mode uses the running statistics: `(1 - 0.45) / sqrt(1.5 + 1e-5) = 0.55 / 1.2247 = 0.449 → 0.45`.

## The lesson

Batch norm pools **all images and all pixels** of a channel; it does not normalise each image separately (that would be instance
norm). After one batch the running statistics have barely moved from 0 and 1, so the eval-mode output (0.45) is nothing like the
train-mode output (-1.53) for the same pixel: that is why a model evaluated after very little training, or evaluated in the wrong mode,
behaves so differently (section 3.2 and trap 4 in section 10).
