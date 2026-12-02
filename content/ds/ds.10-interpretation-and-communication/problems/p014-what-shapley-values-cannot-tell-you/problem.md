# What Shapley values cannot tell you

Chapter section 6.8. A colleague has produced Shapley values for the credit model and wants to put this sentence on a slide: **"The model declined the borrower because of the high debt ratio (+0.76) and low income (+0.32); income is an unimportant feature, because its twin column gets the rest of the credit."**

Here is what the chapter measured for one high-risk borrower (log-odds contributions of the boosted model):

| feature | vs all borrowers | vs low-risk borrowers only |
|---|---|---|
| income | 0.322 | 0.601 |
| debt_ratio | 0.764 | 1.046 |
| utilisation | 2.686 | 2.995 |
| delinquencies | 0.511 | 0.732 |

The base value is **−2.22** against all borrowers and **−3.32** against the low-risk ones; the borrower's prediction is **+2.70** in both cases.

And for four forests that differ only in the random seed (probability units):

| forest seed | φ(income) | φ(income_k) | sum |
|---|---|---|---|
| 0 | 0.0356 | 0.0178 | 0.0535 |
| 1 | 0.0350 | 0.0209 | 0.0559 |
| 2 | 0.0374 | 0.0269 | 0.0643 |
| 3 | 0.0323 | 0.0246 | 0.0569 |

`income_k` is a noisy copy of `income`.

Write a note (about 200 to 300 words) in `answer.md` that

1. points out what is **wrong or missing** in the sentence on the slide, using the numbers above (at least three separate problems);
2. rewrites the sentence so it is honest.
