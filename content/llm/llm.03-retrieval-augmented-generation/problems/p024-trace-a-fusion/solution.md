## Walk-through

| item | keyword rank | vector rank | score |
|---|---|---|---|
| d1 | 1 (0.500) | 2 (0.333) | 0.833 |
| d3 | 3 (0.250) | 1 (0.500) | 0.750 |
| d2 | 2 (0.333) | 4 (0.200) | 0.533 |
| d5 | | 3 (0.250) | 0.250 |
| d4 | 4 (0.200) | | 0.200 |

## The lesson

An item near the top of **both** lists (d1) beats an item first in one and third in the other (d3). With `k = 60` the differences shrink (d1 = 1/61 + 1/62 = 0.03252, d3 = 1/63 + 1/61 = 0.03227) but the order stays the same here; `k` controls how much the very top positions dominate.
