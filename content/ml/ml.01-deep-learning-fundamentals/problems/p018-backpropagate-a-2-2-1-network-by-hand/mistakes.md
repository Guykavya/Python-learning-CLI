- **Reading `W1` by columns as rows.** `z1[1]` uses the second **column** of `W1` (`−0.3` and `0.6`), giving 0.1; using the second row
  (`0.2, 0.6`) gives a different number and every line after it is wrong.
- **Forgetting the tanh derivative** (`dz1 = da1`). Then `dz1` would equal `da1`: `−0.2372 0.4744`.
- **Using `1 − z1²` instead of `1 − a1²`.** The derivative of tanh is written with the **output**: `1 − tanh(z)²`.
- **Printing `dW1` column by column.** `np.ravel` is row-major: `[0,0] [0,1] [1,0] [1,1]`.
- **Dropping the minus sign of `dz2`.** `z2 < y`, so `dz2` is negative, and so are `dW2`, `db2` and unit 0's gradients.
- **Rounding early.** Rounding `a1` to 4 places before the backward pass can move the last digit of a later line.
