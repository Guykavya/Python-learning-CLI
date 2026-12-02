## Hint 1

Write the numerator `n + 2p - d(k - 1) - 1` for each line first, then divide by `s` rounding **down**, then add 1. Which layers keep the
size unchanged ("same" padding), and why?

## Hint 2

A `3x3` kernel with dilation 2 spans `d(k - 1) + 1 = 5` pixels, like a `5x5` kernel, so padding 2 keeps the size. `//` rounds down:
`25 // 2 = 12`, `11 // 2 = 5`.

## Hint 3

```text
28: (28 + 2 - 2 - 1) // 1 + 1 = 28
28: (28 + 0 - 2 - 1) // 2 + 1 = 12 + 1 = 13
13: (13 + 0 - 1 - 1) // 2 + 1 = 5 + 1 = 6
 6: ( 6 + 4 - 4 - 1) // 1 + 1 = 6
 6: ( 6 + 0 - 4 - 1) // 1 + 1 = 2
8 and 7 with k3 p1 s2: 7 // 2 + 1 and 6 // 2 + 1
```
