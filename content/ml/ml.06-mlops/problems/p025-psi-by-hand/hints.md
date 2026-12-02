## Hint 1

Take scenario 1, bin 1: `ref = 0.5`, `cur = 0.3`. Write `(cur - ref)` and `ln(cur / ref)` separately. What sign do both have?

## Hint 2

In scenario 2, bin 1 the current share is `0.0`, but `psi_terms` raises it to `eps = 0.0001` **before** computing. Which numbers go
into `(q - p) * ln(q / p)` then? Note that the printed `cur 0.00` shows the original share, not the clipped one.

## Hint 3

```text
scenario 1: bin1 (0.3-0.5) ln(0.3/0.5) = (-0.2)(-0.5108) = 0.1022   bin2 = 0   bin3 (0.4-0.2) ln 2 = 0.1386   sum 0.2408 -> moderate (0.1 <= x < 0.25)
scenario 2: bin1 (0.0001-0.5) ln(0.0001/0.5) = (-0.4999)(-8.5172) = 4.2577   bin2 0.2 ln(5/3)   bin3 0.3 ln 2.5   sum 4.6348 -> major
swapped: PSI treats cur and ref symmetrically -> the same 0.2408
```
