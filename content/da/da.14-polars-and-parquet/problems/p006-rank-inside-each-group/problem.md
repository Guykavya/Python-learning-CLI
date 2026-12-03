# Rank inside each group

Chapter section 4. `group_by` shrinks a table to one row per group. A **window expression** (`.over("country")`) keeps every row and puts a group-wise answer next to it, so you can rank users inside their own country without a join.

Write `rank_in_group(df)`. The frame has the columns `country`, `user` and `total` (`total` may be null). Return the same rows in the **same order**, with all original columns and one extra last column `rank`: the rank of the row's `total` **inside its country**, where the **largest** total is rank 1. Ties share the lowest rank of the tie (`method="min"`: two rows tied for first are both 1 and the next row is 3). A row whose `total` is null gets a null `rank`. The input must not be changed.

## Example

```python
df = pl.DataFrame({"country": ["DE", "DE", "FR"], "user": ["a", "b", "c"], "total": [5.0, 9.0, 1.0]})
rank_in_group(df)["rank"].to_list()
# [2, 1, 1]
```
