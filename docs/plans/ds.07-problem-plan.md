# Problem plan: ds.07 Time-series forecasting (35 problems)

Rules: [README.md](README.md) (shared rules, R1–R5) and [dsa.07-problem-plan.md](dsa.07-problem-plan.md) (table format).
Function style (`from solution import f`). Ids `ds.07.p001` … `p035`, folder `pNNN-slug`. Requires ds.04. Libraries: NumPy, pandas,
SciPy, scikit-learn, statsmodels. **Prophet, pmdarima, sktime, LightGBM are not installed.**

**Mix:** 12 drill, 12 applied, 8 deep, 3 challenge. **Kinds:** 24 code, 7 trace, 4 explain.
**assessment:** explain = p015, trace = p010, fix = p019, build = p035.
**★ core set (write first, 14):** 1, 4, 7, 9, 10, 12, 13, 15, 16, 19, 22, 26, 30, 35. The outcome (backtest and show whether it
beats seasonal naive) is p12–p17 and p35.

**Testing notes**
- Forecaster signature from the chapter: `f(y_train, h, X_tr=None, X_future=None) -> np.ndarray of length h`; `backtest(y, forecaster,
  h, initial, step, window, X)` returns a long DataFrame (origin, horizon, date, actual, forecast). Problems reuse these names.
- Data: `make_demand(start, n_days, seed)` (§2.1: daily sales, weekly + yearly seasonality, promos, holidays) in `conftest.py`, usually
  with `n_days=730`; tiny inline series (≤ 14 values) for hand-checked answers.
- **Spike results (2026-11-18, under the 1 GiB cap):** statsmodels tsa import 1.1 s; Holt-Winters (m = 7, n = 1,000) 0.23 s per fit;
  `SARIMAX((1,0,1),(0,1,1,7))` on 1,000 days ≈ 1.0 s per fit; ARIMA(1,1,1) 0.05 s. **`SARIMAX` with a seasonal period of 52 failed with
  a MemoryError** (state dimension 105). Rules: seasonal periods ≤ 12 in tests; SARIMAX backtests ≤ 5 origins, Holt-Winters ≤ 15,
  from-scratch models as many as needed.
- Most model problems are **from scratch** (SES, Holt, seasonal naive, drift, direct GBM features) and are compared with statsmodels
  at a fixed `alpha` (`ExponentialSmoothing(...).fit(smoothing_level=a, optimized=False)`), which is deterministic (R3).
- Leakage is checked with the chapter's `assert_no_lookahead(make_features, series, cuts)`: features at time t must not change when the
  series after t is altered. The tests apply it to the learner's feature function.
- `HistGradientBoostingRegressor(max_iter=100)` stands in for LightGBM.

## A. What is different, and the components (Ch. 1–3)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 1 | Future index for a horizon ✅ | drill | code | `future_index(y_train, h)` returns the next h daily dates after the last training date; works across a month/year boundary | 2 of 8 asserts have no message (line 17: `isinstance(idx, pd.DatetimeIndex) and le`), so a failure names no mistake; 2 assert messages are under 28 chars and do not name the likely mistake. | isinstance or type checks may pin the return type; confirm they only test what the statement promises and accept array-likes via np.asarray. |
| 2 | Additive decomposition by moving averages ✅ | applied | code | `decompose(y, m)` (centred MA trend, seasonal means of the detrended series centred to sum 0, remainder); matches `seasonal_decompose(model="additive", period=m)` where both are defined | 1 of 10 asserts have no message (line 31: `np.allclose(r, [nan, 0, 0, 0, 0, 0, 0, 0`), so a failure names no mistake; no test that inputs are left unmodified. | isinstance or type checks may pin the return type; confirm they only test what the statement promises and accept array-likes via np.asarray. |
| 3 | Trend and seasonality strength ✅ | deep | code | `strength(component, remainder)` = `max(0, 1 − var(R)/var(C+R))`; strong weekly season in `make_demand` > 0.6; white noise ≈ 0 | 1 of 8 asserts have no message (line 51: `seasonal_strength(y, 7) > 0.97`), so a failure names no mistake; 2 assert messages are under 28 chars and do not name the likely mistake. | isinstance or type checks may pin the return type; confirm they only test what the statement promises and accept array-likes via np.asarray; exact float equality on some values; use approx comparisons. |
| 4 | Autocorrelation by hand ✅ | drill | code | `acf(y, nlags)`; equals `statsmodels.tsa.stattools.acf(y, nlags, fft=False)`; lag 7 peak on weekly data | 2 of 6 asserts have no message (line 26: `a[7] > 0.8 and a[3] < 0.2`), so a failure names no mistake; no test that inputs are left unmodified. | Parity tolerance 1e-10 against the library rejects numerically different but valid routes (solver, summation order); loosen to about 1e-6 or compare predictions. |
| 5 | Read the ACF ✅ | drill | trace | `⚠ HAND-TRACE` ACF values of 4 inline series printed by given code (rounded): label each white noise / trend / weekly / random walk using the given rule | Hand-trace verified (running the code reproduces expected.txt); solution.md has no another-way note (e.g. a shortcut check). | Accepts only the exact printed text; allow whitespace/rounding-insensitive matching and add an optional follow-up edit-the-input-and-predict variant; add a third hint that traces the first line. |
| 6 | Why shuffled CV fails on time series ✅ | deep | explain | autocorrelation lets a random fold "see" its neighbours; why rolling origins are needed; checklist: "neighbours leak", "future in training", "rolling origin" | Answer.md checklist has 7 items but the statement shows no example of a good answer length or shape; solution.md has no another-way note. | Self-graded against the checklist, so any wording works; add an optional audience variant (manager versus analyst) and a hint that lists the concepts to cover. |

