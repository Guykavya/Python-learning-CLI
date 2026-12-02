## Model answer

The ratings in the data are **not missing at random**. People rate what they chose to watch, or what the old system or the shop window showed them, and they choose movies they expect to like and movies that are visible, which are the popular ones (the top 10% of movies get 27% of the ratings). So "relevant" in the test set means "was shown or chosen **and** liked", and an unrated movie is not a disliked movie but an
unknown one: a movie that was never exposed cannot be relevant, however much the user would have loved it. This is **exposure bias**: an offline metric rewards recommenders that resemble the old system, popularity above all. In the table, popularity has more than twice the NDCG of random (0.056 against 0.022) simply because the test ratings concentrate on popular movies.

The raw average (NDCG 0.019, no better than random) fails for a different reason: a movie rated once with five stars has a perfect average, so the top of the list is full of movies nobody else watched. Shrinking the average towards the global mean (`(sum + C·mean) / (count + C)`, the same idea as ridge or the smoothing of Naive Bayes) fixes the worst of it (0.024), but "highest rated" lists stay far behind popularity. Popularity is therefore **the baseline to beat**, not random.

Two more weaknesses: counting only ratings of 4 or more as relevant ignores that an unrated item may be liked, and optimising accuracy alone ignores **coverage and novelty** (popularity recommends 17% of the catalogue, random 100%), so a feedback loop can starve the long tail.

What an evaluation can do: split **by time per user** (never random), exclude seen items, always report **popularity** next to the model with an interval (a paired bootstrap over users), add coverage, novelty and exposure metrics, and be careful with sampled negatives (they inflate every metric). But offline evaluation is a **filter** to discard bad ideas cheaply, not proof that a good one works: the real test is an online experiment with real users (ds.09).

**Checklist: your answer should mention**
- [ ] ★ ratings are not missing at random: users rate what they chose or were shown
- [ ] exposure bias: offline metrics favour the old system / popularity (0.056 against 0.022)
- [ ] the raw average tops the list with one-rating movies; shrinkage helps a little
- [ ] popularity is the baseline every personalised model must beat
- [ ] the relevance threshold is a choice; accuracy alone hides coverage and novelty
- [ ] protocol: time split per user, popularity baseline with an interval, coverage metrics
- [ ] ★ offline is a filter; the real test is online (ds.09)

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
