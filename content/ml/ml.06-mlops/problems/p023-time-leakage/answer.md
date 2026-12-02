## Model answer

**1. Why it looks so good.** `tickets_total_naive` counts tickets over the whole log, including the ones **after** `t0`. Churners call
support to cancel, so the number of tickets after `t0` is almost a copy of the label ("this customer churned"). In training and in the
offline test the model sees that future information, so the AUC is 0.882. In production, at prediction time, those tickets do not
exist yet: only the tickets before `t0` do, and their real signal is weak (AUC 0.516, close to a coin flip). The model was
accurate for the wrong reason, and the trained weight is applied to a feature that no longer carries the answer.

**2. Why nothing failed.** The code is correct and the numbers are valid: the feature has the right type and range, the pipeline
runs, the service answers. It is a **data** problem, not a code problem, so unit tests do not see it (it is the same kind of silent
failure as training-serving skew). A good review would hint at it: one feature that explains almost all of the performance, an AUC far
above what the business domain allows, a feature importance dominated by a "total" or "ever" column, and a score distribution that
changes sharply when the feature is computed honestly.

**3. Two ways to catch it.**
- *Split by time*, not at random: train on the past, test on the future (or evaluate with `TimeSeriesSplit`). A leaking feature that
  uses "the whole log" collapses when the test period's future is not available.
- *Point-in-time features*: compute every feature "as of" `t0` (filter the events by `event_time < t0`, use `pd.merge_asof`, or a feature
  store with point-in-time joins). Then compare the offline score of the honest features with the naive ones: a large gap is the leak.
- Also acceptable: replay a few days of production inputs through the model and compare the scores with what the offline pipeline gave
  for the same customers.

**4. The test for every feature.** "For each training row, can I name the moment the prediction would have been made, and does this
feature use only data that existed before that moment?"

**Checklist: your answer should mention**
- [ ] ★ the feature counts tickets from after `t0` (the future), which are almost the label
- [ ] correct code with invalid information, so no test fails and nothing crashes
- [ ] review hints: one feature carries almost all performance; an AUC too good for the domain
- [ ] ★ catch it with a **time-based split** and **point-in-time (as-of)** feature computation
- [ ] the per-feature test: name the prediction moment; does the feature use only data before it?

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
