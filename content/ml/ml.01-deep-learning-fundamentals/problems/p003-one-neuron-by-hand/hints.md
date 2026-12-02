## Hint 1

Do one row at a time: multiply the first input by `0.5`, the second by `-1`, add them, then add `0.25`. What does ReLU do to a
negative number?

## Hint 2

Row 0: `1·0.5 + 2·(−1) + 0.25 = −1.25`, so ReLU gives `0`. Do rows 1 and 2 the same way, then count the rows with `a > 0` and
average the three outputs (`:.3f` rounds to 3 decimals).
