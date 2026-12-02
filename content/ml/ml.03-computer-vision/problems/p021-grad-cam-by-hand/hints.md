## Hint 1

Step 1 needs one number per **channel**: average the four gradient values of map 0, then of map 1. Is any weight negative? What does
that do to the maps it multiplies?

## Hint 2

`w = [(1 + 0.5 + 0.5 + 0) / 4, (-0.5 + 0 + 0.25 - 0.25) / 4] = [0.5, -0.125]`. Then each pixel of the sum is
`0.5 · A0 - 0.125 · A1`.

## Hint 3

```text
top-left     0.5·1 - 0.125·4 = 0.0
top-right    0.5·2 - 0.125·0 = 1.0
bottom-left  0.5·0 - 0.125·2 = -0.25
bottom-right 0.5·6 - 0.125·8 = 2.0
relu, divide by the max, argmax of the flattened [0, 1, 0, 2] is 3 -> divmod(3, 2)
```
