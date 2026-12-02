## Hint 1

Which argument of `OneHotEncoder` decides what happens to a category it never saw in `fit`?

## Hint 2

```text
enc = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
fit_transform(train as a column)      # reshape(-1, 1): the encoder wants a table
transform(test as a column)
categories = enc.categories_[0]
```
