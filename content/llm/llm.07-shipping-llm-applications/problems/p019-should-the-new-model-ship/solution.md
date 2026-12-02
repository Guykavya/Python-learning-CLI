## Approach

First the baseline. The current model has `oooooooooooooorrnnnn`: 14 correct answers with citations, 2 wrong refusals, 4 correct refusals. So `ok` = 18/20, wrong refusals = 2/16 = 0.125, citation rate = 14/14 = 1.00 (the 6 refused cases are left out), the latencies are 18 x 0.5, 0.8, 1.2 so the p95 (the 19th of 20) is 0.80, and the cost is $0.0003 per request = 0.300 per 1,000.

Then each candidate against it:

| candidate | letters vs current | worse / better | p | cited | p95 | wrong refusals | cost per 1k | verdict |
|---|---|---|---|---|---|---|---|---|
| `cheaper` | identical | 0 / 0 | 1.000 (n = 0) | 1.00 | 0.70 (limit 1.00) | 0.125 | -0.100 | **PASS** |
| `regressed` | cases 1-8 became `x` (worse); case 15 `r` became `o` (better) | 8 / 1 | 2 x (1 + 9) / 512 = 0.039 | 1.00 | 0.80 | 1/16 = 0.06 | -0.100 | **BLOCKED**: correctness |
| `cheapest` | cases 1-4 `o` became `u` (still ok) | 0 / 0 | 1.000 | 10/14 = 0.71 (drop 0.29 > 0.05) | 1.10 (> 1.00) | 0.125 | -0.200 | **BLOCKED**: citations and latency |

So the program prints:

```text
cheaper   PASS     worse=0 better=0 p=1.000 cost -0.100 per 1k
regressed BLOCKED  worse=8 better=1 p=0.039 cost -0.100 per 1k
  FAIL: correctness got significantly worse (8 cases worse, 1 better, p = 0.039)
cheapest  BLOCKED  worse=0 better=0 p=1.000 cost -0.200 per 1k
  FAIL: citation rate fell from 1.00 to 0.71
  FAIL: p95 latency rose from 0.80s to 1.10s
```

## What it teaches

- **Gate on several signals.** `cheapest` has the same correctness as the current model and would pass a test that looks only at "is it right?": it fails because it stopped citing (the user cannot check the answer) and got slower. The sign test sees nothing, because no case changed from ok to not ok.
- **Significance needs evidence.** With 20 cases a correctness drop of 8 against 1 is just significant (p = 0.039). With 6 worse and 1 better, n = 7 and p = 2 x 8 / 128 = 0.125: the gate would only warn. A small golden set cannot prove small differences; that is why the other signals exist.
- **Cheaper is not a reason.** All three candidates are cheaper. Only one is also as good.

## Another way

Build the table of the current model first and fill one column per rule for each candidate, as above. Run the program afterwards and compare line by line; if a number differs, the denominator (answered cases, answerable cases, all cases) is the usual cause.
