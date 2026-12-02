# Split by time per user

Chapter section 9.1. A random split of ratings lets the model train on a user's **later** ratings and be tested on **earlier** ones (the future leaking). The honest protocol mimics deployment: **for every user, hide their most recent `k` ratings** and recommend them from everything before.

Write `split_leave_last(df, k=3)` for a DataFrame with the columns `user, item, rating, ts`. Return `(train, test)`:

- order each user's ratings by `ts`, ties broken by `item` (smaller first) so that the split is deterministic;
- the **last `k`** ratings of every user go to `test`, the rest to `train`;
- a user with **`k` or fewer ratings** is kept **entirely in `train`** (nothing would be left to learn from);
- both results are returned sorted by `user, ts, item` with a fresh `RangeIndex`; columns unchanged.

## Example

```text
user 0 has ts 1,2,3,4 (items 5,6,7,8), k = 2   ->  train: items 5, 6    test: items 7, 8
user 1 has two ratings, k = 2                   ->  both in train
user 2: three ratings with the same ts = 5, items 3, 1, 2, k = 1  ->  sorted by item: the last is item 3 -> test
```
