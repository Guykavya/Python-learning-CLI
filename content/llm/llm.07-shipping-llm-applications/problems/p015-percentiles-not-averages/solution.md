## What a good answer does

It uses the numbers it was given rather than general statements: the mean 0.59 s, the p50 0.1 s, the p95 5.0 s, the "10 % of users". It then makes the second, less obvious point on its own example: a percentile is not an additive quantity, so an average of percentiles is wrong, and the reason is **weighting** (windows with few requests count as much as windows with many). The positive advice that goes with it is "keep the raw values or histogram buckets, merge those, and take the percentile last".

## Where the chapter does it

- Section 4.2 runs exactly the 90/10 example and prints `mean 0.590 s | p50 0.1 s | p95 5.0 s | p99 5.0 s`.
- Section 4.6, question 1: 99 requests at 0.1 s and one at 10 s have a mean of 0.199 s (looks healthy) and a nearest-rank p99 of 0.1 s; the single slow request is the p100. So even the p99 needs a long enough window: a high percentile of a small window is either the maximum or blind to the one slow request.
- Section 4.4 gives each alert rule a `min_requests` guard for the same reason.

## Another way

State the point as a design rule for dashboards: **show a distribution (p50, p95, p99, max), never a single average, and never an average of already-summarised numbers**. Histograms are the data structure that makes this cheap: bucket counts add across servers and hours, so the percentile can be computed at any scale after merging (that is why `Metrics` in p010 exposes `_bucket` lines).
