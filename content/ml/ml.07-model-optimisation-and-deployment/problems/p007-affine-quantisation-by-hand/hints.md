## Hint 1

Start with the symmetric version of `a = [0.0, 0.6, 1.2, 3.0]`: the peak is 3.0, so the scale is `3 / 127`. Then `v / scale` for each
value, rounded.

## Hint 2

For the affine version of `a`: `scale = (3 - 0) / 255`, and the zero point is `round(-0 / scale) = 0`. Note that `0.6 / 0.011765 = 51`
and `1.2 / 0.011765 = 102`. For `b`, the minimum is -1.0, so the zero point is `round(1.0 / 0.011765)`.

## Hint 3

```text
symmetric a: scale 0.023622; v/scale = 0, 25.4, 50.8, 127 -> [0, 25, 51, 127]; back = [0, 0.5906, 1.2047, 3.0]
affine a:    scale 0.011765, zp 0; q = [0, 51, 102, 255]; back exact
affine b:    range 3.0 -> same scale; zp = round(1.0/0.011765) = 85; q = round(v*85) + 85 = [0, 85, 119, 255]
ratio = 0.023622 / 0.011765 = 2.01
```
