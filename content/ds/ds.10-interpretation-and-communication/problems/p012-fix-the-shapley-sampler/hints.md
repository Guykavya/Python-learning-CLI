## Hint 1

The estimator is unbiased only if each walk uses (1) a **random** background row, drawn independently, and (2) a **random** order, drawn independently. Look at the two lines that create `z` and `perms`: how many different rows and orders can they produce?

## Hint 2

Compare with the specification in the problem: `z` should be `B[r.integers(len(B), size=m)]` and `perms` should be `np.argsort(r.random((m, d)), axis=1)`. Both bugs sit in those two lines.
