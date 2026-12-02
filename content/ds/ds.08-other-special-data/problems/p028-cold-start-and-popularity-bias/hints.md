## Hint 1

Count how often each item appears in the four lists: item 0 four times, item 1 three times, item 2 three times, items 3 and 4 once, items 5 to 7 never. Coverage is the number of items with a non-zero count divided by 8.

## Hint 2

Sorted counts: `[0, 0, 0, 1, 1, 3, 3, 4]`, `n = 8`, sum 12. The weights `2i − n − 1` for `i = 1..8` are `-7, -5, -3, -1, 1, 3, 5, 7`. Dot product: `-1·1 + 1·1 + 3·3 + 5·3 + 7·4 = 52`; `52 / (8 · 12) = 0.542`. The two largest counts are 4 and 3: `7 / 12`.
