## Model answer

Naive Bayes assumes the features are **independent within each class**, so the likelihood of a row is a product of one-feature likelihoods:
`P(x | c) = Π_j P(x_j | c)`. In logs this is a sum: each feature adds its own "vote" for a class.

When features are strongly correlated, they carry nearly the same information, but the model adds each one as if it were new evidence. Radius,
perimeter and area of a cell say almost the same thing three times, so the same evidence is **counted three times**. The log-odds between the
classes become several times too large, and after the softmax the probabilities are pushed to 0 or 1: in the chapter 93% of the test predictions
were more extreme than 0.001 / 0.999.

The **ranking** suffers much less. Inflating the log-odds of every row by a similar factor keeps the order of the rows and keeps most of them
on the correct side of 0, so accuracy (0.924) and AUC can be good while the Brier score and log loss, which judge the probabilities, are poor.

If every column is **duplicated**, each piece of evidence is counted twice: the log-odds roughly double and the probabilities become even more
extreme, while the predicted classes hardly change. **Logistic regression** fits its weights jointly: with two identical columns it splits the
weight between them, so the total evidence and the probabilities stay the same.

In practice: use Naive Bayes for what it is good at (fast training, small data, ranking), and when probabilities matter, **calibrate** them on
held-out data (`CalibratedClassifierCV`, isotonic or sigmoid, ds.04/ds.05), remove redundant features, or use a model that learns joint weights.

**Checklist: your answer should mention**
- [ ] independence within each class; likelihood = product (log = sum) over features
- [ ] ★ correlated / duplicated features make the same evidence count several times
- [ ] the log-odds are inflated, so probabilities go to 0 and 1 (over-confidence)
- [ ] ★ the ranking and accuracy can stay good while Brier / log loss are poor
- [ ] duplicating every column roughly doubles the log-odds; logistic regression splits the weight
- [ ] calibrate on held-out data (or drop redundant features) when probabilities are needed

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
