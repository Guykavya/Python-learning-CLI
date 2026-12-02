# Bayes does not cure peeking

Chapter section 9.3. A teammate says: "We use Bayesian A/B tests, so we can check the dashboard every day and ship as soon as **P(treatment better) > 95%**. The posterior is valid at every moment."

The chapter simulated this: null experiments (no effect, base rate 10%, 500 users per arm per look, a flat prior, normal approximation of the posterior comparison), stopping and **launching** at the first look where P(better) > 95%:

| number of looks K | share of NULL experiments launched |
|---|---|
| 1 | 4.5% |
| 5 | 14.4% |
| 10 | 17.3% |
| 20 | 22.4% |

Also: with a flat prior `P(treatment better)` is close to `1 − (one-sided p-value)` (0.919 against 0.919 in the chapter's example).

Write an explanation (about 250-350 words) in `answer.md`:

1. in what sense the teammate is **right** (what is valid at every moment, and what is not changed by optional stopping);
2. in what sense the claim is **wrong** for the question "how often do we launch a change that does nothing?", using the table;
3. why even **one** look launches about 5% of null experiments;
4. how to make a Bayesian stopping rule control the launch error (what you must do, and how you would check it);
5. which question each school answers (belief about the effect versus the long-run error of a procedure).

## After you answer

Compare with the model answer and tick the checklist.
