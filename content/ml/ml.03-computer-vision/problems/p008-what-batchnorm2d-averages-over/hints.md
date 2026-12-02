## Hint 1

List the eight numbers of channel 0 (both images, all four pixels) and of channel 1. The first line averages over `(H, W)` only: one
number per image **and** channel. Which numbers does batch norm pool together?

## Hint 2

Channel 0 is 1..8: mean 4.5, mean of squares 204 / 8 = 25.5, variance 25.5 - 4.5² = 5.25. Channel 1 is 0, 0, 2, 2, 4, 4, 6, 6: mean 3,
variance 14 - 9 = 5. A train-mode output is `(x - mean) / sqrt(var + eps)`. For the running variance, rescale to `n - 1`:
`5.25 · 8 / 7 = 6`.

## Hint 3

```text
y[0,0,0,0] = (1 - 4.5) / sqrt(5.25)        y[1,1,1,1] = (6 - 3) / sqrt(5)
running_mean = 0.1 · mean                   running_var = 0.9 · 1 + 0.1 · unbiased_var
eval: (1 - running_mean[0]) / sqrt(running_var[0] + eps)
```
