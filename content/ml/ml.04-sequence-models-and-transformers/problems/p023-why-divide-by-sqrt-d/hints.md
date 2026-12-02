## Hint 1

For independent `X` and `Y` with mean 0, `Var(XY) = E[X²] E[Y²]`. For independent terms, variances add. What is the variance of a sum of
`d` terms of variance 1? What is its square root at `d = 4, 64, 1024`?

## Hint 2

Compute `softmax([0, 30])` and `softmax([0, 1])` in your head. For part 3, write the softmax Jacobian `p_i (δ_ij - p_j)` and plug in a
row like `[0.97, 0.01, 0.01, 0.01]`.

## Hint 3

Structure: (1) mean 0, variance `d`, the table's std column; (2) exponentials amplify gaps, nearly one-hot; (3) Jacobian near 0, no
learning signal; (4) `√d` exactly cancels the growth, `d` over-corrects to uniform; (5) the problem exists at initialisation.
