## Hint 1

For 8 bits `qmax` is 127 and the scale is `2.54 / 127`. Which value of the array gives the peak? What is `-1.0 / 0.02`?

## Hint 2

`back = q * scale`: each integer times the scale. For 4 bits, `qmax = 7`, so the scale is a lot bigger. Round each `value / scale`
**before** you multiply back, and print the error as the largest `|back - value|`.

## Hint 3

```text
8 bits: scale 0.02;  q = [-50, 15, 25, 127];  back = the same values (0.02 * q) -> error ~0
4 bits: scale 0.362857; v/scale = [-2.756, 0.827, 1.378, 7.0] -> q = [-3, 1, 1, 7]
        back = q * 0.362857 = [-1.0886, 0.3629, 0.3629, 2.54];  errors 0.0886, 0.0629, 0.1371, 0 -> max 0.1371
```
