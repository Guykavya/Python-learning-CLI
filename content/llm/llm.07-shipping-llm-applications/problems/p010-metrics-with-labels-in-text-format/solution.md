## Approach

Separate **recording** from **rendering**. Recording keeps the raw material under a canonical key (`name` plus the **sorted** label pairs), so that the same labels in a different order are one series. Rendering is a pure function of that state: sort the names, then the series, and print each line with three small helpers (`number`, `escape`, `labels`).

The histogram is the part to think about. Prometheus buckets are **cumulative** (`le` means "less than or equal"), so every bucket counts all the values at most its bound, and `+Inf` counts everything. Because we keep the raw values, each count is a one-line `sum(...)`; a real client library keeps only the counts and the sum, which is what makes it cheap.

Escaping replaces the backslash first. If you replaced the quote first, the backslash you just added would be doubled by the second pass.

## Code

```python
def _key(labels):
    return tuple(sorted((str(k), str(v)) for k, v in (labels or {}).items()))

class Metrics:
    def inc(self, name, labels=None, amount=1):
        if not name.endswith("_total"):
            raise ValueError(f"{name!r}: a counter name must end with _total")
        if amount < 0:
            raise ValueError("a counter never goes down")
        series = self.counters.setdefault(name, {})
        key = _key(labels)
        series[key] = series.get(key, 0) + amount

    def observe(self, name, value, labels=None):
        if name.endswith("_total"):
            raise ValueError(f"{name!r}: a histogram name must not end with _total")
        self.samples.setdefault(name, {}).setdefault(_key(labels), []).append(value)

    def render(self):
        lines = []
        for name in sorted(set(self.counters) | set(self.samples)):
            if name in self.counters:
                lines.append(f"# TYPE {name} counter")
                for key, value in sorted(self.counters[name].items()):
                    lines.append(f"{name}{_labels(key)} {_number(value)}")
            else:
                lines.append(f"# TYPE {name} histogram")
                for key, values in sorted(self.samples[name].items()):
                    for bound in BUCKETS:
                        lines.append(f"{name}_bucket{_labels(key + (('le', str(bound)),))} {sum(1 for v in values if v <= bound)}")
                    lines.append(f"{name}_bucket{_labels(key + (('le', '+Inf'),))} {len(values)}")
                    lines.append(f"{name}_sum{_labels(key)} {_number(sum(values))}")
                    lines.append(f"{name}_count{_labels(key)} {len(values)}")
        return "\n".join(lines) + "\n" if lines else ""
```

## Complexity

`inc` and `observe` are `O(1)` (plus the sort of a handful of labels). `render` is `O(series x buckets x observations)` here because the raw values are kept; with bucket counters it would be `O(series x buckets)`. Memory grows with the number of **distinct label sets**: never put a user id or a question in a label (a "cardinality explosion" fills the monitoring system's memory).

## Another way

The official `prometheus_client` package does all of this (`Counter`, `Histogram`, `generate_latest`). It is what you use in production; writing the format once shows you that `/metrics` is only text, and why label choice matters for cost. The chapter's own `Metrics.render` keeps counters, gauges and histograms in one flat list; this version adds `# TYPE` lines, which scrapers use to know what a name means.
