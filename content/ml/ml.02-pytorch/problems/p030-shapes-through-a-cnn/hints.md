## Hint 1

Track two things separately: the number of **channels** (set by the last convolution's `out_channels`) and the **side length** (set by
the formula or by pooling). The batch size 5 never changes.

## Hint 2

Sides: `conv1` keeps 8 (`8 + 2 - 3 + 1`), the pool gives 4, `conv2` gives `4 + 0 - 3 + 1 = 2`, the pool gives 1. Flatten keeps the batch
and multiplies the rest: `16 · 1 · 1`. Parameters: `8·1·3·3 + 8` and `16·8·3·3 + 16`. The stride-2 conv: `floor((8 + 2 - 3) / 2) + 1`.

## Hint 3

```text
(5, 8, 8, 8) -> (5, 8, 4, 4) -> (5, 16, 2, 2) -> (5, 16, 1, 1) -> (5, 16)
params: 72 + 8, 1152 + 16
stride 2: floor(7 / 2) + 1 = 4 -> (5, 4, 4, 4)
```
