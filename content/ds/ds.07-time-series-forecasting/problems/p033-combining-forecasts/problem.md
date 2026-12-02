# Combining forecasts

Chapter section 11.1. The chapter averaged the backtest forecasts of several models on the same 32 origins (daily sales, h = 14). MAE of each, and of the averages:

| forecast | MAE | skill vs seasonal naive |
|---|---|---|
| average of SARIMAX + GBM direct | 15.80 | +0.494 |
| SARIMAX + promo/holiday | 16.30 | +0.478 |
| GBM direct | 16.65 | +0.467 |
| average of 3 models (SARIMAX, GBM, Holt-Winters) | 16.90 | +0.459 |
| average of all 4 (adds the 4-week seasonal average) | 18.53 | +0.407 |
| Holt-Winters (log, damped) | 22.73 | +0.273 |
| seasonal average (4 weeks) | 26.41 | +0.155 |

The average of three against the best single model (SARIMAX): skill −0.037, 95% interval [−0.099, +0.022] ("not distinguishable").

Write an explanation (about 200-300 words) in `answer.md`:

1. why the simple average of **two strong, different** models beat both of them (what partly cancels?);
2. why adding a **weaker** member made it worse, and what the table says about the average of all four;
3. when averaging does **not** help (think of how different the errors are and how good each member is);
4. why weights **fitted on the backtest** are risky when there are only 32 origins, and what simple rule the chapter recommends.

## After you answer

Compare with the model answer and tick the checklist.
