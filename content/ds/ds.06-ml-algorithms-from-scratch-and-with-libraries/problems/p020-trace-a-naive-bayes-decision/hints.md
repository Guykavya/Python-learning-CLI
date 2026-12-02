## Hint 1

For spam: `total = 3 + 2 + 1 = 6`, the denominator is `6 + 1·3 = 9`, and the prior is `2/5`. The smoothed word probabilities are
`(3+1)/9`, `(2+1)/9`, `(1+1)/9`.

## Hint 2

For ham: `total = 4`, denominator `7`, prior `3/5`; word probabilities `2/7`, `1/7`, `4/7`. Add the logs. Then
`P(spam) = 1 / (1 + e^(ham − spam))` with `ham − spam = 0.061`, and `e^0.061 ≈ 1.063`.