## B. Baselines and metrics (Ch. 4)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 7 | The six baselines ✅ | drill | code | `f_mean`, `f_naive`, `f_snaive`, `f_drift`, `f_savg`, `f_snaive_drift` on a 14-value inline series; exact hand values | No test that inputs are left unmodified. | Add an optional harder variant of `f_mean` (larger input, NaN values or Series input) and keep a loop-based and a vectorised route both passing. |
| 8 | Forecast errors ✅ | drill | code | `mae`, `rmse`, `mape` (raises on zero actuals), `smape`, `bias`; inline exact values | No test that inputs are left unmodified. | isinstance or type checks may pin the return type; confirm they only test what the statement promises and accept array-likes via np.asarray; exact float equality on some values; use approx comparisons. |
| 9 | MASE ✅ | applied | code | `mase(y_true, y_pred, y_train, m)` scaled by in-sample seasonal-naive MAE; seasonal naive on its own train has MASE 1 in-sample | No test that inputs are left unmodified. | Seeded data pins one stream; assert statistical bands so any valid sampler or ordering passes. |
| 10 | Trace the baselines ✅ | drill | trace | `assessment = "trace"`; `⚠ HAND-TRACE` a 10-day series and h = 3: print the naive, seasonal-naive (m = 7) and drift forecasts | Hand-trace verified (running the code reproduces expected.txt); solution.md has no another-way note (e.g. a shortcut check). | Accepts only the exact printed text; allow whitespace/rounding-insensitive matching and add an optional follow-up edit-the-input-and-predict variant; add a third hint that traces the first line. |
| 11 | When percentage errors lie ✅ | deep | trace | `⚠ HAND-TRACE` two forecasts on a series with a day of 1 sale: print MAPE and sMAPE for each; MAPE prefers the worse forecast | Hand-trace verified (running the code reproduces expected.txt); solution.md has no another-way note (e.g. a shortcut check). | Accepts only the exact printed text; allow whitespace/rounding-insensitive matching and add an optional follow-up edit-the-input-and-predict variant; add a third hint that traces the first line. |

