# Four kinds of join

Chapter section 5. Two joins keep columns from both tables (`inner`, `left`). Two **filtering joins** (`semi`, `anti`) only decide which left rows to keep, return only the left columns and never repeat a left row. A `null` key never matches anything.

Write `join_counts(orders, users)`. `orders` has `order_id` and `user_id` (the user id may be null). `users` has `user_id` and `name` (a user id may appear more than once). Return a dict with the **number of rows** each join gives when you join `orders` to `users` on `user_id`:

```python
{"inner": ..., "left": ..., "anti": ..., "semi": ...}
```

Use the join type of the same name (`how="inner"`, `"left"`, `"anti"`, `"semi"`), with `orders` as the left table. All counts are plain `int`.

## Example

```python
orders = pl.DataFrame({"order_id": [1, 2, 3], "user_id": [10, 10, 99]})
users = pl.DataFrame({"user_id": [10, 20], "name": ["Ann", "Bo"]})
join_counts(orders, users)
# {'inner': 2, 'left': 3, 'anti': 1, 'semi': 2}
```
