## Hint 1

Which modules are leaves? Write their names first (`features.0` ... `head.2`). Then push the shape `(2, 1, 8, 8)` through them one at
a time: which layers change the channel count, which the spatial size, and which neither?

## Hint 2

The first conv has no padding: `8 - 3 + 1 = 6`. `MaxPool2d(2)` halves 6 to 3. The second conv: `(3 + 2 - 2 - 1) // 2 + 1 = 2`.
`AdaptiveAvgPool2d(1)` makes every map `1 x 1`, whatever its size; `Flatten` keeps the batch axis and multiplies the rest.

## Hint 3

```text
parameters: conv 6·1·9 + 6 | BN 2·6 | conv 12·6·9 + 12 | Linear 12·5 + 5   -> add them
```
