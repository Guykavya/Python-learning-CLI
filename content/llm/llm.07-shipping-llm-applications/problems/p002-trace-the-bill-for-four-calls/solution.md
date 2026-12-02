## Approach

Work in two steps for every call: first decide what the model actually *did* (how many tokens it produced, whether the timeout cut it off), then apply the formulas. The program's output is exactly this table:

| call | model | tokens out | latency | cost |
|---|---|---|---|---|
| 1 | chat | 120 | 0.40 + 120 / 60 = 2.40 s | (1000 x 1 + 120 x 5) / 1e6 = $0.001600 |
| 2 | mini | 120 | 0.15 + 120 / 120 = 1.15 s | (1000 x 0.2 + 120 x 1) / 1e6 = $0.000320 |
| 3 | chat | **300** (capped from 900) | 0.40 + 300 / 60 = 5.40 s | (2000 x 1 + 300 x 5) / 1e6 = $0.003500 |
| 4 | chat | 600 wanted | would be 10.40 s, so it **times out at 5.00 s** | $0.000000 |

The totals: 2.40 + 1.15 + 5.40 + 5.00 = 13.95 s and 0.001600 + 0.000320 + 0.003500 = $0.005420.

## What the numbers teach

- The **first token** is a fixed price: call 2 on the cheap model is not three times faster, because 0.15 s of it is waiting.
- The cap is a **cost control**: without `max_tokens`, call 3 would have produced 900 tokens, taken 15.4 s and cost $0.0065 (almost double).
- A timeout turns a slow call into a **bounded** wait: the user waits 5 s, not 10.4 s. In the fake it is free; with a real provider, tokens already generated may still be billed *(general knowledge)*, so the line understates the real bill.

## Another way

Write the table first on paper (one row per call, one column per quantity) and only then format the lines: it makes the formatting rules the only thing left to get right. To check yourself, run the program afterwards and compare line by line.
