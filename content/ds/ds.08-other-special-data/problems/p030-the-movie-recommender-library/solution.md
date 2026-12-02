## Approach

One interface lets the evaluator treat a baseline and a factorisation identically, and puts the "never recommend what the user already has" rule in exactly one place. The evaluator is the second guard: the same split, the same relevant items, the same metrics for every model, and a table that always shows the **popularity baseline** next to the personalised ones.

## Code

See `reference.py` of this problem (about 150 lines): the shared `_Ranker`, the four models and `evaluate`.

## Cost

A few seconds for 8,000 training ratings; the factorisation (a Python loop over the ratings) dominates.

## Another way

The chapter's `recsys` also bootstraps the NDCG gain over popularity **over users** to say plainly when the evidence is not enough (item-kNN +0.095 [+0.076, +0.113] "beats", matrix factorisation +0.031 [+0.014, +0.049], the bias model −0.029 [−0.043, −0.014] "loses to" popularity), serves recommendations
through a class with a popularity fallback for unknown users, and is run on two datasets. The extensions: implicit ALS, a content-based fallback for new items, a re-ranker that caps the share of the slots of one item, a rolling split, and sampled-negative evaluation (which inflates every metric).
