# Why shuffled CV fails on time series

Chapter sections 3.4 and 6.3. The chapter forecast daily sales one day ahead with the same gradient-boosting model and the same legitimate past-only features,
and changed only how the error was measured (mean absolute error, in units sold):

| evaluation scheme | one-day-ahead MAE |
|---|---|
| fit on the first three years, test on the last year (**time split**) | 20.43 |
| **random 5-fold** cross-validation | 16.10 |
| reference: seasonal naive on the same last year | 30.75 |

Write an explanation (about 200-300 words) in `answer.md`:

1. why the random 5-fold number is **too good**, although none of the features looks at the future (what does a test day's neighbourhood in the training set give the model?);
2. what a **leak in the split** is, as opposed to a leak in a feature;
3. what the **effective sample size** of an autocorrelated series has to do with it;
4. what scheme to use instead (the picture of a rolling-origin backtest) and what it guarantees;
5. why a 21% "improvement" caused by the scheme is dangerous.

## After you answer

Compare with the model answer and tick the checklist.
