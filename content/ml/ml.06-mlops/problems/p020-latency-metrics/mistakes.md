- **`percentile` with a float index** (`values[int(0.95 * n)]`): off by one at the borders (for 100 values it returns the 96th).
  Use the 1-based rank `ceil(q * n / 100)` and subtract 1.
- **Forgetting to sort**: the window is in arrival order, not value order.
- **Counting only the kept window in the histogram**: the counters count every request since the start; only the percentile window is
  bounded.
- **Non-cumulative buckets**: `le="10"` must include the requests that were already counted under `le="5"`.
- **`<` instead of `<=`**: a request that took exactly 5 ms belongs to `le="5"`.
- **No final newline**, or the sum with a different number of decimals: scrapers and the exact-text test both care.
