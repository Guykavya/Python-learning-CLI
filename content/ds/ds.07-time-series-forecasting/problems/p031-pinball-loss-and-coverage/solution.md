## Walk-through

- `τ = 0.1`: losses `1.8, 0.2, 0.5, 0.5` → mean `0.75`.
- `τ = 0.9`: losses `0.5, 0.5, 0.5, 1.8` → mean `0.825`.
- Coverage: 10 is below its lower bound 12; 20 and 30 are inside; 40 is above its upper bound 38 → `2/4 = 0.5`.
- The nominal level is `0.9 − 0.1 = 0.8`.
- Last line: under-forecasting a truth of 120 with the 0.9-quantile costs `0.9 · 20 = 18` (nine times what over-forecasting by the same amount costs: `0.1 · 20 = 2`).

## The lesson

The 80% interval covered only 50% of the actuals: it is **overconfident** (too narrow). Coverage says whether an interval is honest; the pinball loss scores each quantile and is minimised, on average, by the true quantile, because
the asymmetric penalty makes a high quantile lean high (under-forecasting is expensive) and a low quantile lean low.
