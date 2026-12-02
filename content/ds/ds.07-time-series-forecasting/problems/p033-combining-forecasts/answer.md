## Model answer

SARIMAX and the direct gradient-boosting model are both strong (MAE 16.30 and 16.65) and are built very differently: one is a statistical model with differencing and regressors, the other a tree model on lag and calendar features. Their **errors are only partly
correlated**, so when one overshoots the other often does not, and in the average the independent parts cancel while the common part stays. The average's MAE of 15.80 is lower than either (+0.494 skill against +0.478 and +0.467).

Adding Holt-Winters (22.73) puts a clearly **weaker** forecaster into the average: the three-model average (16.90) is no better than the best single model (the interval [−0.099, +0.022] contains 0), and the average of all four, with the 4-week seasonal
average (26.41) as well, is clearly worse (18.53). Averaging in a poor forecaster averages in its errors. Combining works for members that are **each competitive** on the backtest.

It does not help when the members make the **same** errors (an average of two forecasts that copy the same weekly pattern is just that pattern), or when one member is much worse than the others, or when there is no real diversity between them.

Weights fitted on the backtest tend to **chase noise**: with only 32 origins, the weights that minimise the backtest error are partly fitted to luck, and a backtest used to choose them can no longer judge the result (it needs a final untouched period). The chapter's advice: a **simple average** of the few members that are competitive; it is hard to beat and cannot overfit.

**Checklist: your answer should mention**
- [ ] ★ the two strong models are different in kind, so their errors partly cancel
- [ ] numbers: 15.80 against 16.30 and 16.65
- [ ] a weaker member (Holt-Winters, seasonal average) pulls the average down: 16.90, 18.53
- [ ] ★ combine only members that are each competitive
- [ ] no gain when errors are highly correlated or one member is much worse
- [ ] fitted weights overfit with few origins; use a simple average; keep a sealed final period

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
