## Hint 1

Convert both inputs to float arrays and compare their shapes first. Which of the five can divide by zero, and what should happen then?

## Hint 2

```text
a, f = float arrays (same shape or ValueError)
mae = mean(|a - f|);  rmse = sqrt(mean((a - f)^2));  bias = mean(f - a)
mape: error if any a == 0, else mean(|a - f| / |a|)
smape: 2|a - f| / (|a| + |f|), but 0 where the denominator is 0
```
