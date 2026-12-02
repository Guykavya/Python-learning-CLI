# Problem plan: ds.01 Mathematics for data science (60 problems)

Rules: [README.md](README.md) (shared rules, R1–R5) and [dsa.07-problem-plan.md](dsa.07-problem-plan.md) (table format).
Function style (`from solution import f`). Ids `ds.01.p001` … `p060`, folder `pNNN-slug`. Requires da.02 (NumPy): NumPy is the tool,
SciPy appears **only in the tests** as the checker (the chapter's rule).

**Mix:** 20 drill, 20 applied, 14 deep, 6 challenge. **Kinds:** 45 code, 10 trace, 5 explain.
**assessment:** explain = p049, trace = p028, fix = p036, build = p060.
**★ core set (write first, 24):** 1, 2, 5, 9, 12, 15, 18, 22, 25, 26, 28, 29, 33, 36, 38, 41, 43, 46, 49, 50, 53, 55, 57, 60.
These cover both learning outcomes (gradient by hand + numeric check: p26–p29, p36; bootstrap + interpretation: p55–p58).

**Testing notes**
- Function names follow the chapter (`norm`, `cosine_similarity`, `project`, `solve`, `least_squares`, `power_iteration`, `pca`,
  `low_rank`, `num_grad`, `grad_check`, `gradient_descent`, `bayes_posterior`, `binom_pmf`, `normal_cdf`, `normal_ppf`,
  `t_ppf`, `mean_ci`, `welch_t`, `permutation_test`, `bootstrap_ci`), so p060 can gather them into the §16 toolkit.
- Checkers: `np.linalg` (`norm`, `solve`, `lstsq`, `eigh`, `svd`, `pinv`), `scipy.stats` (`binom`, `poisson`, `norm`, `t`,
  `ttest_ind(equal_var=False)`), `math.comb`. Tolerances stated in each assert (`rtol=1e-6` for exact linear algebra,
  `1e-4` for numeric derivatives, `0.02–0.05` absolute for simulation results).
- "Do it yourself" problems forbid the shortcut: the test monkeypatches `np.linalg.solve` / `np.linalg.inv` / `scipy` to raise
  when the problem says "without the library", with the message "this exercise is about doing it by hand".
- Eigenvectors and singular vectors are compared **up to sign** (`abs(dot) ≈ 1`); the message says so.
- Simulation problems take `seed` (or a `rng`) as an argument; the test never hard-codes a simulated number (R3), only checks
  it against the exact formula within a tolerance that the reference meets on 5 seeds.
- Bootstrap/permutation tests keep `reps ≤ 5,000` and `n ≤ 500` so each test file stays under ~10 s.
- Trace problems print rounded values (`f"{x:.3f}"`) or `tolist()`, never NumPy reprs (NumPy 2 prints `np.float64(...)`).

## A. Vectors and matrices (Ch. 1–2)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 1 | Length of a vector ✅ | drill | code | `norm(v)` with a loop and `sqrt`, no `np.linalg`; zero vector; compare with `np.linalg.norm` on random vectors | Messages good; add a test with a 1-D list input and a very large value (overflow vs scaling). | Forbids np.linalg.norm via monkeypatch but allows any loop or math.sqrt; add an optional version that avoids overflow (scale by max). |
| 2 | Cosine similarity ✅ | drill | code | `cosine_similarity(x, y)`; parallel → 1, opposite → −1, perpendicular → 0; zero vector raises `ValueError` (message: "cosine is undefined for a zero vector") | Good landmark angles; add a nearly parallel vector pair where floating-point clipping matters (cosine slightly above 1). | Accepts any dot-product style; add an angle-in-degrees helper as an optional extension. |
| 3 | Distance needs scale ✅ | applied | code | `standardise(X)` then `distances_from_first(X)`; test shows the nearest row changes after scaling (income vs age data inline) | Good; add a one-row input and a test that the mean and std are per column rather than global. | Tests the property (mean 0, std 1) not the code, so any approach passes; add robust scaling (median, IQR) as a stretch. |
| 4 | Project a onto d ✅ | drill | code | `project(a, d)`; residual `a - p` is orthogonal to `d` (dot ≈ 0); d not unit length | Good; add the case where a is the zero vector and a case where d is not 1-D. | Property checks (orthogonal residual) allow any formula; add a projection onto a subspace for a deeper level. |
| 5 | Matrix product three ways ✅ | drill | code | `matmul(A, B)` with loops; shapes (2×3)(3×4); mismatched shapes raise `ValueError`; compare with `@` | Good; add an identity matrix times a rectangular matrix and a non-numeric entry. | np.linalg is not forbidden but loops expected; accept any explicit method and add a timing comparison as an optional extension. |
| 6 | Trace the matrix product ✅ | drill | trace | `⚠ HAND-TRACE` print each `C[i][j]` as a row-by-column dot product for a 2×2 by 2×3 product | Expected output re-run and matches; add an extra question about which indices were used for each C[i][j]. | Line-exact answer; offer a 3x3 case as a harder level. |
| 7 | Covariance matrix by hand ✅ | applied | code | `cov_matrix(X)` (centre, `Xcᵀ Xc / (n−1)`); symmetric; diagonal = variances; equals `np.cov(X, rowvar=False)` | Good; add a one-row input (n-1 division by zero) and a test for rowvar orientation. | Matches np.cov, so any centring approach passes; add the correlation matrix as an optional variant. |
| 8 | Which matrices are symmetric, diagonal, identity? ✅ | drill | trace | `⚠ HAND-TRACE` four small matrices, print the label each check returns | Re-run output matches (checked after numpy install); add a non-square matrix so the checks must reject it first. | Exact labels pinned; also accept lower-case or synonym labels. |

## B. Linear systems, rank, least squares (Ch. 3)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 9 | Gaussian elimination ✅ | applied | code | `solve(A, b)` with partial pivoting, without `np.linalg` (monkeypatched); random well-conditioned 5×5 systems; a system that needs pivoting (zero on the diagonal) | Good with pivoting cases; add an inconsistent system (no solution) and a 1x1 system. | Library solver is monkeypatched out, but any elimination order (row or column pivoting) passes; add the LU variant as a deeper level. |
| 10 | Detect a singular system ✅ | deep | code | `solve` raises `ValueError("singular")` when a pivot is ~0; rank-deficient 3×3; message names the pivot tolerance | Only two asserts despite six tests; add a message that names the tolerance, and tests near the threshold both sides. | Message must mention 'singular'; accept any wording that names the pivot or the tolerance. |
| 11 | Rank by elimination ✅ | challenge | code | `rank(A)` with a tolerance; compare with `np.linalg.matrix_rank` on random low-rank products `U @ V` | Good; add a test on a tolerance that treats tiny noise as zero and a 0x0 or 1xn matrix. | Library rank and svd are patched out, so only elimination works; allow an SVD-based alternative if the statement allows it. |
| 12 | Least squares with the normal equations ✅ | drill | code | `least_squares(A, b)`; recovers known coefficients from noisy data; equals `np.linalg.lstsq` within 1e-6 | Good; add an under-determined input to see what the normal equations do (singular AtA). | lstsq is patched out; allow solve on AtA or QR, so accept either method; add ridge as a stretch. |
| 13 | Condition number and lost digits ✅ | deep | explain | why `make_near_singular(1e-10)` loses about 10 digits, and why `lstsq`/QR beats forming `AᵀA`; checklist: "condition number", "digits lost ≈ log10(κ)", "AᵀA squares κ" | Explain with a 4-point rubric; ask for a concrete number of digits lost so the answer is checkable. | Free text; optional extra: reproduce with cond numbers in code. |
| 14 | Why not `inv(A) @ b`? ✅ | deep | explain | why `solve(A, b)` (one LU factorisation, reused for many right-hand sides) beats `inv(A) @ b` in speed and accuracy; checklist: "factorise once", "inverse costs more and loses digits", "`best_of` timing from §3.4" Explain with a 4-point rubric; add a small timing or accuracy example the learner can run. | Free text; optional extra: compare solve and inv on a 2000x2000 matrix. |

## C. Eigenvalues, PCA, SVD (Ch. 4–5)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 15 | Power iteration ✅ | drill | code | `power_iteration(A, steps, seed)` returns `(value, vector)`; compare with `np.linalg.eigh` largest; vector up to sign; unit length | Good; add a matrix with equal-magnitude eigenvalues (no convergence) and a test of the returned eigenvalue sign. | Compared with eigh, so any iteration passes; add the inverse-iteration variant as an optional challenge. |
| 16 | Is it an eigenvector? ✅ | drill | code | `is_eigenvector(A, v, tol)` returning `(bool, lam)`; zero vector is never one | Good; add a non-square matrix and a complex eigenvector case. | Returns (bool, lam); accept the tolerance as relative or absolute. |
| 17 | Trace power iteration ✅ | applied | trace | `⚠ HAND-TRACE` three steps on `[[2,1],[1,2]]` from `[1,0]`, printing the normalised vector to 3 decimals | Re-run output matches; add the Rayleigh quotient at each step as an optional extra column. | Exact 3-decimal match; a sign-flipped vector would be marked wrong, so state that sign must stay positive. |
| 18 | PCA from the covariance matrix ✅ | applied | code | `pca(X, k)` returns components and explained-variance ratio; compare with `np.linalg.svd` of centred X (up to sign); ratios sum ≤ 1 | Good with sign-ambiguity handled; add a test with more features than samples. | Compared with SVD up to sign, so covariance or SVD route both pass; add a whitening option as a stretch. |
| 19 | How many components keep 95%? ✅ | applied | code | `components_for(X, share)`; data built with 3 strong directions + noise → 3 | Good; add the boundary where share is exactly reached and a share of 1.0. | Any eigen or SVD route passes; add a scree-plot description as an optional extension. |
| 20 | Low-rank approximation ✅ | applied | code | `low_rank(M, k)`; Frobenius error equals `sqrt(sum of dropped s²)` (Eckart–Young check) | Good; add a k larger than the rank and a check that the input matrix is unchanged. | Any SVD route passes; add a version that returns the factors rather than the product. |
| 21 | Pseudo-inverse ✅ | deep | code | `pinv(A)` from the SVD with a cutoff; matches `np.linalg.pinv`; gives the minimum-norm solution for an underdetermined system | Good; add a tolerance parameter test and the wide versus tall shapes. | np.linalg.pinv is patched out; the cutoff rule is open, so allow rcond relative to max singular value. |
| 22 | Compression ratio of an image matrix ✅ | challenge | code | `compress(M, k)` returns the approximation and the number of stored numbers `k(m+n+1)`; picks the smallest k with relative error < 5% on a synthetic 64×64 "image" | Good; add the compressed size when k exceeds the rank and an explicit check on the count formula k(m+n+1). | Accepts any k search (loop or binary search); add the energy-based criterion as an optional variant. |

## D. Derivatives and gradients (Ch. 6–7)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 23 | Numerical derivative ✅ | drill | code | `num_deriv(f, x, h)` central difference; within 1e-6 of the exact derivative for `x³`, `sin`, `exp` | Good; add a function with a kink (abs at 0) to show the limit of central differences. | Step size parameter respected; add a one-sided alternative, and accept any h default within a range. |
| 24 | The step-size trap ✅ | deep | trace | `⚠ HAND-TRACE` errors of the forward difference for h = 1e-1, 1e-5, 1e-12 on `x²` at 1 (printed as `"small"`/`"medium"`/`"large"` labels by a given classifier, so the output is machine-independent) | Re-run output matches; the printed labels (small, large) depend on thresholds, so the statement should name them. | Exact label match; add an optional step to find the best h by trying many. |
| 25 | Derivatives by the rules ✅ | drill | code | `derivative_of(name)` returns the derivative function for 6 named functions (polynomial, `exp(2x)`, `log x`, `sigmoid`, product, chain); test compares with `num_deriv` at 20 points | Only three tests and four asserts for six functions; add a test per function name and the derivative at several points. | Any callable built from the rules passes; add a numeric fallback or the product rule as optional. |
| 26 | Gradient of a two-input function ✅ | drill | code | `grad_f(p)` by hand for `f(x,y) = x²y + 3y`; checked against a numeric gradient | Good; add the gradient at a point where y is zero and check the return type. | Matches numeric gradient, so any formula passes; add the Hessian as a stretch. |
| 27 | The gradient check ✅ | applied | code | `grad_check(f, grad, p, h)` returns the relative error; a correct gradient < 1e-6, a gradient with one sign flipped > 1e-2 | Float equality in one test; use approx; the zero-gradient guard is good. | Relative error formula is the learner's choice; add a variant that checks all coordinates and reports the worst. |
| 28 | Trace a gradient step ✅ | drill | trace | `assessment = "trace"`; `⚠ HAND-TRACE` two gradient-descent steps on `f(w) = (w−3)²` from 0 with lr 0.1, print `w` and `f(w)` to 4 decimals | Re-run output matches; add a third step to show convergence rate. | Exact line match; ask for the closed-form answer as an extra. |
| 29 | Gradient of the MSE ✅ | applied | code | `mse_grad(w, X, y)` = `2/n · Xᵀ(Xw − y)`; checked by `grad_check` on random data | Good; add a test with n=1 and with the all-zero weights. | Gradient check passes any correct form; add the ridge variant as a deeper level. |
| 30 | Gradient of the log-loss ✅ | deep | code | `logloss_grad(w, X, y)` via the chain rule; `grad_check` passes; stable for large `|z|` (no overflow warning: `np.errstate(over="raise")`) | Good including overflow; add the label-flip (y in -1/1) convention as a trap. | Accepts a stable sigmoid in any form; add the multi-class softmax version as an optional stretch. |
| 31 | Second derivative: minimum or maximum? ✅ | deep | trace | `⚠ HAND-TRACE` `classify_stationary` (given) on `x²` at 0, `−x²` at 0, `x³` at 0, `x⁴` at 0; print each label; the `x⁴` case shows why a zero second derivative says "flat", not "no minimum" Re-run output matches; note that the given classify_stationary may hide a test; add the unknown (zero second derivative) case explicitly in the labels. | Exact label match; add optional prediction of the first non-zero derivative. |
| 32 | Which gradient is wrong? ✅ | applied | explain | three hand gradients, one with a missing chain-rule factor; explain how the gradient check reveals it and which term is missing; checklist: "relative error", "chain rule", "inner derivative" | Explain with a 5-point rubric; make the missing chain-rule factor explicit so self-rating is consistent. | Free text; optional extra: run grad_check on all three and compare. |

## E. Gradient descent (Ch. 8)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 33 | Gradient descent loop ✅ | drill | code | `gradient_descent(grad, w0, lr, steps)` returns the final `w` and the history; reaches the minimum of a quadratic bowl | Good; add a learning rate that diverges (history should show it). | Return of final w and history; accept a tuple or a small object. |
| 34 | The learning rate decides ✅ | applied | trace | `⚠ HAND-TRACE` 4 steps on `f(w)=w²` from 1 with lr 0.1, 0.5, 1.0, 1.1; print each `w` (decays, jumps to 0, oscillates, diverges) | Re-run output matches; add the lr=2.0 line to see divergence explicitly. | Exact line match; ask first for the pattern (decay, jump, oscillate, blow up) in words. |
| 35 | Fit a regression by descent ✅ | applied | code | `fit_linear_gd(X, y, lr, steps)` with an intercept column; matches `lstsq` within 1e-3 on standardised features | Good; add a no-intercept variant and an ill-scaled feature to show the lr sensitivity. | Accepts different step counts if within 1e-3 of lstsq; add a learning-rate-decay variant as a stretch. |
| 36 | Fix the descent that never converges ✅ | applied | code | `assessment = "fix"`; given code with the gradient sign flipped and features unscaled, so it diverges; the test checks convergence and that `grad_check` passes on the fixed gradient | A fix problem with messages; add a message that says which of the two faults (sign, scaling) is still present. | Fix by standardising or lowering lr; both accepted if converged, but the test should state it. |
| 37 | Scaling speeds descent ✅ | deep | code | `steps_to_converge(X, y, lr, tol)` returns the step count; test shows standardised features need far fewer steps than raw (ratio > 10) | Good; the random data is seeded, but state the tolerance; add a case where unscaled lr is too large. | Counts steps, so a different lr changes the result; accept ranges rather than exact counts. |
| 38 | Mini-batch SGD ✅ | challenge | code | `sgd(X, y, lr, epochs, batch, seed)`; shuffles each epoch with the given seed (same seed → same result); ends within 5% of the `lstsq` loss | Good; add batch size larger than n and batch equal to 1. | Exact same-seed result pins the shuffle method; allow any shuffle for the statistical checks. |

## F. Probability and Bayes (Ch. 9–10)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 39 | Counting with combinations ✅ | drill | code | `p_exactly_k_heads(n, k)` with `math.comb`; sums to 1 over k | Float equality used in two tests; use approx; add n=0. | math.comb or loop both pass; add a normal approximation as an optional extension. |
| 40 | Birthday problem: formula and simulation ✅ | applied | code | `p_shared_birthday(k)` exact (23 → 0.507); `simulate_birthday(k, trials, seed)` within 0.02 of the exact value | Good; the simulation needs a seed and tolerance 0.02; add trials to the message. | Exact formula versus simulation; accept any random method that is seeded. |
| 41 | Bayes for a medical test ✅ | drill | code | `bayes_posterior(prior, sensitivity, false_positive_rate)`; 1% prior, 99%/5% → about 0.167; prior 0 → 0 | Good; add the case sensitivity = 0 and a message about the base rate. | Accepts odds form or direct form; add a version taking counts instead of probabilities. |
| 42 | Count people, not probabilities ✅ | drill | trace | `⚠ HAND-TRACE` the natural-frequency table for 10,000 people (sick & positive, healthy & positive …) printed as integers | Re-run output matches; add the total number of positives as the final row. | Exact line match; ask for a different prior (0.1%) as an optional variant. |
| 43 | Updating step by step ✅ | applied | code | `sequential_posterior(prior, tests)` with a list of results; two positives raise it more than one; a positive then a negative | Good; add a test with a long list of mixed results and conditional independence stated. | Odds-form is tested, so either update form passes; add unequal test accuracies as an extension. |
| 44 | Monty Hall by simulation ✅ | applied | code | `monty_hall(switch, trials, seed)`; switch ≈ 2/3, stay ≈ 1/3 within 0.02 | Simulation test near 1/3 and 2/3 with a tolerance 0.02; add the tolerance reason and a fixed trial count to avoid flakiness. | Any simulation structure passes; add the 100-door variant as an optional challenge. |
| 45 | Bayes or base rate? ✅ | deep | explain | why a "99% accurate" test is mostly wrong for a rare disease; checklist: "base rate", "false positives outnumber", "prior" | Explain with a 4-point rubric; add a numeric natural-frequency example to the model answer. | Free text; optional extra: compute the answer for two different prevalences. |

## G. Distributions, sampling, CLT (Ch. 11–12)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 46 | Binomial and Poisson pmfs ✅ | drill | code | `binom_pmf`, `poisson_pmf` by formula (log-space for big n); compare with `scipy.stats` at many points; n = 1,000 does not overflow | Good; add large k near n for the overflow guard and a message on sum to 1. | Compared with scipy at many points; accept log-space or math.comb routes. |
| 47 | Normal cdf and inverse ✅ | applied | code | `normal_cdf` via `math.erf`, `normal_ppf` by bisection; `normal_ppf(0.975) ≈ 1.96`; round-trip within 1e-8 | Good; add the tails (p near 0 or 1) and a message on bisection tolerance. | Any ppf method passes; add the Acklam or Newton approach as an optional extension. |
| 48 | Mean and variance from a pmf ✅ | drill | code | `mean_var(values, probs)`; checks that probs sum to 1 (raises otherwise); die → 3.5 and 35/12 | Good; add a pmf with probs slightly off 1 (tolerance) and a message naming the check. | Accepts list or array inputs; add the standard deviation as a bonus output. |
| 49 | Explain the central limit theorem ✅ | deep | explain | `assessment = "explain"`; in plain words: what the CLT promises about the sample mean of an exponential, what it does not promise (the data do not become normal), and why `σ/√n`; checklist given in `answer.md` | Explain with a 4-point rubric; ask for what CLT does not promise (small n, heavy tails). | Free text; optional extra: show the simulation from p050. |
| 50 | Sampling distribution of the mean ✅ | applied | code | `sample_means(draw, n, reps, seed)`; std of the means within 10% of `σ/√n` for n = 4, 16, 64 | Good; add a heavy-tailed draw (Cauchy) as a case where the CLT idea fails. | The draw function is a parameter, so any distribution works; add n=1 as an edge. |
| 51 | Skewness and kurtosis ✅ | deep | code | `skewness(x)`, `excess_kurtosis(x)`; compare with `scipy.stats.skew/kurtosis(fisher=True, bias=True)` | Float equality used; use approx; add a constant sample (zero variance) already covered. | Compared with scipy using bias; accept the unbiased variant if stated. |

## H. Confidence intervals and tests (Ch. 13–14)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 52 | Mean CI with the t-distribution ✅ | drill | code | `mean_ci(x, level)` using `scipy.stats.t.ppf`-equivalent from the chapter (`t_ppf`); compare with scipy's interval within 1e-4 | Good; add n=2 and a constant sample. | Accepts the given t_ppf or any equivalent; add a one-sided interval as an optional extension. |
| 53 | A coverage experiment ✅ | challenge | code | `coverage(ci_fn, n, reps, seed)`; t-interval covers ≈ 0.95 for n = 5; z-interval visibly lower (< 0.93) — the reason for t | Float equality in one test; fixed seed and tolerance; state runtime. | Any ci_fn is accepted; add the Wilson or bootstrap interval as the optional extension. |
| 54 | Wald against Wilson ✅ | deep | trace | `⚠ HAND-TRACE` both intervals for k = 0, n = 20 printed to 3 decimals; Wald gives a zero-width interval, Wilson does not | Re-run output matches; add k=n (all successes) as a second case. | Exact 3-decimal match; ask first for which interval is wrong in words. |
| 55 | Welch t-test by hand ✅ | applied | code | `welch_t(a, b)` returns `(t, df, p)`; equals `scipy.stats.ttest_ind(equal_var=False)` within 1e-6 | Good; add a group with zero variance and unequal sizes. | Compared with scipy at 1e-6; accept any df formula (Welch-Satterthwaite) only; add a pooled variant as an optional extension. |
| 56 | Permutation test ✅ | deep | code | `permutation_test(a, b, reps, seed)`; p near the Welch p on normal data; identical groups → p ≈ 1; two-sided | Good; two-sided and p never zero tests; add a one-sided option and check the runtime. | Random permutation count pins results by seed; test statistically rather than exactly. |
| 57 | Reading a p-value correctly ✅ | deep | trace | `⚠ HAND-TRACE` given 6 statements about `p = 0.03`, print `True`/`False` for each (the code holds the statements and the learner's labels are the answer) | Re-run output matches; the statements list is in the code, so the answer rubric should name why each is False. | Exact True/False lines; add optional reasons for each. |

## I. Bootstrap and the toolkit (Ch. 15–16)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 58 | Percentile bootstrap interval ✅ | applied | code | `bootstrap_ci(x, stat, level, reps, seed)`; for the mean it is close to the t-interval (within 15% width); works for the median; same seed → same interval | Float equality in one test; use approx; add the percentile of skewed data and n=1. | Accepts any statistic function; add the BCa interval as an optional extension. |
| 59 | When the bootstrap fails ✅ | challenge | code | `boot_coverage(n, stat, truth, reps, boot_reps, seed)`; median of n = 50 normal covers ≈ 0.95, the **max** of a uniform covers far less (< 0.7); the test checks both and the message explains why the max fails | Float equality in the failure demonstration; add a message about why the maximum fails. | Any statistic passes; add the smoothed bootstrap as an optional extension. |
| 60 | Build the stats and linear-algebra toolkit ✅ | challenge | code | `assessment = "build"`; the §16 module: `solve`, `least_squares`, `power_iteration`, `pca`, `num_grad`, `grad_check`, `normal_cdf`, `mean_ci`, `welch_t`, `bootstrap_ci` in one `solution.py`; the test is the chapter's §16.3 test set (each checked against NumPy/SciPy) plus the "with_bug" mutations (§16.3) that must be caught | Largest test (31 asserts, 8 tests); add a message per toolkit function and a separate import check; three hints, fine. | Build task; accept different function signatures through adapters, and add optional functions as stretch goals. |

## Counts check

Tiers: drill 20 (1, 2, 4, 5, 6, 8, 12, 15, 16, 23, 25, 26, 28, 33, 39, 41, 42, 46, 48, 52), applied 20 (3, 7, 9, 17, 18, 19, 20, 27, 29, 32, 34, 35, 36, 40, 43, 44, 47, 50, 55, 58),
deep 14 (10, 13, 14, 21, 24, 30, 31, 37, 45, 49, 51, 54, 56, 57), challenge 6 (11, 22, 38, 53, 59, 60).
Kinds: trace 10 (6, 8, 17, 24, 28, 31, 34, 42, 54, 57), explain 5 (13, 14, 32, 45, 49), code 45.
Assessment: explain p049, trace p028, fix p036, build p060 — exactly one each.

## Risks and open questions

- `t_ppf` from the chapter uses numeric integration; p052 may be slow if the learner copies it with `steps=2001` inside a loop: keep
  test calls ≤ 20.
- Simulation tolerances must be checked on 5 seeds with the reference before shipping.
- The chapter says "scipy not installed: checks skipped": SciPy **is** installed now; tests may use it freely.

## Module summary

- No bare asserts at all; the module is the most solid of the five, so the main gap is edge-case depth in tests with only 3 to 4 asserts (p010, p025, p036, p037, p044).
- Float equality is used instead of approx in p001, p027, p039, p040, p041, p051, p053, p058, p059; fix these first.
- All 10 trace problems re-run and match expected.txt; all 5 explain problems have rubrics; p060 is the only problem with three hints, so others would gain a third hint.
- Library calls are monkeypatched away in p001, p009, p011, p012, p021 to force from-scratch work, which also rejects valid alternatives; state this in each problem.md.
