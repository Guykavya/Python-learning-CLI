# Offline evaluation is biased

Chapter sections 8.4, 9.4 and 10.1. In the chapter's movie data (600 users, 300 movies, a per-user time split, relevant = a test rating of 4 or more) four non-personalised recommenders scored (NDCG@10, precision@10):

| recommender | NDCG@10 | precision@10 | share of the catalogue ever recommended |
|---|---|---|---|
| random | 0.022 | 0.008 | 100% |
| most popular (number of ratings) | 0.056 | 0.020 | 17% |
| highest rated (raw average) | 0.019 | 0.007 | 6% |
| highest rated (average shrunk towards the global mean) | 0.024 | 0.009 | 8% |

Also: the most-rated 10% of the movies receive **27%** of all ratings, and the density of the user × item matrix is 10.4%.

Write an explanation (about 250-350 words) in `answer.md`:

1. why **held-out ratings over-reward popular items** (what decided which ratings exist at all? what does "not rated" mean?), and what kind of recommender an offline evaluation therefore favours;
2. why the raw-average list is as bad as random (and what shrinkage fixes), and why popularity is the baseline every personalised model must beat;
3. two further weaknesses of the offline protocol (the relevance threshold; accuracy alone);
4. what an evaluation can do about it (protocol, metrics, baselines, intervals) and what the real test is.

## After you answer

Compare with the model answer and tick the checklist.
