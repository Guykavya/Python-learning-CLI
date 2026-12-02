# Leakage in an engineered feature

Chapter sections 3 and 7. A colleague adds the feature `model_mean_price` to the used-car table: for every car, **the average price of all cars of the same `model`**, computed on the whole table with `df.groupby("model")["price_lakh"].transform("mean")`. Then they split the data, fit a model and report a better test error. *"It is just a group statistic, there is no label in it!"*

Write an explanation (about 200-300 words) in `answer.md`. Cover:

1. why this feature **contains the label** of the row it describes (use a car model that has only **one** listing, and one that has three listings with prices 4, 5 and 9 lakh);
2. why the test error looks better than it will be in production, and what happens for a **new** car model;
3. how to build the same idea correctly (say what `TargetEncoder` does in `fit_transform` versus `transform`, and where it must live);
4. the check from ds.04 that finds such a feature ("would this feature have the same value if I deleted all rows after this one?" and "is a feature available at prediction time?").

## After you answer

Compare with the model answer and tick the checklist.
