## Walk-through

| # | keys found (in rule order) | printed |
|---|---|---|
| 1 | "training data" | impurity importance |
| 2 | "new data" | permutation importance (held-out) |
| 3 | "copies" | grouped permutation importance |
| 4 | "needed at all" | drop-column importance |
| 5 | "push" | SHAP |
| 6 | none | coefficients (linear model only) |
| 7 | "training data" is checked first and found (inside "(not the training data)") | impurity importance |

## The lesson

Line 7 is wrong: the person asked about **new** data and mentioned "training data" only to exclude it. The first matching keyword wins whatever the sentence means. Choose the method from the **question** (what do you want to know, and on which data?), using the chapter's table: impurity = where the trees split on training data; held-out permutation = what accuracy depends on; grouped = correlated copies; drop-column = is the information needed at all; SHAP = what pushed this prediction.
