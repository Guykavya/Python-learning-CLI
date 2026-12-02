## Approach

Two different questions need two different memories. **Percentiles** answer "how is it going right now?", so they use a bounded window
(`deque(maxlen=N)`). A **histogram** answers "how many requests were that fast since the start?", and it is a set of counters that only
grow, which is what Prometheus expects: it computes rates and percentiles itself from the differences between scrapes. The counters
are cumulative (`le` means "less than or equal"), so printing keeps a running total.

## Code

```python
def record(self, ms):
    self.recent.append(ms)
    self.count += 1
    self.total += ms
    for i, bound in enumerate(self.buckets):
        if ms <= bound:
            self.counts[i] += 1
            break

def percentile(self, q):
    if not self.recent:
        return None
    values = sorted(self.recent)
    rank = max(1, math.ceil(q * len(values) / 100))
    return values[rank - 1]
```

## Complexity

`record` is `O(buckets)`; `percentile` sorts the window, `O(N log N)`; the text is `O(buckets)`.

## Another way

Keep the counts cumulative at record time (increment every bucket whose bound is at least `ms`): printing is then trivial, recording
touches several counters. For percentiles over a long period use the histogram, not a stored list: you can estimate a percentile from the
cumulative counts, with an error of about one bucket width.
