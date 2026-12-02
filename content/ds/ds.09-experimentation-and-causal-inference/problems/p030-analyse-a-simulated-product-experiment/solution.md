## Approach

The order of the analysis is the point: **trust checks first** (an SRM invalidates everything after it), the **primary metric** next (with the variance-reduced version), the **guardrail** as a non-inferiority question (is the harm confidently below the tolerance?), **pre-registered segments** corrected for the number of segments, and only then a **decision** that follows from the evidence, not from the headline p-value.

## Code

See `reference.py` of this problem (about 110 lines).

## Cost

One regression and a few tests on 60,000 rows: well under a second.

## Another way

The chapter's memo reads: "SRM p = 0.50 (pass); primary lift +0.84 points, 95% CI [+0.35, +1.33] (adjusted [+0.39, +1.36]); guardrail latency +30 ms (one-sided 95% upper bound 31 ms) against a 50 ms tolerance: pass; segments (Holm): ios +1.83 (p < 0.001), android +1.15 (p = 0.014), web −0.68 (p = 0.12); caveats: the effect looks larger in week 1, keep a 5% holdout; country analysis is exploratory only; recommendation: ship to iOS and Android, no demonstrated benefit on web". Unplanned cuts (country, time pattern) are **exploratory** and belong in a clearly labelled section after the decision-relevant ones.
