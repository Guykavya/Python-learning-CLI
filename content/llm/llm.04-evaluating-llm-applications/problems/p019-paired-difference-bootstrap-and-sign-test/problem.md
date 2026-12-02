# Paired difference: bootstrap and sign test

Chapter section 6.2. To compare two systems, run both on the **same** questions and look at the **per-question difference**: the questions' difficulty cancels, and a small test set becomes enough to see a real change. Write three functions (`numpy` is allowed):

1. `bootstrap_ci(values, n_boot=2000, seed=0, level=0.95)`: `v = np.asarray(values, float)`; `rng = np.random.default_rng(seed)`; `means = v[rng.integers(0, len(v), size=(n_boot, len(v)))].mean(axis=1)`; `lo = (1 − level) / 2`; return `(quantile(means, lo), quantile(means, 1 − lo))` as Python floats (`np.quantile`).
2. `sign_test_p(improved, worsened)`: the **exact two-sided sign test** among the questions that changed: `n = improved + worsened`; `n == 0` → `1.0`; `k = min(improved, worsened)`; `p = Σ_{i=0..k} C(n, i) / 2^n`; return `min(1.0, 2p)`.
3. `paired_difference(new, base, n_boot=4000, seed=0)`: `new` and `base` are dicts `{case id: score}`; use the **shared ids, sorted**; `d = new − base` per shared id; return a dict with `n` (shared ids), `unmatched` (sorted ids that are in only one run), `mean_diff`, `ci_low` and `ci_high` (from `bootstrap_ci(d, n_boot, seed)`), `improved` (`d > 0`), `worsened` (`d < 0`), `ties` (`d == 0`) and `verdict`: `"better"` if `ci_low > 0`, `"worse"` if `ci_high < 0`, else `"unclear"`. No shared ids → `ValueError`.
