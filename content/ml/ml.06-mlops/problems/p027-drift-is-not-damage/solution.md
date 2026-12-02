## Approach

Separate two questions that a "drift alert" mixes up: **did the world change** (an input statistic) and **did the model get worse**
(an outcome statistic)? The first can be answered immediately and without labels; the second needs labels, which come late. A good
monitoring setup has both and treats an alert as a prompt to look, not as a verdict.

## Code

The chapter's `drift_report` computes the first question; the second is `roc_auc_score(labels, scores)` on the customers whose outcome is
known, grouped by cohort week. Problem 28 builds the first one.

## Complexity

Input and score monitors are cheap and daily. Performance monitoring is limited by label delay, not by compute.

## Another way

Add a **canary of labelled data**: a small set of customers for whom you obtain the outcome quickly (for example a short-term proxy such
as "cancelled within 7 days") so that you get an early, noisy performance signal. And write the runbook before the first alert: who is
paged, what is checked first, how to roll back.
