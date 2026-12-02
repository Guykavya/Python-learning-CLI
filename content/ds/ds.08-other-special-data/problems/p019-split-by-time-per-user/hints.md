## Hint 1

After sorting by `user, ts, item`, how do you know, for each row, how many ratings of the same user come after it? And how many ratings does its user have in total?

## Hint 2

```text
d = sorted copy;  from_end = d.groupby("user").cumcount(ascending=False)       # 0 for the last rating of each user
size = d.groupby("user")["item"].transform("size")
held_out = (from_end < k) & (size > k)
train = d[~held_out], test = d[held_out], both with reset_index(drop=True)
```
