## Hint 1

Position index `pos` starts at 0; the discount is `log2(pos + 2)`. Hits at `pos = 0` and `pos = 2`: `1/log2(2) + 1/log2(4)`.

## Hint 2

The ideal list puts both relevant items first: `1/log2(2) + 1/log2(3) = 1 + 0.631 = 1.631`. `1.5 / 1.631 = 0.920`. Precision@5 is `2/5`.
