## Hint 1

With all logits equal to 0, `m = 0` and the sum is `C · e^0 = C`. So `lse = ln C`, and the loss is `ln C − 0`.

## Hint 2

For `wrong`, the max is `m = 5`. The sum is `e^(5−5)` (once) plus `e^(0−5)` (nine times) `= 1 + 9 · 0.0067379`. Then
`lse = 5 + ln(that sum)`, and the loss subtracts `logits[0]`, which is `0`. For `right`, the same `lse`, but `logits[0]` is `5`.

## Hint 3

`1 + 9 · 0.0067379 = 1.060641`; `ln 1.060641 ≈ 0.060641 − 0.001839 + … ≈ 0.058875`. So `lse ≈ 5.058875`.
