## Walk-through

Labels by feature 0: `0 0 1 0 0 | 1 1 1`. Labels by feature 1: `1 0 0 1 1 0 0 1`.

| split | left | right | weighted Gini |
|---|---|---|---|
| f0 ≤ 2.5 | 0 0 (0) | 1 0 0 1 1 1 (4/9) | 6/8 · 4/9 = 0.333 |
| f0 ≤ 3.5 | 0 0 1 (4/9) | 0 0 1 1 1 (12/25) | 3/8 · 4/9 + 5/8 · 12/25 = 0.467 |
| f0 ≤ 4.5 | 0 0 1 0 (3/8) | 0 1 1 1 (3/8) | 0.375 |
| f0 ≤ 5.5 | 0 0 1 0 0 (8/25) | 1 1 1 (0) | 5/8 · 8/25 = 0.200 |
| f1 ≤ 3.5 | 1 0 0 (4/9) | 1 1 0 0 1 (12/25) | 0.467 |
| f1 ≤ 4.5 | 1 0 0 1 (1/2) | 1 0 0 1 (1/2) | 0.500 |
| f1 ≤ 5.5 | 1 0 0 1 1 (12/25) | 0 0 1 (4/9) | 0.467 |

The smallest weighted Gini is 0.200, so the gain is `0.5 − 0.2 = 0.300`.

## The lesson

Minimising the weighted child impurity and maximising the gain are the same thing (the parent's impurity is fixed). A split with one pure
child is attractive even when the other child is still mixed. Feature 1 at 4.5 leaves both children exactly as mixed as the parent: gain 0.
