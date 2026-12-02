## Walk-through

| layer | n in | numerator `n + 2p - d(k-1) - 1` | `// s + 1` | n out |
|---|---|---|---|---|
| conv k3 p1 | 28 | 28 + 2 - 2 - 1 = 27 | 27 + 1 | 28 |
| conv k3 s2 | 28 | 28 - 2 - 1 = 25 | 12 + 1 | 13 |
| maxpool k2 s2 | 13 | 13 - 1 - 1 = 11 | 5 + 1 | 6 |
| conv k3 p2 d2 | 6 | 6 + 4 - 4 - 1 = 5 | 5 + 1 | 6 |
| conv k5 | 6 | 6 - 4 - 1 = 1 | 1 + 1 | 2 |

The last line: `(8 + 2 - 2 - 1) // 2 + 1 = 3 + 1 = 4` and `(7 + 2 - 2 - 1) // 2 + 1 = 3 + 1 = 4`, printed as `4 4`.

## The lesson

"Same" padding is `p = d(k - 1) / 2`: then a stride-1 layer keeps the size (lines 1 and 4). Stride 2 roughly halves the size, and because
of the floor, an odd and the next even size give the **same** result (13 → 6 and 12 → 6; 7 → 4 and 8 → 4). That floor is why
`MaxPool2d(2)` on a `13x13` map silently drops the last row and column, and why up-sampling back does not always return the original
size.
