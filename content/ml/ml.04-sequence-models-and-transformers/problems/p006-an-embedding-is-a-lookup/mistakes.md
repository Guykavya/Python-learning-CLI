- **`table[ids.flatten()]` without reshaping back**: the shape becomes `(N, D)` instead of `(B, T, D)`.
- **`F.one_hot(ids) @ table`** without the size and dtype: `one_hot` without `num_classes` uses `max(ids) + 1` columns, and an integer
  matrix cannot be multiplied with a float table ("expected m1 and m2 to have the same dtype").
- **Calling `backward()` on the caller's table**: its `.grad` is changed (or it does not require a gradient and the call fails). Use a
  detached clone.
- **Returning the rows that appear in `ids` without running backward**: correct here, but it skips the point: the gradient itself is
  what tells you which rows are trained.
