# Peeking inflates false positives

Chapter section 8.2. A fixed-horizon test is valid only if you look **once**, at the planned sample size. Look repeatedly and stop at the first "significant" result, and the false-positive rate climbs far above 5%, even when there is no effect.

Write `peeking_false_positive_rate(K, per_look=200, sims=4000, crit=1.96, seed=0)` for an **A/A experiment** (no real effect) that is analysed after each of `K` equally spaced looks:

- `r = np.random.default_rng(seed)`. Each look adds a new batch of `per_look` independent standardised pair differences; the **sum of one batch** is a normal variable with mean 0 and variance `per_look`, so draw `d = r.normal(size=(sims, K)) * sqrt(per_look)` (batch sums);
- the running sum after look `k` is `d.cumsum(axis=1)`, and the z-statistic at look `k` is the running sum divided by `sqrt(per_look · k)`;
- an experiment is a **false positive** if `|z| > crit` at **any** look (the first such look would be the moment you stop and declare a winner);
- return the share of such experiments as a float. No Python loop over the simulations.

With `K = 1` the result is the promised 5%. The chapter's table (stop at the first `|z| > 1.96`): 2 looks 8.5%, 3 looks 10.7%, 5 looks 13.9%, 10 looks 19.2%, 20 looks 24.8%, 50 looks 32.1%.
