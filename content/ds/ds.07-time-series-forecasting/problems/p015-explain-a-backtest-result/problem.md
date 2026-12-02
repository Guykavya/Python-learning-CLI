# Explain a backtest result

Chapter sections 5.4 to 5.8, 7.4 and 11.4. Your colleague hands you this backtest of **Holt-Winters** (log scale, damped trend) and says: *"It beats the baseline, ship it."* The
protocol: daily sales of one product, horizon 14 days, 32 origins every 14 days, expanding window, a new fit at every origin, forecasts for 2023-09-28 to 2024-12-18. These numbers were measured on the chapter's data.

| model | MAE | MASE | bias (forecast − actual) | skill vs seasonal naive |
|---|---|---|---|---|
| Holt-Winters (log, damped) | 22.73 | 1.004 | +0.04 | +0.273 |
| seasonal average (4 weeks) | 26.41 | 1.167 | +1.22 | +0.155 |
| seasonal naive | 31.25 | 1.381 | +2.30 | 0.000 |
| naive | 47.02 | 2.078 | −28.37 | −0.505 |

Skill is `1 − MAE_model / MAE_seasonal naive`. A paired bootstrap over whole origins (4,000 resamples) gives 95% intervals:

```text
Holt-Winters vs seasonal naive:    skill +0.273   [+0.201, +0.342]
Holt-Winters vs seasonal average:  skill +0.139   [+0.089, +0.190]
seasonal average vs seasonal naive: skill +0.155  [+0.064, +0.233]
seasonal naive + drift vs seasonal naive: skill −0.002  [−0.007, +0.002]
```

The same Holt-Winters model with a **sliding** training window instead of an expanding one:

| training window | backtest MAE | bias |
|---|---|---|
| expanding | 22.73 | +0.04 |
| sliding 540 days | 22.82 | +0.10 |
| sliding 365 days | 22.84 | −0.16 |
| sliding 240 days | 23.87 | +1.29 |

Write an explanation (about 250-350 words) in `answer.md`:

1. Does Holt-Winters beat seasonal naive? How sure are you, and what does the interval tell you that the point estimate does not?
2. Does it beat the **best simple** forecaster? Say which that is and what the second interval shows.
3. Why resample **origins** (not days), and why must every model be scored on the **same** origins?
4. What does the window comparison tell you about this model, and about when a sliding window helps?
5. What else would you ask the colleague for before shipping (think of the chapter's checklist: horizon, error by horizon and origin, the worst cases, drift)?

This problem is the module's `explain` assessment.

## After you answer

Compare with the model answer and tick the checklist.
