# Problem plan: ds.09 Experimentation and causal inference (30 problems)

Rules: [README.md](README.md) (shared rules, R1–R5) and [dsa.07-problem-plan.md](dsa.07-problem-plan.md) (table format).
Function style (`from solution import f`). Ids `ds.09.p001` … `p030`, folder `pNNN-slug`. Requires ds.02. Libraries: NumPy, pandas,
SciPy, statsmodels (scikit-learn allowed for the propensity model only).

**Mix:** 10 drill, 10 applied, 7 deep, 3 challenge. **Kinds:** 21 code, 6 trace, 3 explain.
**assessment:** explain = p019, trace = p011, fix = p015, build = p030.
**★ core set (write first, 12):** 1, 3, 4, 6, 8, 11, 13, 15, 17, 19, 24, 30. Outcome (size an experiment and analyse it without
peeking errors): p6–p9, p17–p20, p30.

**Testing notes**
- Names follow the chapter's §12 library: `bucket`, `arm`, `two_prop_test`, `welch`, `n_per_arm_prop`, `n_per_arm_mean`, `mde_prop`,
  `srm_check`, `smd`, `dedupe`, `cuped`, `holm`, `benjamini_hochberg`, `obf_boundaries`, `decide`.
- **Exact checkers:** `statsmodels.stats.proportion.proportions_ztest`, `statsmodels.stats.power.NormalIndPower` /
  `zt_ind_solve_power` (sample size within 1% — the chapter's own test), `scipy.stats.ttest_ind(equal_var=False)`,
  `statsmodels.stats.multitest.multipletests(method="holm"/"fdr_bh")`, `scipy.stats.chisquare` for SRM.
- **Simulations are expensive in the chapter** (`sims=400_000` for boundaries, 20,000 for peeking). Tests use ≤ 4,000 simulations,
  vectorised with NumPy (no Python loop per simulated user), and tolerances that the reference meets on 5 seeds (e.g. false-positive
  rate of 5 peeks in 0.11–0.18; a single look in 0.035–0.065). The learner's function takes `sims` and `seed` arguments.
- Data: `sim_experiment(n, seed)` (§10) and the observational dataset of §11.3 with a **known true effect**, in `conftest.py`
  with n ≤ 60,000 rows (vectorised; fast).
- Bayesian A/B: Beta posteriors by `rng.beta` with ≤ 100,000 draws, or exactly with `scipy.stats.beta` where possible.

## A. Why randomise, and the anatomy of a test (Ch. 1–2)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 1 | Stable assignment by hashing ✅ | drill | code | `bucket(user_id, salt, n_buckets)` with `hashlib.sha256` (never `hash()`, which changes per process); `arm(user_id, salt, share)`; same user → same arm across calls and processes (subprocess check); shares within 1% on 100,000 ids; a different salt reshuffles | Timing assert is wall-clock and can flake on slow CI; use a generous bound or an operation count; 2 assert messages are under 28 chars and do not name the likely mistake. | Seeded data pins one stream; assert statistical bands so any valid sampler or ordering passes. |
| 2 | The naive comparison lies ✅ | drill | trace | `⚠ HAND-TRACE` the §1.2 example with 8 inline users (potential outcomes known): print the true average effect and the naive treated-minus-untreated difference when heavy users opt in | Hand-trace verified (running the code reproduces expected.txt); solution.md has no another-way note (e.g. a shortcut check). | Accepts only the exact printed text; allow whitespace/rounding-insensitive matching and add an optional follow-up edit-the-input-and-predict variant; add a third hint that traces the first line. |
| 3 | Test of two proportions ✅ | drill | code | `two_prop_test(x_c, n_c, x_t, n_t, alpha)` → lift, z, p, CI of the difference (unpooled CI, pooled z); equals `proportions_ztest` | 3 of 8 asserts have no message (line 15: `abs(r["diff"] - 0.006) < 1e-12 and abs(r`), so a failure names no mistake; no test that inputs are left unmodified. | Exact float equality on some values; use approx comparisons. |
| 4 | Welch test for means ✅ | drill | code | `welch(y_c, y_t, alpha)` → difference, CI, p; equals `ttest_ind(equal_var=False)`; Welch–Satterthwaite df | 1 of 6 asserts have no message (line 16: `abs(ours["diff"] - (yt.mean() - yc.mean(`), so a failure names no mistake; no edge-case input (empty, single row, ties, constant column) is tested. | Exact float equality on some values; use approx comparisons. |
| 5 | Significant but not important ✅ | drill | trace | `⚠ HAND-TRACE` four (lift, CI) results and a business threshold of +1 pp: print the decision the given `decide`-style rule prints for each (ship / don't ship / inconclusive) | Hand-trace verified (running the code reproduces expected.txt); solution.md has no another-way note (e.g. a shortcut check). | Accepts only the exact printed text; allow whitespace/rounding-insensitive matching and add an optional follow-up edit-the-input-and-predict variant; add a third hint that traces the first line. |

## B. Power and sample size (Ch. 4)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 6 | Sample size by formula ✅ | drill | code | `n_per_arm_prop(p1, delta, alpha, power)` and `n_per_arm_mean(sigma, delta, ...)`; within 1% of statsmodels `NormalIndPower().solve_power` (effect size from `proportion_effectsize`) | 1 of 7 asserts have no message (line 10: `abs(n_per_arm_prop(0.10, 0.005) - 57759.`), so a failure names no mistake; no edge-case input (empty, single row, ties, constant column) is tested. | Add an optional harder variant of `n_per_arm_prop` (larger input, NaN values or Series input) and keep a loop-based and a vectorised route both passing. |
| 7 | Verify power by simulation ✅ | applied | code | `simulate_power(p1, delta, n, sims, alpha, seed)` vectorised; at the formula's n the simulated power is 0.8 ± 0.03 | Timing assert is wall-clock and can flake on slow CI; use a generous bound or an operation count; 1 of 9 asserts have no message (line 16: `n == 57760`), so a failure names no mistake. | Seeded data pins one stream; assert statistical bands so any valid sampler or ordering passes. |
| 8 | Minimum detectable effect ✅ | applied | code | `mde_prop(p1, n, alpha, power)` by inverting the formula (bisection); `n_per_arm_prop(p1, mde_prop(p1, n)) ≈ n` (the chapter's test) | 1 of 6 asserts have no message (line 16: `d > 0`), so a failure names no mistake; no edge-case input (empty, single row, ties, constant column) is tested. | Add an optional harder variant of `n_per_arm_prop` (larger input, NaN values or Series input) and keep a loop-based and a vectorised route both passing. |
| 9 | Duration from traffic ✅ | applied | trace | `⚠ HAND-TRACE` given `duration_days(n_per_arm, arms, daily_users, eligible_share)` (rounds up to whole weeks, minimum 7), print the duration for 4 inline scenarios Hand-trace verified (running the code reproduces expected.txt); solution.md has no another-way note (e.g. a shortcut check). | Accepts only the exact printed text; allow whitespace/rounding-insensitive matching and add an optional follow-up edit-the-input-and-predict variant; add a third hint that traces the first line. |

## C. Variance reduction and awkward metrics (Ch. 5)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 10 | CUPED ✅ | applied | code | `cuped(y, x, treated, max_z)` with θ = cov(y, x)/var(x) from **pooled** data; the effect estimate stays unbiased (mean over seeds within the CI of the truth) and its standard error drops by ≈ `sqrt(1 − ρ²)` | 1 of 5 asserts have no message (line 32: `0.6 < np.std(adj) / np.std(raw) < 0.85`), so a failure names no mistake; no test that inputs are left unmodified. | Seeded data pins one stream; assert statistical bands so any valid sampler or ordering passes. |
| 11 | Trace CUPED by hand ✅ | drill | trace | `assessment = "trace"`; `⚠ HAND-TRACE` 6 users with pre-period x and outcome y (inline): print θ, each adjusted value and the adjusted means of the two arms, to 2 decimals | Hand-trace verified (running the code reproduces expected.txt); solution.md has no another-way note (e.g. a shortcut check). | Accepts only the exact printed text; allow whitespace/rounding-insensitive matching and add an optional follow-up edit-the-input-and-predict variant; add a third hint that traces the first line. |
| 12 | Ratio metrics and the unit of analysis ✅ | deep | code | `ratio_metric_se(clicks, views)` per user with the delta method; naive per-pageview SE is too small (test checks the delta SE against a bootstrap over users within 15%) | No test that inputs are left unmodified. | Seeded data pins one stream; assert statistical bands so any valid sampler or ordering passes. |
| 13 | Heavy-tailed revenue ✅ | deep | code | `winsorised_welch(y_c, y_t, q)` caps at the pooled q-quantile; on `revenue(n, lift)` the CI is narrower than plain Welch; cap computed on pooled data, not per arm | 2 of 7 asserts have no message (line 42: `capped["ci_high"] - capped["ci_low"] < p`), so a failure names no mistake; no test that inputs are left unmodified. | Seeded data pins one stream; assert statistical bands so any valid sampler or ordering passes. |

## D. Trust checks (Ch. 6)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 14 | Sample ratio mismatch ✅ | drill | code | `srm_check(n_control, n_treatment, share)` → chi-square p; equals `scipy.stats.chisquare`; 50,000 vs 50,800 at 50/50 → p < 0.01 | No edge-case input (empty, single row, ties, constant column) is tested; no test that inputs are left unmodified. | Add an optional harder variant of `srm_check` (larger input, NaN values or Series input) and keep a loop-based and a vectorised route both passing. |
| 15 | Fix the analysis that skipped its trust checks ✅ | applied | code | `assessment = "fix"`; given an analysis that counts duplicated users twice, ignores an SRM and reports the lift; fix: `dedupe` then `srm_check` first and refuse to report a lift (return a reason) when SRM p < 0.001; tests on three datasets | 3 of 12 asserts have no message (line 56: `abs(out["lift"] - lift) < 1e-12 and abs(`), so a failure names no mistake; no edge-case input (empty, single row, ties, constant column) is tested. | isinstance or type checks may pin the return type; confirm they only test what the statement promises and accept array-likes via np.asarray. |
| 16 | Covariate balance ✅ | applied | explain | after randomisation one pre-experiment covariate has SMD 0.15 and the others are < 0.05: explain what that can mean (chance with many covariates vs a broken assignment), how to tell (SRM, A/A history, assignment code), and why regression adjustment helps either way; uses `smd` output printed in `problem.md`; checklist Answer.md checklist has 6 items but the statement shows no example of a good answer length or shape; solution.md has no another-way note. | Self-graded against the checklist, so any wording works; add an optional audience variant (manager versus analyst) and a hint that lists the concepts to cover. |

## E. Multiple testing and peeking (Ch. 7–8)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 17 | Holm and Benjamini–Hochberg ✅ | drill | code | `holm(p, alpha)`, `benjamini_hochberg(p, q)` return reject flags in the **original order**; equal `multipletests` | 5 of 11 asserts have no message (line 10: `benjamini_hochberg([0.04, 0.001, 0.03, 0`), so a failure names no mistake; no test that inputs are left unmodified. | Seeded data pins one stream; assert statistical bands so any valid sampler or ordering passes. |
| 18 | Peeking inflates false positives ✅ | applied | code | `peeking_false_positive_rate(K, per_look, sims, crit, seed)` vectorised over simulations; K = 1 ≈ 0.05; K = 5 clearly higher (band) | Timing assert is wall-clock and can flake on slow CI; use a generous bound or an operation count; 1 of 8 asserts have no message (line 25: `rate(5, seed=7) == rate(5, seed=7) and r`), so a failure names no mistake. | Seeded data pins one stream; assert statistical bands so any valid sampler or ordering passes. |
| 19 | Explain why peeking breaks a test ✅ | deep | explain | `assessment = "explain"`; a manager says "it was significant on day 9, stop the test": explain the multiple-looks problem, the cost in false positives (the simulated number from the chapter), and two honest ways to monitor (fixed horizon; group-sequential boundaries / mSPRT); checklist | Answer.md checklist has 7 items but the statement shows no example of a good answer length or shape; solution.md has no another-way note. | Self-graded against the checklist, so any wording works; add an optional audience variant (manager versus analyst) and a hint that lists the concepts to cover. |
| 20 | Group-sequential boundaries ✅ | challenge | code | `obf_boundaries(K, alpha, sims, seed)` (O'Brien-Fleming shape `c·sqrt(K/k)`, calibrating c by simulation, ≤ 20,000 sims); overall false-positive rate ≈ alpha ± 0.01; the first boundary is much stricter than the last | 2 of 10 asserts have no message (line 11: `abs(b[0] / b[-1] - np.sqrt(5)) < 1e-9`), so a failure names no mistake; no test that inputs are left unmodified. | Parity tolerance 1e-09 against the library rejects numerically different but valid routes (solver, summation order); loosen to about 1e-6 or compare predictions. |
| 21 | Segment fishing ✅ | deep | trace | `⚠ HAND-TRACE` 10 segment p-values (inline): print which segments survive no correction, Holm and BH at 0.05 | Hand-trace verified (running the code reproduces expected.txt); solution.md has no another-way note (e.g. a shortcut check). | Accepts only the exact printed text; allow whitespace/rounding-insensitive matching and add an optional follow-up edit-the-input-and-predict variant; add a third hint that traces the first line. |

## F. A Bayesian view (Ch. 9)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 22 | Beta posterior for a conversion rate ✅ | drill | code | `posterior(x, n, a, b)` returns the Beta parameters and a 95% credible interval (`scipy.stats.beta.ppf`); flat prior with x = 0 gives a non-zero upper bound | 2 of 6 asserts have no message (line 15: `(r["a"], r["b"]) == (110, 990) and abs(r`), so a failure names no mistake; no test that inputs are left unmodified. | Add an optional harder variant of `posterior` (larger input, NaN values or Series input) and keep a loop-based and a vectorised route both passing. |
| 23 | Probability that B beats A ✅ | applied | code | `bayes_ab(x_c, n_c, x_t, n_t, a, b, draws, seed)` → P(t > c) and expected loss; symmetric data → ≈ 0.5; tolerance from the Monte-Carlo SE | 3 of 8 asserts have no message (line 9: `abs(r["mean_lift"]) < 5e-4 and r["ci"][0`), so a failure names no mistake; no edge-case input (empty, single row, ties, constant column) is tested. | Seeded data pins one stream; assert statistical bands so any valid sampler or ordering passes. |
| 24 | Bayes does not cure peeking ✅ | deep | explain | why stopping when P(B > A) > 0.95 at any of K looks still inflates wrong decisions (§9.3 simulation, printed in `problem.md`); checklist | Answer.md checklist has 6 items; add one sample weak answer showing what fails; solution.md has no another-way note. | Self-graded against the checklist, so any wording works; add an optional audience variant (manager versus analyst) and a hint that lists the concepts to cover. |

## G. Causal inference without an experiment (Ch. 11)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 25 | Regression adjustment ✅ | applied | code | `adjusted_effect(df, treatment, outcome, confounders)` with statsmodels OLS; recovers the known effect within its CI; the unadjusted difference is biased (test checks both) | 1 of 8 asserts have no message (line 41: `abs(r["effect"] - 5.0) < 0.6 and d.equal`), so a failure names no mistake. | isinstance or type checks may pin the return type; confirm they only test what the statement promises and accept array-likes via np.asarray. |
| 26 | Inverse propensity weighting ✅ | deep | code | `ipw_effect(df, ...)` with a logistic propensity model, clipped weights; weighted SMDs (`wsmd`) all < 0.1 after weighting; estimate within 15% of the truth | No test that inputs are left unmodified. | isinstance or type checks may pin the return type; confirm they only test what the statement promises and accept array-likes via np.asarray. |
| 27 | Doubly robust estimation ✅ | challenge | code | `aipw_effect(df, ...)`; still close to the truth when **either** the outcome model or the propensity model is deliberately misspecified (two tests) | 3 of 8 asserts have no message (line 40: `isinstance(est, float)`), so a failure names no mistake. | isinstance or type checks may pin the return type; confirm they only test what the statement promises and accept array-likes via np.asarray. |
| 28 | Confounder, mediator or collider? ✅ | deep | trace | `⚠ HAND-TRACE` 6 variables described by arrows (inline DAG as edge list); the given rule prints adjust / do not adjust; the learner predicts the output | Hand-trace verified (running the code reproduces expected.txt); solution.md has no another-way note (e.g. a shortcut check). | Accepts only the exact printed text; allow whitespace/rounding-insensitive matching and add an optional follow-up edit-the-input-and-predict variant; add a third hint that traces the first line. |
| 29 | Difference in differences ✅ | applied | code | `did(df)` on a two-group, two-period table; recovers the planted effect; the simple post-period difference is biased by the group gap | 1 of 6 asserts have no message (line 31: `abs(did(panel(seed))["did"] - 6.0) < 1.5`), so a failure names no mistake; no edge-case input (empty, single row, ties, constant column) is tested. | Exact float equality on some values; use approx comparisons. |

## H. Project (Ch. 10, 12)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 30 | Analyse a simulated product experiment ✅ | challenge | code | `assessment = "build"`; `analyse(df, plan)` returns a decision memo dict in the §10 order: trust checks (dedupe, SRM, balance), primary metric with CUPED, guardrail non-inferiority, Holm-corrected pre-registered segments, decision via `decide`; tests on `sim_experiment` with (a) a real effect, (b) no effect, (c) an SRM — each gives the right decision | 9 of 24 asserts have no message (line 64: `abs(m["primary"]["lift"] - (pt - pc)) < `), so a failure names no mistake; no test that inputs are left unmodified. | Parity tolerance 1e-12 against the library rejects numerically different but valid routes (solver, summation order); loosen to about 1e-6 or compare predictions; isinstance or type checks may pin the return type; accept array-likes via np.asarray. |

## Module summary

- Review of 30 problems, done by static scan (AST of tests, file structure, trace outputs re-run) plus a skim of selected problems; not every problem was read in full.
- Bare asserts (no message) are the most common test defect: 17 code problems have some; fix first (most bare asserts): p030(9), p017(5), p027(3), p023(3), p015(3), p003(3).
- Hints without any pseudocode step in 9 problems (e.g. p002, p005, p009, p011, p016, p019); solution.md lacks an another-way note in 9 and a cost statement in 9.
- Wall-clock timing asserts (flaky on slow machines): p001, p007, p018.
- Terse assert messages: p001.


## Counts check

Tiers: drill 10 (1, 2, 3, 4, 5, 6, 11, 14, 17, 22), applied 10 (7, 8, 9, 10, 15, 16, 18, 23, 25, 29),
deep 7 (12, 13, 19, 21, 24, 26, 28), challenge 3 (20, 27, 30).
Kinds: trace 6 (2, 5, 9, 11, 21, 28), explain 3 (16, 19, 24), code 21.
Assessment: explain p019, trace p011, fix p015, build p030 — exactly one each.

## Risks and open questions

- The chapter's `sequential_boundaries` uses 400,000 simulations; p020 must accept a looser tolerance with 20,000 and say so.
- Python's `hash()` is salted per process: p001 must forbid it explicitly (the subprocess test catches it).
- `proportions_ztest` uses the pooled variance by default; p003's statement must say which variance the z and the CI use.


## Decisions while writing (2026-11-27)

- p014: uses 50,000 vs 51,000 (p = 0.0017); the plan's 50,000 vs 50,800 gives p = 0.0117, not < 0.01.
- p003 returns `relative_lift` and handles pooled 0/1; p006 means tolerance is 1e-4 (statsmodels differs ~2e-6).
- p015 signature `analyse(df, planned_share=0.5)` returns status "refused"/"ok".
- p016 uses n = 300 per arm so an SMD of 0.15 is plausibly chance. p017 has a BH-vs-Holm contrast example (p = [0.2, 0.01, 0.03, 0.02]).
- p018 draws batch sums; p020 uses 20,000 sims with measured tolerances; p011 theta = 2.13 (pooled theta includes the effect).
- p001 has a subprocess hash-seed test. p026 weighted SMD uses unweighted variances.
- p030 interface: `analyse(df, plan)` with plan = {planned_share, margin_ms}; tested on simulator seeds 21/23 plus SRM, latency, duplicate and margin cases.
