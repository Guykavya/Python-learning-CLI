## Hint 1

No correction: simply `p < 0.05`: the first six. For Holm and BH compare each sorted p-value with its own threshold.

## Hint 2

Holm: `0.001 <= 0.005` yes; `0.008 <= 0.0056` **no**, so stop. BH: the thresholds are `0.005, 0.010, 0.015, 0.020, 0.025, 0.030`; `0.019 <= 0.020` still passes (rank 4) but `0.03 <= 0.025` does not (rank 5); take the **largest** rank that passes: 4.
