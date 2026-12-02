# Trace the alerts

Chapter sections 4.2 and 4.4. A window of recent requests is turned into a few numbers, and alert rules compare those numbers with thresholds. Three details decide what an operator sees: the **population** each number is computed over (all requests, only the answered ones, only the answered ones that were not refusals), the **nearest-rank** percentile, and the **guards** of a rule (a strict comparison and a minimum number of requests).

Below is a compact version of the window statistics and the alert loop, eight request records and three rules. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it. Watch these details:

- the p95 of 8 values is the value at rank `ceil(0.95 x 8)`, and latencies of failed requests count;
- the citation rate looks only at answers that were not refused; the refusal rate looks only at answered requests;
- `:.1%` multiplies by 100 and adds the percent sign; `:.3f` has three decimals; a threshold is printed as Python prints it (`2.0`, `0.125`);
- a rule is skipped, with its own message, when the window is smaller than the rule's minimum; `0.125` against a threshold of `0.125` is **not** above it.

```python
import math

# (ok, latency_s, cost, refused, cited) for the last 8 requests of the window
RECORDS = [
    (True, 0.5, 0.002, False, True),
    (True, 0.7, 0.002, False, True),
    (True, 0.4, 0.000, False, True),     # a cache hit
    (True, 1.2, 0.004, False, False),    # answered, but cites nothing
    (False, 3.0, 0.000, False, False),   # a timeout
    (True, 0.6, 0.002, True, False),     # "I could not find that"
    (True, 2.4, 0.006, False, True),
    (True, 0.8, 0.002, False, True),
]
# (name, metric, direction, threshold, min_requests)
RULES = [
    ("slow", "p95_latency_s", "above", 2.0, 8),
    ("errors", "error_rate", "above", 0.125, 8),
    ("citations", "citation_rate", "below", 0.9, 10),
]


def percentile(values, p):
    ordered = sorted(values)
    return ordered[max(1, math.ceil(p * len(ordered) / 100)) - 1]


def stats(records):
    n = len(records)
    answered = [r for r in records if r[0]]
    real = [r for r in answered if not r[3]]
    latencies = [r[1] for r in records]
    return {
        "n": n,
        "p50_latency_s": percentile(latencies, 50),
        "p95_latency_s": percentile(latencies, 95),
        "error_rate": (n - len(answered)) / n,
        "cost_per_request": sum(r[2] for r in records) / n,
        "citation_rate": sum(r[4] for r in real) / len(real),
        "refusal_rate": sum(r[3] for r in answered) / len(answered),
    }


s = stats(RECORDS)
print(f"n={s['n']} p50={s['p50_latency_s']:.2f}s p95={s['p95_latency_s']:.2f}s")
print(f"error rate {s['error_rate']:.1%} | cost per request ${s['cost_per_request']:.5f} | citation rate {s['citation_rate']:.1%} | refusal rate {s['refusal_rate']:.1%}")
fired = []
for name, metric, direction, threshold, minimum in RULES:
    if s["n"] < minimum:
        print(f"{name:<10} skipped ({s['n']} requests, needs {minimum})")
        continue
    value = s[metric]
    hit = value > threshold if direction == "above" else value < threshold
    print(f"{name:<10} {'FIRES' if hit else 'ok':<6} {metric} {value:.3f} vs {threshold}")
    if hit:
        fired.append(name)
print("alerts:", fired)
```

## Example

For a window of two requests `(True, 0.5, 0.002, False, True)` and `(False, 1.5, 0.0, False, False)` the first printed line would be `n=2 p50=0.50s p95=1.50s`: rank `ceil(0.5 x 2) = 1` and `ceil(0.95 x 2) = 2` of the sorted latencies `0.5, 1.5`.

## After you answer

The citation rate is 83.3 %, below the 0.9 threshold, yet the rule did not fire. Is that a bug or a feature? What would you change if the service served 8 requests a minute all day?
