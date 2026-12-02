## Hint 1

Lengths 2, 6 and 2: the average is 10/3. `tent` is in 2 of 3 documents: idf = ln(1.6). With `tf = 1` the score is `idf · 2.5 / (1 + 1.5 · norm)`.

## Hint 2

For `b = 0.75`: document 0 has `norm = 0.25 + 0.75 · 2 / 3.333 = 0.70`, document 1 has `0.25 + 0.75 · 6 / 3.333 = 1.60`. Then `1.175 / 2.05` and `1.175 / 3.4`.