## C. Backtesting (Ch. 5)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 12 | Rolling origins ✅ | drill | code | `origins(n, initial, step, h)` returns the cut points; the last forecast ends within the series; no origin before `initial` | No test that inputs are left unmodified. | Add an optional harder variant of `origins` (larger input, NaN values or Series input) and keep a loop-based and a vectorised route both passing. |
| 13 | A general backtest ✅ | applied | code | `backtest(y, forecaster, h, initial, step, window)`; long-format result; each forecast only saw data before its origin (the test passes a spy forecaster that records `y_train.index[-1]`) | 2 of 14 asserts have no message (line 37: `list(first["date"]) == list(y.index[100:`), so a failure names no mistake. | isinstance or type checks may pin the return type; confirm they only test what the statement promises and accept array-likes via np.asarray. |
| 14 | Error by horizon ✅ | applied | code | `by_horizon(results, names)`; for naive, error grows with horizon on a random walk | 1 of 6 asserts have no message (line 40: `np.allclose(out["b"], [0, 0]) and np.all`), so a failure names no mistake; no test that inputs are left unmodified. | Seeded data pins one stream; assert statistical bands so any valid sampler or ordering passes. |
| 15 | Explain a backtest result ✅ | deep | explain | `assessment = "explain"`; from a printed `summarise` table and `skill_ci` (in `problem.md`), explain whether the model beats seasonal naive, how sure we are, and what the expanding vs sliding window choice changes; checklist | Answer.md checklist has 7 items but the statement shows no example of a good answer length or shape; solution.md has no another-way note. | Self-graded against the checklist, so any wording works; add an optional audience variant (manager versus analyst) and a hint that lists the concepts to cover. |
| 16 | Skill score with an error bar ✅ | applied | code | `skill_ci(bt_model, bt_base, n_boot, seed)` resamples **origins** (not days); returns skill and 95% CI; a copy of the baseline has skill 0 with a CI around 0 | 2 of 9 asserts have no message (line 38: `all(isinstance(v, float) for v in a)`), so a failure names no mistake; no test that inputs are left unmodified. | isinstance or type checks may pin the return type; confirm they only test what the statement promises and accept array-likes via np.asarray. |
| 17 | The verdict ✅ | applied | code | `verdict(name, bt_model, bt_base)` returns `"beats"`, `"no better"` or `"worse"` from the CI; three constructed cases | 1 of 8 asserts have no message (line 49: `{verdict("a", make_bt(0.5 * eb), make_bt`), so a failure names no mistake; no test that inputs are left unmodified. | Seeded data pins one stream; assert statistical bands so any valid sampler or ordering passes. |

