## Approach

Nearest rank answers: *which actual observation is the smallest one that at least p percent of the observations do not exceed?* Sort, find the rank, return that observation. For 20 values the p95 has rank `ceil(0.95 x 20) = 19`: the second-slowest request. The p99 has rank `ceil(19.8) = 20`: the slowest. This is the lesson of small samples: **with fewer than 100 values the p99 is just the maximum**, which is why alert rules need a minimum number of requests.

Multiply before you divide. `p * n / 100` is exact for whole numbers; `p / 100 * n` carries the rounding error of `p / 100` (`7 / 100` is not exactly representable) and can push the product just above a whole number, and `ceil` then jumps to the next rank. The test sweeps every `p` from 1 to 100 over the values 1..100 so that this mistake cannot hide.

## Code

```python
def percentile(values, p):
    if not values:
        raise ValueError("percentile of an empty list")
    if not 0 <= p <= 100:
        raise ValueError("p must be between 0 and 100")
    ordered = sorted(values)
    rank = max(1, math.ceil(p * len(ordered) / 100))
    return ordered[rank - 1]
```

## Complexity

`O(n log n)` for the sort, `O(n)` extra memory for the copy. A monitoring system does not sort: it keeps **histogram buckets** (counts per latency range) and reads an approximate percentile from the counts in `O(buckets)` (chapter section 4.2).

## Another way

`statistics.quantiles` and `numpy.percentile` interpolate between neighbours, which suits continuous measurements but returns latencies nobody experienced. `heapq.nlargest(n - rank + 1, values)[-1]` finds one high percentile without a full sort. For a stream of millions of requests use a sketch (t-digest, HDR histogram) *(general knowledge)*.
