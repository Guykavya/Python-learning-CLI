# Group-sequential boundaries

Chapter section 8.3. If you plan `K` looks in advance, you can use a **stricter threshold at each look** so that the overall false-positive rate stays at `α`. The **O'Brien-Fleming** shape asks for a very high bar early and nearly the usual one at the end: the critical value at look `k` is `c · sqrt(K / k)`. The constant `c` has no neat formula for general `K`, so you find it by **simulating the null**.

Write `obf_boundaries(K, alpha=0.05, sims=20_000, seed=0)` returning a NumPy array of the `K` critical values `|z|` must exceed at looks `1 … K`:

1. `S = r.normal(size=(sims, K)).cumsum(axis=1)` with `r = np.random.default_rng(seed)` (one standard normal per look, so the running sum has variance `k` at look `k`);
2. `Z = |S| / sqrt(k)`: the absolute z-statistic at every look;
3. an experiment crosses the boundary `c·sqrt(K/k)` at look `k` when `Z_k · sqrt(k / K) > c`; so the statistic of an experiment is `max_k ( Z_k · sqrt(k/K) )`, and `c` is its **`1 − α` quantile** over the simulations;
4. return `c · sqrt(K / k)` for `k = 1 … K`.

The chapter used 400,000 simulations; with 20,000 the boundaries move by about ±0.05, so the tests use tolerances accordingly. The published values for 5 looks are `4.56, 3.23, 2.63, 2.28, 2.04`.
