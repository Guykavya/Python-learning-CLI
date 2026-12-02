## Hint 1

Split the input into two parts: how many tokens are fresh and how many come from the cache? Each part has its own price. What do you divide by to turn "dollars per million tokens" into dollars?

## Hint 2

```text
rate = cached price, or the input price if there is none
dollars = ((in - cached) * input_per_m + cached * rate + out * output_per_m) / 1e6
```