## D. Future-data leakage (Ch. 6)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 18 | The truncation test ✅ | applied | code | `assert_no_lookahead(make_features, series, cuts)` raises `AssertionError` naming the column and cut when a feature changes after truncation; passes `good_features`, catches `leaky_features` | 1 of 10 asserts have no message (line 44: `assert_no_lookahead(lambda s: good_featu`), so a failure names no mistake; no test that inputs are left unmodified. | isinstance or type checks may pin the return type; confirm they only test what the statement promises and accept array-likes via np.asarray. |
| 19 | Fix the leaky feature table ✅ | applied | code | `assessment = "fix"`; given `make_features` with a centred rolling mean, `shift(-1)` and a full-series standardisation; tests: truncation test passes, holdout MAE becomes honest (worse than the leaky one, within a band) | No defect found by the scan (messages, edge cases, hints and another-way all present). | Parity tolerance 1e-09 against the library rejects numerically different but valid routes (solver, summation order); loosen to about 1e-6 or compare predictions; isinstance or type checks may pin the return type; accept array-likes via np.asarray. |
| 20 | Known-future or unknown-future? ✅ | drill | trace | `⚠ HAND-TRACE` given 8 covariates (promo calendar, holiday, temperature, yesterday's sales …), print which ones a given rule allows at forecast time | Hand-trace verified (running the code reproduces expected.txt); solution.md has no another-way note (e.g. a shortcut check). | Accepts only the exact printed text; allow whitespace/rounding-insensitive matching and add an optional follow-up edit-the-input-and-predict variant; add a third hint that traces the first line. |

## E. Exponential smoothing and ARIMA (Ch. 7–8)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 21 | Simple exponential smoothing ✅ | drill | code | `ses_fit(y, alpha, level0)` returns levels and the flat forecast; equals statsmodels `SimpleExpSmoothing(...).fit(smoothing_level=alpha, optimized=False)` with the same initial level | No edge-case input (empty, single row, ties, constant column) is tested; no test that inputs are left unmodified. | Parity tolerance 1e-09 against the library rejects numerically different but valid routes (solver, summation order); loosen to about 1e-6 or compare predictions. |
| 22 | Alpha is a memory length ✅ | drill | trace | `⚠ HAND-TRACE` SES on 5 values with alpha 0.5, level0 = first value: print each level | Hand-trace verified (running the code reproduces expected.txt); solution.md has no another-way note (e.g. a shortcut check). | Accepts only the exact printed text; allow whitespace/rounding-insensitive matching and add an optional follow-up edit-the-input-and-predict variant; add a third hint that traces the first line. |
| 23 | Holt-Winters by hand ✅ | deep | code | `holt_winters_additive(y, alpha, beta, gamma, m, init)` recursions; matches statsmodels `ExponentialSmoothing(..., initialization_method="known")` with the same initial states within 1e-8 | 1 of 8 asserts have no message (line 57: `len(fc) == 0 and len(fitted) == 3`), so a failure names no mistake. | isinstance or type checks may pin the return type; confirm they only test what the statement promises and accept array-likes via np.asarray. |
| 24 | Backtest Holt-Winters ✅ | applied | code | `f_hw` (§7.4, log scale, damped) in `backtest` with ≤ 10 origins on 730 days; beats naive; result compared with seasonal naive | 1 of 6 asserts have no message (line 63: `hw["origin"].nunique() == 8`), so a failure names no mistake; only 2 test function(s); add an edge case (empty, single, ties or constant input). | isinstance or type checks may pin the return type; confirm they only test what the statement promises and accept array-likes via np.asarray. |
| 25 | AR(1) from scratch ✅ | applied | code | `fit_ar1(y)` by least squares (`y_t = c + φ y_{t−1}`); φ within 0.05 of the true 0.7; forecast decays towards the mean | 1 of 8 asserts have no message (line 30: `isinstance(c, float) and isinstance(phi,`), so a failure names no mistake; no test that inputs are left unmodified. | isinstance or type checks may pin the return type; confirm they only test what the statement promises and accept array-likes via np.asarray. |
| 26 | Choose an ARIMA order by AIC ✅ | deep | code | `best_order(y, candidates)` fits each `ARIMA` and returns the lowest AIC; on a simulated AR(2) the answer has p = 2 (≤ 6 candidates, monthly-size series) | No test that inputs are left unmodified. | Seeded data pins one stream; assert statistical bands so any valid sampler or ordering passes. |

## F. Machine learning for forecasting (Ch. 9)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 27 | Turning a series into a table ✅ | applied | code | `lag_table(y, lags, rolls)` with only past values (truncation test passes); rows with incomplete lags dropped | 2 of 10 asserts have no message (line 32: `np.allclose(t, [9, 8, 10])`), so a failure names no mistake. | isinstance or type checks may pin the return type; confirm they only test what the statement promises and accept array-likes via np.asarray. |
| 28 | Direct strategy ✅ | deep | code | `direct_forecast(y, h, make_model)` fits one model per horizon k on target `y[t+k]`; length h; each model trained only on data before the origin | 1 of 7 asserts have no message (line 48: `np.array_equal(y, keep)`), so a failure names no mistake. | Seeded data pins one stream; assert statistical bands so any valid sampler or ordering passes. |
| 29 | Recursive compounding ✅ | deep | trace | `⚠ HAND-TRACE` a recursive AR rule `ŷ_{t+1} = 0.5·y_t + 10` from y = 40: print 4 forecasts, showing how errors would compound | Hand-trace verified (running the code reproduces expected.txt); solution.md has no another-way note (e.g. a shortcut check). | Accepts only the exact printed text; allow whitespace/rounding-insensitive matching and add an optional follow-up edit-the-input-and-predict variant; add a third hint that traces the first line. |
| 30 | Predict the change, not the level ✅ | challenge | code | `f_gbm_relative(y_train, h, ...)` predicts `y / rolling level`; on a trending series it beats the raw-level GBM in a ≤ 6-origin backtest (trees cannot extrapolate) | 2 of 6 asserts have no message (line 60: `rel["origin"].nunique() == 4`), so a failure names no mistake. | isinstance or type checks may pin the return type; confirm they only test what the statement promises and accept array-likes via np.asarray. |

## G. Intervals, combining, drift (Ch. 10–11)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 31 | Pinball loss and coverage ✅ | drill | trace | `⚠ HAND-TRACE` given `pinball(y, q, tau)` and `coverage(y, lo, hi)`, print the pinball loss of a 0.1- and a 0.9-quantile forecast on 4 inline values, and the coverage of an inline interval Hand-trace verified (running the code reproduces expected.txt); solution.md has no another-way note (e.g. a shortcut check). | Accepts only the exact printed text; allow whitespace/rounding-insensitive matching and add an optional follow-up edit-the-input-and-predict variant; add a third hint that traces the first line. |
| 32 | Empirical intervals from past errors ✅ | challenge | code | `empirical_interval(bt_cal, bt_new, level)` adds per-horizon error quantiles; coverage on new origins within 0.07 of the level | 1 of 6 asserts have no message (line 41: `lo[0] < 50 < hi[0]`), so a failure names no mistake; no test that inputs are left unmodified. | Seeded data pins one stream; assert statistical bands so any valid sampler or ordering passes. |
| 33 | Combining forecasts ✅ | applied | explain | why the simple average of seasonal naive and Holt-Winters often beats both (errors partly cancel), when it does not (one forecast much worse, errors correlated), and why fitted weights overfit with few origins; uses a printed backtest table; checklist Answer.md checklist has 6 items but the statement shows no example of a good answer length or shape; solution.md has no another-way note. | Self-graded against the checklist, so any wording works; add an optional audience variant (manager versus analyst) and a hint that lists the concepts to cover. |
| 34 | Tracking signal ✅ | drill | explain | what a tracking signal beyond ±4 means and how the retraining policy reacts (§11.3–11.4); uses printed values; checklist | Answer.md checklist has 7 items but the statement shows no example of a good answer length or shape; solution.md has no another-way note. | Self-graded against the checklist, so any wording works; add an optional audience variant (manager versus analyst) and a hint that lists the concepts to cover. |

## H. Project (Ch. 12)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 35 | Sales forecasting with an honest backtest ✅ | challenge | code | `assessment = "build"`; `forecast_study(y, X)` returns the backtest summary (baselines + one model of the learner's choice), skill vs seasonal naive with CI, and the verdict; tests: no look-ahead (spy forecaster), origins correct, seasonal naive included, verdict consistent with the CI; on `make_demand(n_days=730, seed=…)` for 2 seeds | 6 of 29 asserts have no message (line 59: `list(study["backtests"]) == NAMES`), so a failure names no mistake. | Parity tolerance 1e-09 against the library rejects numerically different but valid routes (solver, summation order); loosen to about 1e-6 or compare predictions; isinstance or type checks may pin the return type; accept array-likes via np.asarray. |

## Module summary

- Review of 35 problems, done by static scan (AST of tests, file structure, trace outputs re-run) plus a skim of selected problems; not every problem was read in full.
- Bare asserts (no message) are the most common test defect: 17 code problems have some; fix first (most bare asserts): p035(6), p030(2), p027(2), p016(2), p013(2), p004(2).
- Hints without any pseudocode step in 11 problems (e.g. p005, p006, p010, p011, p015, p020); solution.md lacks an another-way note in 11 and a cost statement in 9.
- Thin tests (two functions or fewer): p024.
- Terse assert messages: p001, p003.


## Counts check

Tiers: drill 12 (1, 4, 5, 7, 8, 10, 12, 20, 21, 22, 31, 34), applied 12 (2, 9, 13, 14, 16, 17, 18, 19, 24, 25, 27, 33),
deep 8 (3, 6, 11, 15, 23, 26, 28, 29), challenge 3 (30, 32, 35).
Kinds: trace 7 (5, 10, 11, 20, 22, 29, 31), explain 4 (6, 15, 33, 34), code 24.
Assessment: explain p015, trace p010, fix p019, build p035 — exactly one each.

## Risks and open questions

- Holt-Winters initial states: statsmodels' `initialization_method="known"` needs `initial_level`, `initial_trend`, `initial_seasonal`;
  p023's `problem.md` must give them and the exact recursion convention (the chapter's §7.2).
