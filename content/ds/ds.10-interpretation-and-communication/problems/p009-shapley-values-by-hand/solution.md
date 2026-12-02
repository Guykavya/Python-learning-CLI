## Walk-through

| order | player 0 adds | player 1 adds | player 2 adds |
|---|---|---|---|
| 0 1 2 | 0 | 3/4 | 4 |
| 0 2 1 | 0 | 3 | 7/4 |
| 1 0 2 | 0 | 3/4 | 4 |
| 1 2 0 | 0 | 3/4 | 4 |
| 2 0 1 | 0 | 3 | 7/4 |
| 2 1 0 | 0 | 3 | 7/4 |
| **sum** | 0 | 45/4 | 69/4 |

Averages over 6: player 0 `0`, player 1 `45/24 = 15/8`, player 2 `69/24 = 23/8`. Their sum is `15/8 + 23/8 = 38/8 = 19/4`, and `v(all) − v(nothing) = 8 − 13/4 = 19/4`.

## The lesson

The values add up **exactly** to the prediction minus the base value (*efficiency*). Player 0 (the linear term) gets 0 because `x₀ = 1` equals the background average of that feature. The product term `x₁·x₂` is shared between its two players, **not equally**: `x₂ = 3` is further from its background average than `x₁ = 2`, so player 2 receives more. In a real model the same calculation runs over the `2^d` coalitions (problem p010).
