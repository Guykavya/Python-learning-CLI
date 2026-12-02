## Model answer

`OrdinalEncoder` gives every category an integer in some order (alphabetical, unless you pass `categories=`). For `model` the order is arbitrary: `BMW-4` is "smaller" than `HYU-2` only because of the letters. A **tree** model asks questions like "code <= 17?" and can ask many of them in a row, so it can cut out any group of categories, even from a meaningless order (it just needs more splits). A **linear** model must multiply the code by one coefficient, so it claims that the price changes by the same amount from code 1 to 2 as from 2 to 3. For an unordered column that is nonsense, and the fit is poor or just wrong. Ordinal codes are right when the order is real (`small < medium < large`).

`OneHotEncoder` makes one 0/1 column per category. The model gets its own coefficient for each category and no false order. The price is width: 36 levels give 36 columns, a column with thousands of levels gives a huge sparse table and noisy coefficients for rare levels (use `min_frequency` or `max_categories`).

`TargetEncoder` replaces each category by the mean of the target for that category: one column that already carries price information. If the mean is computed from all rows, each row's own price is inside its encoding, so the model "sees" the label (target leakage) and training scores look better than reality. Scikit-learn therefore **cross-fits** in `fit_transform`: a row is encoded with a mean computed from the other folds; at `transform` time (new rows) the full-training means are used.

In the chapter's measurement, the target encoding made things worse (0.390 to 0.673 lakh) for two reasons: 36 levels with about 90 rows each is **not** a high-cardinality column, so one-hot loses nothing; and the encoder averaged the **raw** price while the model worked on the **log** price (the target transformation wraps only the last step), so the feature was a poor and noisier linear signal, made even noisier by the cross-fitting.

Rule of thumb: ordered categories -> ordinal; few levels -> one-hot; hundreds or thousands of levels -> target encoding inside the pipeline (or grouping rare levels); and always measure with cross-validation.

**Checklist: your answer should mention**
- [ ] ordinal codes invent an order for an unordered column; correct only when the order is real
- [ ] ★ trees can split around it, linear models cannot (one coefficient for all steps)
- [ ] one-hot: one column per level, no false order; width/rare-level cost
- [ ] target encoding = mean of the target per category
- [ ] ★ cross-fitting so a row never sees its own label (leakage)
- [ ] the 0.390 -> 0.673 result with its two reasons (few levels; raw price vs log target)
- [ ] a rule of thumb that ends with "measure"

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
