## Walk-through

`total = 5 · ceil(64/32) = 10`, `warmup = int(2.5) = 2` (truncation, not rounding). Steps 0 and 1 are in the warm-up: factors 0 and
½. From step 2 the factor is `(10 - step) / 8`: 1, 7/8, 6/8, ..., 1/8. Multiplied by `1e-3` and printed with six decimals.

| step | factor | rate |
|---|---|---|
| 0 | 0/2 | 0.000000 |
| 1 | 1/2 | 0.000500 |
| 2 | 8/8 | 0.001000 |
| 3–9 | 7/8 … 1/8 | 0.000875 … 0.000125 |

## The lesson

The peak is reached at step `warmup`, not before; the first update uses rate 0 (it only lets AdamW's moment estimates start). The
rate reaches exactly 0 at step `total`, which is never taken. The warm-up protects the pretrained weights from the large, random
gradients of the new head at the start of training.
