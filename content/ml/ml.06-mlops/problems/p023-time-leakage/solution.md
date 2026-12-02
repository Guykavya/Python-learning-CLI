## Approach

Leakage means the training data contains information that will not exist when the model is used. Time leakage is the most common form:
a feature computed over a period that extends past the prediction time. Start from the moment of prediction and ask, for each input,
what existed then.

## Code

There is no code here; the chapter's section 6.4 builds the event log and shows both AUCs. The honest feature in pandas is a filter,
`events[events.time < t0].groupby("customer_id").size()`, or `pd.merge_asof` for the most recent value before `t0`.

## Complexity

Point-in-time joins cost more than a plain aggregate (one lookup per prediction time), which is why teams use a feature store; the cost
of not doing it is a model that looks good and fails in production.

## Another way

Backtest the whole pipeline in time order: for each month, train on all data before it and score the month, then compare the metrics
with the random-split metrics. A big gap between the random-split and the time-split score is a strong warning sign, even when you do
not know yet which feature causes it.
