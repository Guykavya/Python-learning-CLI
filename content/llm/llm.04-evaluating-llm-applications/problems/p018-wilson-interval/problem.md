# Wilson interval

Chapter section 6.1. "Our system answers 8 of 10 correctly" is an estimate with a lot of uncertainty. The **Wilson score interval** is a 95% interval for a proportion that behaves well for small `n` and for proportions near 0 or 1 (where `mean ± 2 standard errors` falls outside [0, 1]).

Write `wilson_interval(successes, n, z=1.96)` returning `(low, high)`:

- `p = successes / n`; `denom = 1 + z²/n`; `centre = (p + z²/(2n)) / denom`; `half = z · sqrt(p(1−p)/n + z²/(4n²)) / denom`;
- the interval is `(max(0, centre − half), min(1, centre + half))`;
- `n <= 0` → `ValueError`; `successes` outside `0..n` → `ValueError`.

## Example

```text
wilson_interval(8, 10)  ->  (0.4902, 0.9433)       wilson_interval(0, 10)  ->  (0.0, 0.2775)       wilson_interval(10, 10)  ->  (0.7225, 1.0)
```
