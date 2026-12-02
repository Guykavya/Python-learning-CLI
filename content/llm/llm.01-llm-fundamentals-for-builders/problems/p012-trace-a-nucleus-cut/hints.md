## Hint 1

For `p = 0.8` keep adding tokens in descending order and write the running total after each: 0.40, 0.70, 0.85. The loop breaks right after the total first reaches or exceeds `p`, **keeping** the token that crossed the line.

## Hint 2

Renormalise by the sum of the kept probabilities (0.85 for the first case): `0.40/0.85`, `0.30/0.85`, `0.15/0.85`.
