## Hint 1

For each value, try the branches in order: `None` or empty? Does `float(value)` work? If not, does it parse as a date? Then clamp to the range 0 to 60.

## Hint 2

The two dates are 5 seconds after and 60 seconds before `now`: `+5.0` and `−60.0`, which clamps to `0.0`. `"soon"` is neither a number nor a date. `repr` pads the left column to 34 characters including the quotes.
