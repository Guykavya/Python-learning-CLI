## Walk-through

Training min 2 and max 10 give range 8. The four rows become 0, 2/8, 4/8, 8/8. `fit_transform` is `fit` followed by `transform` on the same rows, so both lists are equal and `True` is printed. `data_min_` and `data_max_` are arrays of one element each, printed as lists `[2.0]` and `[10.0]`. The new row 12 lies outside the training range, so `(12 - 2) / 8 = 1.25`: the scaler does **not** clip, it applies the learned numbers.

## The lesson

The two learned numbers come from the training rows only. A test row is only transformed with them, never used to change them.
