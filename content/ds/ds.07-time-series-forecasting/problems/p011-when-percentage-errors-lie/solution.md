## Walk-through

| | MAE | MAPE | sMAPE |
|---|---|---|---|
| A | 0.5 | 0.500 | 0.250 |
| B | 30 | 0.300 | 0.333 |

MAE and sMAPE prefer A; MAPE prefers B, a forecast that is off by 40 units on three days out of four.

## The lesson

MAPE divides by the actual, so one tiny actual value turns a 2-unit miss into a 200% error that outweighs three 40% errors, and it is also asymmetric (an
under-forecast costs at most 100%, an over-forecast has no ceiling, so minimising MAPE pushes forecasts low). Use MAE or RMSE for decisions in the series' own units, MASE to
compare across series, and report bias; avoid MAPE unless the series is large and strictly positive. sMAPE is calmer here but is also unstable near 0.
