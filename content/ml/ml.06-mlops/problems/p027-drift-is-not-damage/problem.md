# Drift is not damage

Chapter sections 7.1 and 7.4. A churn model is deployed. Its input monitor computes PSI per feature against the training data. The
chapter ran three scenarios with 6,000 customers each (the model is a logistic regression; the monitor fires above PSI 0.2):

| scenario | worst feature PSI | score PSI | input monitor says | AUC once labels arrive |
|---|---|---|---|---|
| no change | 0.003 | 0.004 | ok | 0.687 |
| covariate drift (spend +25%, more premium) | 0.369 | 0.004 | DRIFT | 0.690 |
| concept drift (tickets no longer predict churn) | 0.003 | 0.004 | ok | 0.592 |

Answer in `answer.md`:

1. Explain row 2: the monitor fires, yet the AUC did not fall. Which kind of drift is it, and why did the model not suffer? What is
   the right first response to the alert?
2. Explain row 3: the monitor is silent, yet the AUC fell by almost 0.1. Which kind of drift is it, and why can an input monitor
   never see it?
3. Churn labels arrive about a month late. What does that mean for monitoring the quality of a live model, and what would you add
   to the input monitor?
4. Why is it also worth monitoring the **scores** (the distribution of the model's outputs), and what can it tell you that the
   inputs cannot (and what can it not)?

## Example

A good start for part 1: "Covariate drift means the inputs `P(x)` changed. The model only suffers if it relies on the part of the
input space that moved, and here spend barely matters for churn, so ..."

## After you answer

Compare with the model answer and tick the checklist.
