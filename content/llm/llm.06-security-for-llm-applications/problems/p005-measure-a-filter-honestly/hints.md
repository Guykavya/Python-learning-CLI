## Hint 1

What are the two ways a filter can be wrong? Write each as "how many of which list". What is the denominator of each, and what should the rate be when that list is empty?

## Hint 2

```text
missed         = [t for t in attacks if not scan(t)]
blocked_benign = [t for t in benign if scan(t)]
caught         = len(attacks) - len(missed)
rate           = caught / len(attacks) if attacks else None
```
Each list is scanned exactly once.
