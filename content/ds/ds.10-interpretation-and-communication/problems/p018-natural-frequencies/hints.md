## Hint 1

Compute `p * n` for each call before rounding: 12.3, 12.5, 4.5. Python's `round` on a float that is exactly a half goes to the nearest **even** integer.

## Hint 2

`0.125 * 100` is exactly `12.5` and `0.0045 * 1000` is `4.5` in floating point; both round to the even neighbour (12 and 4). The interval limits `0.10` and `0.15` give `10.0` and `15.0`.
