## Approach

Run the four joins and count the rows with `.height`. The point is what each count means: `inner` and `left` multiply an order by the number of matching users (duplicate user ids repeat the order); `semi` and `anti` never repeat an order, and null keys never match, so a null `user_id` lands in `anti` and in the unmatched part of `left`.

## Code

```python
def join_counts(orders, users):
    counts = {}
    for how in ["inner", "left", "anti", "semi"]:
        counts[how] = int(orders.join(users, on="user_id", how=how).height)
    return counts
```

## Complexity

O(n + m) per join (hash join) for n orders and m users.

## Another way

`semi` equals "inner join, keep the left columns, remove repeats"; `anti` equals "left join, keep rows whose right column is null". The filtering joins say it directly and cannot repeat rows.
