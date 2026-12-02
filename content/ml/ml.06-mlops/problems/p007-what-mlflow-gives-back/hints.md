## Hint 1

What type does a parameter have after a round trip through MLflow? What does a metric logged five times with steps 0 to 4 give in
`data.metrics`: the first value, the largest, or the last one?

## Hint 2

`log_param("lr", 0.2)` is called for a parameter that already exists with another value. Are parameters allowed to change? The
`run` object was captured when the run started: which status did it have then, and does it update itself?

## Hint 3

```text
params:  all strings -> sorted items [('epochs', '3'), ('lr', '0.1'), ('use_bias', 'True')]
metrics: latest step (4) -> loss = 1/5 = 0.2        history: (step, 1/(step+1) rounded to 3 digits)
last line: the run object from `as run` says RUNNING; a fresh get_run says FINISHED
```
