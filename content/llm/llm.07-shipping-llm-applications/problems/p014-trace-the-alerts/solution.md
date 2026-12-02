## Approach

| step | work | result |
|---|---|---|
| latencies sorted | 0.4 0.5 0.6 0.7 0.8 1.2 2.4 3.0 | p50 = 4th = 0.70, p95 = 8th = 3.00 (the timeout counts) |
| errors | 1 of 8 failed | 12.5 % |
| cost | 0.002 + 0.002 + 0 + 0.004 + 0 + 0.002 + 0.006 + 0.002 = 0.018 | 0.018 / 8 = $0.00225 per request |
| citation population | 7 answered, minus 1 refused = 6 | 5 cited of 6 = 83.3 % |
| refusal population | 7 answered | 1 refused of 7 = 14.3 % |

The rules:

- `slow`: needs 8 requests, the window has 8: p95 = 3.000 is above 2.0, **fires**.
- `errors`: error rate 0.125 against a threshold of 0.125: not **strictly** above, so `ok`.
- `citations`: the window has 8 requests and the rule needs 10, so it is **skipped**, even though 0.833 is below 0.9.

So the program prints `alerts: ['slow']`.

## What it teaches

- A **percentile of a small window** is its maximum (the p95 of 8 values is the largest), which is why rules need a minimum count. The chapter's default is 20, and even 20 is thin for a p99.
- The skipped citation rule is a **feature** with a price: five unlucky requests cannot page anyone, but a real regression in a small window is invisible until traffic arrives. At 8 requests a minute use a longer window (the last 15 minutes) instead of lowering the minimum.
- Rates have **populations**. 83.3 % is five of six, not five of eight: counting the refusal or the timeout as "uncited" would show 62.5 % and fire a false alarm.

## Another way

Compute the same numbers with a spreadsheet: one row per request, a column for each flag, and `COUNTIFS` for the rates. If your hand-traced numbers match the program's, you understand the populations; if one rate is off, the denominator is the usual culprit.
