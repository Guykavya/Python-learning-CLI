## Model answer

An SMD of 0.15 with a standard error of about 0.082 is **1.8 standard errors** from zero. The chance of a single covariate being that far off (two-sided) is about 6.6%. With 12 covariates, the chance that **at least one** is at least that far off is `1 − (1 − 0.066)^12 ≈ 56%`: more likely than not. So one SMD of 0.15 in a small test is **what chance produces**, and the other eleven values are small, which fits a working randomisation. (With 30,000 users per arm the same 0.15 would be 18 standard errors and a clear alarm: the size of an SMD must always be read against its standard error.)

A **broken assignment** would show up elsewhere too: a sample ratio mismatch (here p = 0.51, healthy), imbalance on several covariates at once or a very large one (the chapter's broken split had an SMD of 1.2), a pattern that matches how users reach the page (platform, country, a particular day), and an A/A test history of the platform with more than 5% false positives. I would also read the assignment code: it must hash the user id with an experiment-specific salt before any exposure.

In the analysis, **adjust for the covariate** (regression of the outcome on the arm and the pre-experiment spend, or CUPED). If the imbalance is chance, the adjustment removes its effect on the estimate and also reduces the variance of the estimate. If there were a broken assignment, adjustment would reduce the damage only for the measured covariate; it **cannot** repair a bug that sorted users on unmeasured traits, so the bug must be fixed and the experiment rerun.

Never **re-randomise** until the table looks balanced (that changes the sampling distribution and the p-values), and never drop the covariate or the unlucky arm quietly. Report the table, the checks, and the adjusted estimate next to the unadjusted one.

**Checklist: your answer should mention**
- [ ] ★ 0.15 / 0.082 is about 1.8 standard errors; read an SMD against its standard error
- [ ] ★ about 56% chance that at least one of 12 covariates is that unbalanced by chance
- [ ] signs of a real bug: SRM, several or very large imbalances, a pattern, A/A history, the code
- [ ] regression adjustment / CUPED helps either way (removes chance imbalance, reduces variance)
- [ ] adjustment cannot fix a broken assignment: fix and rerun
- [ ] do not re-randomise until balanced, do not drop things quietly; report both estimates

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