- Never use `seasonal_periods=365` or `SARIMAX` with m > 12 in tests (MemoryError under the cap; see spike).
- `make_demand(n_days=1461)` makes slower tests; use 730 unless yearly seasonality is the point.

## Decisions while writing (2026-11-27)

- Forecasters return NumPy arrays of length `h` (the plan's signature); the baselines of p007 take `X_tr`/`X_future` and ignore them so they plug into `backtest`.
- p018/p019: the truncation test cannot see a feature that uses **today's** value (`s.rolling(7).mean()` without shift looks the same on the truncated series; the chapter's own output does not flag `roll7_now`).
  p018 documents this limit; p019 adds a second check that changes `s[t]` and requires row `t` to stay put. p018 raises `AssertionError` naming the first failing cut and every offending column.
- p023: statsmodels 0.15 `ExponentialSmoothing(...).forecast()` uses the **pre-update** seasonal state at step `m` (the first step that reuses a season already forecast), unlike the textbook formula; fitted values match to 1e-13.
  Tests compare fitted values and the first six forecast steps with statsmodels, steps beyond with a periodicity property, and a small hand-computed example (m = 2).
- p026: AR(2) with (0.6, -0.5), n = 500; AIC picks p = 2 on seeds 0-2 (it picks 3 on roughly one seed in six, so the seeds are fixed).
- p030: HistGradientBoosting is shift-equivariant, so scaling the series by 10 scales the forecast by 10 for the raw-level model too; the test asks it only of the relative model. MAE ratio relative/raw: 0.69, 0.57, 0.68.
- p032: coverage tolerance 0.05 on a 3,000-day stationary series (207 origins); the plan's 0.07 was too loose and 1,500 days gave deviations up to 0.071.
- p035: `forecast_study(y, X, model, h, initial, step)` returns a dict (protocol, backtests, summary, ci, verdict, best_baseline, ci_best, verdict_best); `model=None` means the learner's own default (Holt-Winters in the reference).
