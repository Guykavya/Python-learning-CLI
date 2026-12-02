# Analyse a simulated product experiment

Chapter sections 10 and 12 (the module project, `abtest`). This problem is the module's `build` assessment. A shop tested a **checkout redesign**. Write the function that analyses a finished experiment **in the right order** and returns a **decision memo**.

`analyse(df, plan)`: `df` has the columns `user`, `arm` (0/1), `platform` (`ios`, `android`, `web`), `pre_spend` (spend in the 30 days **before** the test), `converted` (0/1, the **primary metric**) and `latency_ms` (the **guardrail**). `plan` is a dict with `planned_share` (0.5), `margin_ms` (the latency increase we tolerate, 50) and nothing else you need to know. Return a dict, step by step:

1. **`"trust"`**: de-duplicate by `user` (keep the first row) → `duplicates_removed`; the **SRM** p-value `srm_p` (chi-square against `planned_share`, p14) and `srm_ok = srm_p >= 0.001`; the covariate **balance** `balance` = `{"log_pre_spend": smd, "ios": smd, "web": smd, "android": smd}` (SMD of `log(pre_spend)` and of the 0/1 platform indicators between treatment and control, as in p010) and `balanced` = all `|smd| < 0.1`.
   **If `srm_ok` is false, stop**: return `{"trust": ..., "primary": None, "adjusted": None, "guardrail": None, "segments": None, "decision": "INVALID: sample ratio mismatch; fix the experiment before reading any metric"}`.
2. **`"primary"`**: the two-proportion test of p003 on `converted` (`lift`, `ci_low`, `ci_high`, `p_value`).
3. **`"adjusted"`**: OLS of `converted` on a constant, `arm`, `log(pre_spend)` and the platform dummies (`drop_first=True`), `cov_type="HC1"`: `effect`, `ci_low`, `ci_high` (95%) of the `arm` coefficient.
4. **`"guardrail"`**: the Welch test of p004 on `latency_ms` with `alpha=0.10` (a 90% interval = a one-sided 95% bound): `increase` = diff, `upper` = `ci_high`, `margin` = `plan["margin_ms"]`, `ok = upper < margin`.
5. **`"segments"`**: for each platform (in alphabetical order) a dict with `segment`, `users`, `lift` and `p_value` from the two-proportion test **within** the platform, `p_holm` (the **Holm-adjusted** p-values over the three platforms) and `significant = p_holm < 0.05 and lift > 0`.
6. **`"decision"`**, in this order of priority: guardrail not ok → `"DO NOT SHIP: the guardrail may be violated"`; else if the **adjusted** `ci_low > 0` → `"SHIP: the primary metric improved with confidence"`; else if the adjusted `ci_high <= 0` → `"DO NOT SHIP: no benefit or a harm"`; else `"INCONCLUSIVE: the interval includes zero; extend the test or accept the uncertainty"`.

The tests run it on the chapter's checkout simulator in six situations: a real effect (two seeds), no effect (two seeds), an SRM, a guardrail violation, duplicated events and a stricter margin.


<details><summary>The simulator the tests use (chapter section 10, with switches for the problems of section 6)</summary>

```python
import hashlib

import numpy as np
import pandas as pd


def bucket(user_id, salt, n_buckets=1000):
    h = hashlib.sha256(f"{salt}:{user_id}".encode()).hexdigest()
    return int(h[:12], 16) % n_buckets


def simulate(n=60_000, seed=21, effect_scale=1.0, latency=30.0, drop_web=0.0, dup=0.0):
    """A checkout redesign. Effect: +1.5 pts on iOS, +1.2 on Android, 0 on web (stronger in week 1); the new page is `latency` ms slower.
    drop_web: share of TREATED web users lost by a logging bug (an SRM); dup: share of rows logged twice."""
    r = np.random.default_rng(seed)
    uid = np.arange(n)
    arm = np.array([bucket(u, f"checkout-{seed}") < 500 for u in uid])                     # True = treatment, 50/50
    platform = r.choice(["ios", "android", "web"], n, p=[.35, .35, .30])
    pre_spend = r.lognormal(3.0, 1.0, n)                                                   # spend in the 30 days BEFORE the experiment
    week = r.integers(1, 5, n)
    base = 0.05 + 0.06 * (np.log(pre_spend) - 3.0) / 3 + np.where(platform == "web", -0.01, 0.0)
    effect = np.select([platform == "ios", platform == "android"], [0.015, 0.012], 0.0) * np.where(week == 1, 1.5, np.where(week == 2, 1.1, 0.8)) * effect_scale
    p = np.clip(base + 0.05 + effect * arm, 0.001, 0.99)
    df = pd.DataFrame({"user": uid, "arm": arm.astype(int), "platform": platform, "pre_spend": pre_spend, "week": week,
                       "converted": (r.random(n) < p).astype(int), "latency_ms": r.gamma(9, 22, n) + latency * arm})
    if drop_web:
        df = df[~((df.arm == 1) & (df.platform == "web") & (r.random(n) < drop_web))]
    if dup:
        df = pd.concat([df, df.sample(frac=dup, random_state=seed)], ignore_index=True)
    return df
```

</details>


## What to hand in besides the tests (chapter section 12.7)

The report for two simulated experiments, a paragraph on each step (what could have gone wrong and how the memo would show it), and one deliberately broken experiment (an SRM or duplicates) that your memo catches. A reply to "we looked at day 9 and it was significant": problem p019.
