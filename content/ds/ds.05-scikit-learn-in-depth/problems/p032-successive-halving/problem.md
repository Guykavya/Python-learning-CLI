# Successive halving

Chapter section 9. Successive halving starts all candidates on **little data**, keeps the best `1/factor` of them, and gives the survivors `factor` times more data, until the full data are used. The function below computes the schedule with the rule of scikit-learn's `HalvingGridSearchCV`. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run the code before you write your answer.

```python
def schedule(n_candidates, factor, min_resources, max_resources):
    possible = 1
    r = min_resources
    while r * factor <= max_resources:
        r *= factor
        possible += 1
    required = 1
    c = 1
    while c * factor <= n_candidates:
        c *= factor
        required += 1
    rounds = min(possible, required)
    lines = []
    n, res = n_candidates, min_resources
    for i in range(rounds):
        lines.append(f"round {i}: {n} candidates, {res} samples")
        n = -(-n // factor)
        res *= factor
    return lines


for args in [(12, 3, 100, 900), (20, 2, 50, 300)]:
    print(args)
    for line in schedule(*args):
        print(" ", line)
```

`-(-n // factor)` is the ceiling of `n / factor`. `possible` is how many times the data can be multiplied by `factor` before `max_resources` is exceeded (plus one); `required` is how many rounds it takes to get down to one candidate (plus one). Each printed line starts with **two spaces**.

## Example

`schedule(4, 2, 10, 100)`: possible rounds 1 + 3 = 4 (10, 20, 40, 80), required 1 + 2 = 3 (4, 2, 1), so 3 rounds: `4 candidates, 10 samples`, `2 candidates, 20 samples`, `1 candidates, 40 samples`.

## After you answer

- Why is the total work of this search much smaller than fitting all 12 candidates on all 900 rows?
