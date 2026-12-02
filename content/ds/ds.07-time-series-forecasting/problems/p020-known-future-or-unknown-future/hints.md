## Hint 1

For each row ask which of the four `kind`s it is, and only then look at the number. For `"forecast"` and `"lag"` compare the number with `h`.

## Hint 2

`d.startswith("use")` is true for `"use"` and for `"use the forecast"`, but not for `"too new"`, `"never"` or `"not available that far ahead"`. Count the `True`s for each horizon.
