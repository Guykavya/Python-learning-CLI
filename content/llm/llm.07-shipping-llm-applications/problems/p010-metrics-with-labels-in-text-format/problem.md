# Metrics with labels, in text format

Chapter sections 4.1 and 4.3. **Metrics** say *how often* and *how slow*, in aggregate: cheap numbers, not events. A monitoring system (Prometheus) reads them from a `/metrics` page in a plain **text format**, once every few seconds. Two kinds are enough here:

- a **counter** only goes up (`requests_total`, `cost_dollars_total`); its name ends in `_total`;
- a **histogram** counts observed values (the latency of each request) into **buckets**, which is how percentiles are computed cheaply without storing every request.

Both can carry **labels** (`status="200"`, `model="kestrel-chat@2025-01-15"`) so that one name holds many series.

`starter.py` gives you the class and the buckets. Write `inc`, `observe` and `render` of `Metrics`. **The text format below is the contract: the tests compare it line by line.**

```python
m = Metrics()
m.inc("requests_total", {"status": "200"})                        # amount defaults to 1
m.inc("cost_dollars_total", {"model": "kestrel-chat@2025-01-15"}, amount=0.5)
m.observe("request_latency_seconds", 0.25)                        # labels are optional
m.render()                                                        # the text below
```

## The format of `render()`

1. One **family** per metric name, families sorted by name. A family starts with a line `# TYPE <name> counter` or `# TYPE <name> histogram`.
2. **Counter** series: one line `name{k="v",...} value` per label set, sorted by their labels. Labels inside the braces are sorted by label name. With no labels there are no braces: `name value`.
3. **Histogram** series, for each label set (sorted), in this order: one `name_bucket{<labels,>le="B"} count` line for each bound `B` of `BUCKETS` (`le` is the **last** label; `count` is how many observed values are **at most** `B`, so the counts only grow), then `name_bucket{...,le="+Inf"}` with the total, then `name_sum{labels} total` and `name_count{labels} n`. A bound is written with `str(B)`: `0.1`, `0.5`, `1.0`, `5.0`.
4. **Numbers**: a value that is a whole number is written without a decimal point (`2`, `10`), any other with `repr` (`0.5`, `10.25`).
5. **Escaping**: a label value is written with `\` as `\\`, `"` as `\"` and a newline as `\n` (backslash first, so that you do not escape your own escapes).
6. The text ends with a newline. With nothing recorded, `render()` returns `""`.

Errors, all `ValueError`: `inc` with a name that does not end in `_total`; `observe` with a name that **does** end in `_total` (a histogram is not a counter); `inc` with a negative amount (a counter never goes down).

## Example

After the calls above plus a second `inc("requests_total", {"status": "200"})` and observations `0.25`, `0.5`, `2.0`, `7.5` for the histogram, `render()` returns:

```text
# TYPE cost_dollars_total counter
cost_dollars_total{model="kestrel-chat@2025-01-15"} 0.5
# TYPE request_latency_seconds histogram
request_latency_seconds_bucket{le="0.1"} 0
request_latency_seconds_bucket{le="0.5"} 2
request_latency_seconds_bucket{le="1.0"} 2
request_latency_seconds_bucket{le="5.0"} 3
request_latency_seconds_bucket{le="+Inf"} 4
request_latency_seconds_sum 10.25
request_latency_seconds_count 4
# TYPE requests_total counter
requests_total{status="200"} 2
```
