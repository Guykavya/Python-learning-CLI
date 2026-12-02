- **Softmax first, then `log`**: for a confident wrong prediction the true-class probability underflows to 0 and the loss is `inf`
  (NumPy also warns "divide by zero in log").
- **No max subtraction**: `exp(1000)` overflows to `inf`, and `inf − inf` is `nan`.
- **Sum instead of mean**: the loss then grows with the batch size, and so do the gradients (the learning rate would have to change
  with every batch size).
- **`log_p[:, y]`** instead of `log_p[np.arange(N), y]`: that selects whole columns, an `(N, N)` matrix, and the mean mixes in other
  rows' labels.
- **Forgetting the minus sign**: a negative loss.
