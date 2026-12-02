# Fix the analysis that skipped its trust checks

Chapter sections 6.2, 6.3 and 12.5. A colleague's `analyse(df)` takes the table of an experiment (columns `user`, `arm` (0 = control, 1 = treatment), `converted` (0/1)) and reports the conversion lift. Their `starter.py` has two bugs:

1. it **counts duplicated users twice** (some events were logged two times);
2. it ignores a **sample ratio mismatch**: when the arms are lopsided, something is broken and the lift is meaningless (the chapter's example: a crash that loses users only in the treatment arm produced a highly significant **fake** lift).

Fix `analyse(df, planned_share=0.5)`. In this order:

1. **De-duplicate**: keep the first row of every `user`; `duplicates_removed` = rows dropped.
2. **SRM check** on the counts of the de-duplicated data: chi-square p-value against `planned_share` (as in p014). If `p < 0.001`, **refuse to report a lift**: return `{"status": "refused", "reason": <text containing "sample ratio mismatch">, "srm_p": p, "duplicates_removed": ...}`.
3. Otherwise return `{"status": "ok", "n_control", "n_treatment", "lift", "ci_low", "ci_high", "p_value", "srm_p", "duplicates_removed"}`: the pooled z-test p-value and the unpooled 95% interval of the difference in conversion (as in p003).

The tests use the chapter's checkout simulator on three datasets: duplicates only, a clean one, and one with an SRM.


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
