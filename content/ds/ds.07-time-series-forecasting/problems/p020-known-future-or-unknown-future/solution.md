## Walk-through

At `h = 7`: the three planned/known columns are usable; the temperature forecast only looks 3 days ahead (3 < 7); the two outcomes are never usable as future features; lag 1 refers to a day that is
still in the future at the origin (1 < 7), lags 7 and 14 are old enough: 5 usable. At `h = 2` the temperature forecast reaches far enough (3 ≥ 2): 6 usable.

## The lesson

Sort every column into **known in advance**, **unknown but forecastable** or **unknown**. The classic trap is training with the **actual** temperature and deploying with its **forecast**: the model learns to trust a
better signal than it will ever get. Backtest with the covariates as they were available at each origin (forecast-quality values), and use lags at least `h` days old.
