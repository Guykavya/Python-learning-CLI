# Alpha is a memory length

Chapter section 7.3. Simple exponential smoothing on five days of sales, with `α = 0.5` and the first value as the starting level. Hand-trace the program and write **every line it prints**,
in order, in `answer.txt`.

```python
y = [10, 12, 8, 14, 11]
alpha = 0.5
level = y[0]
for t, v in enumerate(y):
    level = alpha * v + (1 - alpha) * level
    print(f"after day {t + 1}: level {level:.3f}")
print(f"forecast for every future day: {level:.3f}")
print("average age of the data used:", 1 / alpha, "days")
weights = [alpha * (1 - alpha) ** k for k in range(3)]
print("weights of today, 1 day ago, 2 days ago:", weights)
```

## Example

For `y = [4, 8]` and `alpha = 0.5`: the level starts at 4, after day 1 it is `0.5·4 + 0.5·4 = 4.000`, after day 2 it is `0.5·8 + 0.5·4 = 6.000`.

## After you answer

With `α = 0.1` the average age would be 10 days. What would the level do after the spike `14`, compared with `α = 0.5`?
