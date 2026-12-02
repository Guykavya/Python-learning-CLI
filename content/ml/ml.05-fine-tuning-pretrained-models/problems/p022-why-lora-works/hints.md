## Hint 1

A product `B A` with an inner dimension `r` can have rank at most `r`. How many numbers are in `B` and `A` together for `d = k = 768`?

## Hint 2

What does Adam store for a frozen parameter? What is the derivative of `B (A x)` with respect to `B` when `A = 0`, and with respect to
`A` when `B = 0`?

## Hint 3

Structure: (1) low rank + count; (2) memory 16 vs 4 bytes, adapters, merge, forgetting; (3) B = 0 → exact start, A random → gradient
for B, both zero → dead; (4) rank/targets: little effect here, tune on validation; large rate because new parameters start at zero and
the base is safe.
