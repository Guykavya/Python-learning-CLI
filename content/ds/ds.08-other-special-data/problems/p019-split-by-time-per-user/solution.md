## Approach

`cumcount(ascending=False)` numbers each user's rows from the end, so "among the last `k`" is `from_end < k`. The extra condition on the user's size keeps the users who have too little history entirely in training.

## Code

```python
import pandas as pd


def split_leave_last(df, k=3):
    d = df.sort_values(["user", "ts", "item"]).reset_index(drop=True)
    from_end = d.groupby("user").cumcount(ascending=False)
    size = d.groupby("user")["item"].transform("size")
    held_out = (from_end < k) & (size > k)
    return d[~held_out].reset_index(drop=True), d[held_out].reset_index(drop=True)
```

## Cost

One sort and two group operations.

## Another way

A random split (or `train_test_split`) breaks both rules of the protocol: the model sees a user's future, and some users end up with all or none of their ratings in the test set. Hold-out by **time** is the same discipline as the rolling origin of ds.07, applied per user.
