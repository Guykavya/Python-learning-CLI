# Read the curves

Chapter section 5.2. Train and validation curves side by side tell you what to do next. Turn the chapter's table into a function with
exact rules.

Write `curve_verdict(train_loss, val_loss)` in `solution.py`. Both arguments are sequences (lists or tuples) of floats, one value per
epoch, of the **same length, at least 2**; otherwise raise `ValueError`. Return one of four strings, checking the rules **in this order**
and returning the first that applies:

1. `"diverged"`: any value in either sequence is not finite (`nan` or `inf`), or the last training loss is **greater** than the first.
2. `"underfit"`: the last training loss is greater than half the first (`train[-1] > 0.5 * train[0]`): training barely worked.
3. `"overfit"`: the last validation loss is more than 10% above the best one (`val[-1] > 1.1 * min(val)`), **or** it is more than twice
   the last training loss (`val[-1] > 2 * train[-1]`).
4. `"good"` otherwise.

Do not change the input sequences. Use plain Python (`math.isfinite` helps); no library is needed.

## Example

```python
curve_verdict([2.3, 1.0, 0.5, 0.3, 0.25], [2.3, 1.1, 0.6, 0.45, 0.42])     # 'good'
curve_verdict([2.3, 0.8, 0.3, 0.1, 0.05], [2.3, 0.9, 0.5, 0.6, 0.8])       # 'overfit': val rose from 0.5 to 0.8
curve_verdict([2.3, 2.1, 1.9, 1.8, 1.75], [2.3, 2.1, 2.0, 1.9, 1.85])      # 'underfit'
curve_verdict([2.3, 1.5, float("nan")], [2.3, 1.6, float("nan")])          # 'diverged'
```
