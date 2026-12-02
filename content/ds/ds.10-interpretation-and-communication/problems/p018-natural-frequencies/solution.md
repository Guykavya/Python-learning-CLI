## Walk-through

1. `round(12.3) = 12`, no interval.
2. The interval limits `round(10.0) = 10` and `round(15.0) = 15`.
3. `0.125 * 100 = 12.5` exactly, and `round(12.5)` is **12** (banker's rounding: halves go to the even neighbour).
4. `0.0045 * 1000 = 4.5`, and `round(4.5)` is **4**; `n = 1000` appears in the sentence.
5. `1.2` is not a probability, so the function raises `ValueError` and the program prints the message.

## The lesson

Rounding halves to even removes a bias when you round many numbers, but a reader who sees "12.5 → about 12" next to "13.5 → about 14" may suspect an error. For a single communicated figure either choice is defensible; state the **uncertainty** (the interval) rather than agonising over a half. Also note the validation: a function that turns numbers into words must refuse numbers that cannot be probabilities.
