# Significant but not important

Chapter section 3.3. A result is **statistically significant** when its confidence interval excludes 0. It is **practically important** only if the effect is big enough to matter to the business. Before the test the team agreed that a lift is worth shipping only if it reaches **+1.0 percentage point**.
The rule below compares the whole interval with that threshold. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`.

```python
THRESHOLD = 1.0                 # percentage points

def decision(lo, hi):
    if lo >= THRESHOLD:
        return "ship"
    if hi < THRESHOLD:
        return "do not ship"
    return "inconclusive"

results = {"A": (1.8, 1.2, 2.4), "B": (0.3, 0.1, 0.5), "C": (1.1, -0.4, 2.6), "D": (-0.5, -1.2, 0.2)}
for name, (lift, lo, hi) in results.items():
    significant = "yes" if (lo > 0 or hi < 0) else "no"
    print(f"{name}: lift {lift:+.1f}, CI [{lo:+.1f}, {hi:+.1f}], significant: {significant} -> {decision(lo, hi)}")
```

## Example

A result `(1.0, 1.0, 1.0)` would print `lift +1.0, CI [+1.0, +1.0], significant: yes -> ship`, because `lo >= 1.0`.

## After you answer

Result B is significant and still not shipped. Result C is not significant and still not rejected. Explain both in one sentence each.
