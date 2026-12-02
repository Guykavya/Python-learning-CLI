## Model answer

The tracking signal is `Σ(actual − forecast) / MAE so far`. The numerator is the **accumulated signed error**: errors of both signs cancel if the forecast is unbiased, and add up if it is not. Dividing by the mean absolute error expresses that accumulation in
units of "typical errors", so it is scale-free: a signal of −5 means "the forecasts have been too high by the total of about five typical misses", whether the series is in units or in thousands, which is why one limit of about ±4 works for any series.

With `error = actual − forecast`, a large **negative** value means the forecast is persistently **too high**. The Holt-Winters forecast stays within normal limits (+1.0 to −1.8) for most of the history and then falls below −4 in July 2024 (−4.99) and again in October (−5.08): from mid-2024 the
model is systematically over-forecasting. That fits what happened to the series: its growth slowed down, and the damped trend of a model fitted on the earlier history keeps assuming growth. The alarm is raised long before anyone studies a backtest.

A sensible response is to **retrain**: on a schedule (cheap models), **on a trigger** such as this signal beyond ±4 (expensive models), or with a sliding window when old data is actively misleading. The chapter's window experiment shows that for Holt-Winters a sliding window brings **no gain**
(expanding 22.73 against 22.82 to 23.87) because the model already forgets the distant past, so the better fix is a refit with the new level or a model that can see the change, not a shorter window.

A single value beyond ±4 should be checked, not obeyed: a one-off event (a holiday, a stock-out) can push the cumulative signal across the limit, so look at whether it **stays** there for several origins (here July and October) before retraining.

**Checklist: your answer should mention**
- [ ] ★ cumulative signed error divided by the mean absolute error so far
- [ ] scale-free, so ±4 works for any series
- [ ] ★ negative with `actual − forecast` = forecast too high; the table: below −4 from July 2024
- [ ] the cause: growth slowed down, the damped trend keeps assuming growth (drift)
- [ ] retraining policies: schedule, trigger, sliding window
- [ ] sliding windows did not help Holt-Winters (it forgets by itself)
- [ ] verify that the alarm persists before acting

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
