## Hint 1

A mini-batch gradient is an average of `B` random per-example gradients. What does statistics say about the spread of an average of
`B` independent numbers as `B` grows?

## Hint 2

Count the updates in one epoch on 1,797 rows for `B = 1`, `B = 32` and `B = 1797`. Then ask: if the gradient is less noisy and there are
fewer steps, can each step afford to be bigger, and does it need to be?
