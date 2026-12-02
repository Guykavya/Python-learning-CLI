## Walk-through

Exposure `[4, 3, 3, 1, 1, 0, 0, 0]` (12 slots). Coverage `5/8 = 0.625`. Gini `52 / 96 = 0.542`. The two most shown items take `7 / 12 = 0.583` of the slots.

## The lesson

Accuracy and exposure are different axes. In the chapter's data popularity recommended only 17.7% of the catalogue (Gini 0.947, 99% of the slots on the most popular 10% of movies), the bias model 8% (it recommends rarely rated movies with high estimated biases), item-kNN 72% and implicit ALS 86%.
Levers: re-rank for diversity or novelty, boost new items, cap how often an item may appear, evaluate beyond accuracy. All cost some offline accuracy and can raise long-run satisfaction; whether the trade is worth it is a product decision, to be tested online (ds.09). A **cold** item (no interactions) has no vector in a collaborative model and never reaches a list: it needs content features or reserved exploration slots.
