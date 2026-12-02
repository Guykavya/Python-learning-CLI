# Covariate balance

Chapter sections 6.5 and 5.1. Randomisation guarantees balance **on average**; any single experiment can be unlucky, and a bug can break it. Before reading results, compare the arms on things measured **before** the experiment with the **standardised mean difference** `SMD = (mean_t − mean_c) / pooled standard deviation` (within ±0.05 is fine for large experiments).

A small pilot test has **300 users per arm** (a 308 / 292 split of a planned 50/50, SRM p = 0.51). The balance table of 12 pre-experiment covariates:

| covariate | SMD |
|---|---|
| log pre-experiment spend | **+0.15** |
| tenure | +0.03 |
| sessions in the last 30 days | +0.02 |
| share on iOS | −0.04 |
| share on Android | +0.01 |
| share on web | +0.03 |
| age | −0.02 |
| share in the US | +0.04 |
| share in India | −0.01 |
| days since sign-up | 0.00 |
| e-mail opt-in | +0.03 |
| came through a referral | −0.05 |

The standard error of an SMD with 300 users per arm is about `sqrt(2/300) = 0.082`.

Write an explanation (about 250-350 words) in `answer.md`:

1. how large the SMD of 0.15 is **in standard errors**, and how likely it is that **at least one of 12 covariates** looks that unbalanced by pure chance;
2. what else would make you suspect a **broken assignment** instead of bad luck, and how you would check (SRM, the assignment code, the A/A history of the platform, whether the imbalance is on a covariate the assignment could depend on);
3. what to do about it in the analysis: why **regression adjustment** for the covariate helps in either case, and what it can **not** repair;
4. what you would never do (re-randomise until balanced, drop the covariate quietly).

## After you answer

Compare with the model answer and tick the checklist.
