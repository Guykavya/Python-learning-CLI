## Walk-through

| series | max abs | weekly rule | lag 8 | lag 1 | label |
|---|---|---|---|---|---|
| A | 0.13 < 0.2 | not reached | | | white noise |
| B | 0.98 | 0.92 > 0.93? no | 0.91 ≥ 0.9 | | trend |
| C | 0.89 | 0.89 ≥ 0.5, > 0.40, > 0.39: yes | | | weekly pattern |
| D | 0.97 | 0.75 > 0.78? no | 0.71 < 0.9 | 0.97 ≥ 0.9 | random walk |

## The lesson

White noise has no autocorrelation; a weekly pattern gives a peak at lag 7 and a mirror-image dip at lags 3-4; a trend and a random walk both keep the
autocorrelation high for many lags. This rule separates them only by how fast the values fall, which is a rule of thumb: a better test is to **difference** the series
and look at the ACF again (a random walk becomes white noise, a trend plus noise becomes an alternating pattern) or to run the ADF test (chapter section 3.3).
