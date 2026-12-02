# Explain one decision to a borrower

Chapters 7 and 9 (the outcome of the module). This problem is the module's `explain` assessment. A lender declines applicant 106 (a test borrower) for a loan. The cutoff is **20%**: it approves if the predicted probability of default within a year is below 20%. You have the model's output for this one applicant (the chapter's monotonic boosted model; contributions in **log-odds**, background: 100 random borrowers from the development data):

| | value |
|---|---|
| predicted probability of default | **36%** (log-odds −0.575; the average over the background is −2.135, i.e. about 10%) |

| feature | applicant's value | contribution (log-odds) |
|---|---|---|
| delinquencies | 3 | +0.72 |
| utilisation | 0.54 | +0.44 |
| credit history (years) | 6.0 | +0.33 |
| income | 37,333 | +0.23 |
| employment (years) | 3.2 | +0.07 |
| region (not to be mentioned) | 2 | +0.05 |
| loan amount | 11,825 | −0.08 |
| debt ratio | 0.29 | −0.18 |
| age, inquiries | 37.3, 3 | about 0 |

A line search on utilisation alone found that **lowering utilisation from 0.54 to about 0.37** (keeping everything else) brings the model's probability to 17.5%, below the cutoff.

Write in `answer.md` the explanation that goes to the applicant (about 150 to 250 words, plain language, no jargon, no numbers they cannot use), and then, after a line `---`, three sentences for the credit officer saying what the explanation does **not** promise.

## What to include for the applicant

- the decision first;
- the **three main reasons**, in words, from the permitted features;
- **one change** they can act on, with its size;
- an honest note on what it is: a statement about this model, not a guarantee.
