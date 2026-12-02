# Nearest-rank percentiles

Chapter section 4.2. Latency is skewed: most requests are fast and a few are very slow, so the **average hides the slow ones** and **percentiles** show them. The p50 is the typical user, the p95 is "1 request in 20 is slower than this", the p99 is the unlucky one in a hundred. Service level objectives are written in percentiles ("p95 under 2 seconds").

There are several definitions of a percentile. The service uses the **nearest-rank** definition: sort the `n` values, compute the **rank** `ceil(p * n / 100)` (at least 1, at most `n`), and return the value at that rank (counting from 1). It always returns a value that really occurred, which is what you want for a latency ("a real request took this long"). NumPy's default (`np.percentile`) *interpolates* between two values and gives different numbers, so do not compare with it.

Write `percentile(values, p)`.

- `values` is a list of numbers in any order; **do not change it** (no `values.sort()`).
- `p` is a number from 0 to 100 (it can be a float such as `99.9`). `p = 0` gives the smallest value, `p = 100` the largest.
- An empty list raises `ValueError`. A `p` below 0 or above 100 raises `ValueError`.
- Compute the rank as `math.ceil(p * n / 100)`: multiply first, then divide. `p / 100 * n` looks the same but floating-point noise makes `math.ceil(7 / 100 * 100)` equal 8, not 7, and you would be one rank too high.

## Example

```python
latencies = [0.1] * 90 + [5.0] * 10        # 90 fast requests, 10 slow ones
percentile(latencies, 50)                  # 0.1   rank ceil(0.5 * 100) = 50
percentile(latencies, 95)                  # 5.0   rank 95
percentile([4, 1, 3, 2], 50)               # 2     rank ceil(0.5 * 4) = 2 -> the 2nd smallest
```
